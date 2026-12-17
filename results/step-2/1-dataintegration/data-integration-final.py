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
FILES = {
    "UCI": "UCI_Chronic_Kidney_Disease.csv",
    "BD-KDD": "BD-KDD Dataset.csv",
    "Kaggle CKD": "Chronic_Kidney_Dsease_data.csv",
}
print("CSV files:", [x.name for x in DATA_DIR.glob("*.csv")])
raw = {}
for source, filename in FILES.items():
    path = DATA_DIR / filename
    assert path.exists(), f"Missing {filename}. Update FILES or DATA_DIR."
    data = pd.read_csv(path, dtype="string", keep_default_na=False)
    data.columns = data.columns.str.strip().str.lower()
    print(source, "original shape:", data.shape)
    print("Columns: ", data.columns.tolist())
    display(data.head(3))
    raw[source] = data

# Inspecting label distributions and missingness
for source, data in raw.items():
    target_col = "diagnosis" if source == "Kaggle CKD" else "class"
    assert target_col in data
    print(source, "observations:", len(data), "exact duplicate raw rows:", data.duplicated().sum())
    display(data[target_col].value_counts(dropna=False))
    if source == "Kaggle CKD":
        assert data.patientid.is_unique, "Review repeated patients before splitting"
    if source == "BD-KDD":
        assert data["sl. no."].is_unique, "Review repeated source IDs before splitting"


COMMON = {
    "age": "age",
    "sc": "serum_creatinine",
    "bu": "blood_urea",
    "sod": "sodium",
    "pot": "potassium",
    "hemo": "hemoglobin",
}
KAGGLE = {
    "age": "age",
    "serumcreatinine": "serum_creatinine",
    "bunlevels": "blood_urea",
    "serumelectrolytessodium": "sodium",
    "serumelectrolytespotassium": "potassium",
    "hemoglobinlevels": "hemoglobin",
}
FEATURES = list(COMMON.values())
NUM = FEATURES
MISSING = {"", "?", "na", "nan", "n/a", "null", "none"}
def normalized(s):
    s = s.astype("string").str.strip().str.lower()
    return s.mask(s.isin(MISSING))

frames, mapping_rows = [], []
for source, data in raw.items():
    mapping = KAGGLE if source == "Kaggle CKD" else COMMON
    target_col = "diagnosis" if source == "Kaggle CKD" else "class"
    assert set(mapping) | {target_col} <= set(data.columns)
    part = data[list(mapping)].rename(columns=mapping).copy()
    for f in FEATURES:
        part[f] = pd.to_numeric(normalized(part[f]), errors="raise").astype(float)
    if source == "Kaggle CKD":
        part["blood_urea"] *= 2.14
    target = normalized(data[target_col])
    codes = {"ckd": 1, "notckd": 0} if source == "UCI" else {"0":0, "1":1}
    assert set(target.dropna()) <= codes.keys() and target.notna().all()
    part["target"] = target.map(codes).astype(int)
    part["target_original"] = target
    part["label_scope"] = ("CKD (assumed from BD-KDD diagnosis label)" if source == "BD-KDD"
                           else "CKD diagnosis label")
    part["data_source"] = source
    part["record_id"] = [f"{source}:{i+1}" for i in range(len(part))]
    frames.append(part)
    for original, canonical in mapping.items():
        mapping_rows.append({"data_source":source, "source_column":original,
                             "standard_column":canonical,
                             "conversion":"multiply BUN by 2.14" if original == "bunlevels" else "none"})
integrated = pd.concat(frames, ignore_index=True)
assert integrated.record_id.is_unique
assert len(integrated) == sum(len(x) for x in raw.values())
display(pd.crosstab(integrated.data_source, integrated.target))
pd.DataFrame(mapping_rows).to_csv(OUT/"column_mapping.csv", index=False)

from itertools import combinations
rounded = {"age":0, "serum_creatinine":1, "blood_urea":0,
           "sodium":0, "potassium":1, "hemoglobin":1}
audit = []
for s,t in combinations(raw,2):
    a = integrated.loc[integrated.data_source.eq(s), FEATURES].dropna()
    b = integrated.loc[integrated.data_source.eq(t), FEATURES].dropna()
    exact = len(a.merge(b, on=FEATURES))
    approximate = len(a.round(rounded).merge(b.round(rounded), on=FEATURES))
    audit.append({"source_a":s, "source_b":t, "complete_a":len(a),
                  "complete_b":len(b), "exact_pairs":exact, "rounded_pairs":approximate})
overlap = pd.DataFrame(audit)

display(overlap)
overlap.to_csv(OUT/"overlap_audit.csv", index=False)

assert overlap.rounded_pairs.sum() == 0, "Review potential cross-source duplicates before proceeding"

fingerprints = pd.util.hash_pandas_object(integrated[FEATURES], index=False)
duplicates = pd.DataFrame({"fingerprint":fingerprints, "target":integrated.target})
conflicts = duplicates.groupby("fingerprint").target.transform("nunique").gt(1)
repeat = duplicates.duplicated("fingerprint", keep="first")
integrated["model_eligible"] = ~(conflicts | repeat)
integrated["exclusion_reason"] = np.where(conflicts, "conflicting exact signature",
    np.where(repeat, "repeated exact signature", ""))
integrated.to_csv(OUT/ "ckd_integrated_three_sources.csv", index=False)
print("Retained modeling observations:", int(integrated.model_eligible.sum()))
display(integrated.groupby(["data_source", "model_eligible"]).size())
# 2. Preparation consumes the integration output. All three datasets are pooled.
data = pd.read_csv(OUT/"ckd_integrated_three_sources.csv")
data = data.loc[data.model_eligible].copy()
X = data[FEATURES].apply(pd.to_numeric,errors="raise")
y = data.target.astype(int)
assert set(y)=={0,1}
strata = data.data_source + "_" + y.astype(str)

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
