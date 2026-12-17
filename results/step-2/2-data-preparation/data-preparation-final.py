from pathlib import Path
import os
import re
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from IPython.display import display
from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_score
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.feature_selection import SelectKBest, f_classif
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (f1_score, precision_score, recall_score,
                             accuracy_score, balanced_accuracy_score, confusion_matrix, make_scorer)

SEED = 42

DATA_DIR = Path(os.environ.get("CKD_DATA_DIR", "/content" if Path("/content").exists() else "."))
OUT = Path(os.environ.get("CKD_OUTPUT_DIR", str(DATA_DIR / "ckd_results")))
OUT.mkdir(parents=True, exist_ok=True)

COMMON = {
    "age": "age",
    "sc": "serum_creatinine",
    "bu": "blood_urea",
    "sod": "sodium",
    "pot": "potassium",
    "hemo": "hemoglobin",
}

FEATURES = list(COMMON.values())
NUM = FEATURES

# 2. Preparation consumes the integration output. All three datasets are pooled.
data = pd.read_csv(OUT/"ckd_integrated_three_sources.csv")
data = data.loc[data.model_eligible].copy()
X = data[FEATURES].apply(pd.to_numeric,errors="raise")
y = data.target.astype(int)
assert set(y)=={0,1}
strata = data.data_source + "_" + y.astype(str)

# Retain the same 80/20 split policy and seed for the two previous datasets;
# allocate the new dataset separately. This permits a fair source-ablation
# comparison on identical held-out UCI/BD-KDD observations.
old_idx = data.index[data.data_source.ne("Kaggle CKD")]
new_idx = data.index[data.data_source.eq("Kaggle CKD")]
old_train, old_test = train_test_split(old_idx,test_size=.20,random_state=SEED,
                                      stratify=strata.loc[old_idx])
new_train,new_test = train_test_split(new_idx,test_size=.20,random_state=SEED,
                                      stratify=strata.loc[new_idx])
train_idx = np.r_[old_train,new_train]
test_idx = np.r_[old_test,new_test]
assert set(train_idx).isdisjoint(test_idx)
X_train,X_test = X.loc[train_idx],X.loc[test_idx]
y_train,y_test = y.loc[train_idx],y.loc[test_idx]
source_train = data.loc[train_idx,"data_source"]
source_test = data.loc[test_idx,"data_source"]
cv = list(StratifiedKFold(n_splits=5,shuffle=True,random_state=SEED).split(
    X_train,strata.loc[train_idx]))
partitions = data[["record_id","data_source","target"]].copy()
partitions["split"] = np.where(partitions.index.isin(train_idx),"train","test")
partitions.to_csv(OUT/"fixed_partitions.csv",index=False)
display(pd.crosstab(partitions.data_source,partitions.split))
print("Train:",len(X_train),"Test:",len(X_test))

# 3. Reusable, straightforward scikit-learn pipelines.
# Baseline: minimum needed for the ML algorithms to handle NaN (fixed zero).
# Cleaning: replace that placeholder by median learned on training folds.
# Transformation: standardize numerical predictors (training folds only).
# Feature selection: select 4 input features by ANOVA F score, fit on training folds.
# This is cumulative. No test data are used to select features or fit preprocessing.
SCORER = make_scorer(f1_score, pos_label=1, zero_division=0)
MODELS = ["Logistic Regression", "Random Forest"]
STAGES = ["baseline", "cleaning", "transformation", "feature_selection"]

def model_for(name):
    if name == "Logistic Regression":
        return LogisticRegression(solver="liblinear", max_iter=2000, class_weight="balanced", random_state=SEED)
    return RandomForestClassifier(n_estimators=100, random_state=SEED,
                                  class_weight="balanced", n_jobs=2)

def make_pipeline(stage, name):
    if stage == "baseline":
        preprocessor = SimpleImputer(strategy="constant", fill_value=0)
    else:
        num_steps = [("impute", SimpleImputer(strategy="median"))]
        if stage in ["transformation", "feature_selection"]:
            num_steps += [("scale", StandardScaler())]
        preprocessor = Pipeline(num_steps)
    steps = [("preprocess", preprocessor)]
    if stage == "feature_selection":
        steps += [("select", SelectKBest(score_func=f_classif, k=4))]
    steps += [("model", model_for(name))]
    return Pipeline(steps)

fitted = {}
cv_results = []

def train_stage(stage):
    for name in MODELS:
        pipe = make_pipeline(stage, name)
        scores = cross_val_score(pipe, X_train, y_train, cv=cv, scoring=SCORER,
                                 error_score="raise")
        # Refit on the entire 80% training partition (not on the test rows).
        pipe.fit(X_train, y_train)
        fitted[stage, name] = pipe
        cv_results.append({"stage":stage, "model":name, "cv_f1":scores.mean(),
                           "cv_std":scores.std()})
        print(f"{stage:18} | {name:20} | CV F1: {scores.mean():.4f} (+/- {scores.std():.4f})")

# *******************SECTION 5 BEGINS HERE******************************

# 5.1 Cleaning: audit true missingness and unusual values only on training data.
# Exact duplicate checks were performed before splitting to prevent leakage.
# Preserve unusual but potentially real clinical values; do not delete them
# based on arbitrary z-score or clinical cutoffs.
missing = X_train.isna().sum()
z = (X_train[NUM] - X_train[NUM].mean()) / X_train[NUM].std().replace(0, np.nan)
cleaning_report = pd.DataFrame({"training_missing": missing,
                                "training_zscore_abs_gt_3": (z.abs()>3).sum()})
display(cleaning_report)
cleaning_report.to_csv(OUT/"training_cleaning_report.csv")
train_stage("cleaning")

# 5.2 Transformation: common exact-value numeric format and train-fitted scaling.
# All six predictors are numerical and harmonized before modeling.
train_stage("transformation")

# 5.3 Feature selection: descriptive training correlations and supervised
# selection of 4 of the 6 available features INSIDE each training fold.
display(X_train.corr().round(2))
X_train.corr().to_csv(OUT/"training_correlation.csv")
train_stage("feature_selection")
for name in MODELS:
    p = fitted["feature_selection", name]
    selected = np.array(FEATURES)[p.named_steps["select"].get_support()]
    print(name, "selected features:", selected.tolist())
