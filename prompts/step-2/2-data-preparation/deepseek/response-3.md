# Phase 2: Feature Selection Analysis and Recommendations

## 1. Feature Inventory and Availability

From the transformed table (`CKD_transformed.csv`, ~70,394 rows), the columns fall into five groups:

| Group | Columns | Role |
|---|---|---|
| Identifiers / provenance | `data_source`, `Patient_ID` | Traceability, grouping — **never features** |
| Provenance flags | `values_are_estimated`, `*_is_outlier` (from cleaning) | Diagnostics — **never features** |
| Clinical features | `age`, `hemoglobin`, `sodium`, `diabetes`, `hypertension` | Candidate features |
| Source-specific targets | `ckd_risk_category`, `ckd_risk_score` (Kaggle_Risk), `ckd_diagnosis` (UCI), `ckd_early_flag` (Bangladesh_2025) | Targets — **never features** |
| Dropped in integration | `serum_creatinine`, `egfr`, `potassium`, `blood_pressure_diastolic` | Excluded by Phase 1 compatibility decisions |

**Critical fact:** only **five clinical features** survive integration. The scope of feature selection is therefore narrow. The analysis below still matters because (a) the team must decide whether any of the five should be dropped per target, and (b) the same reasoning must be documented for the Phase 1 exclusions so the report shows the decision chain.

### 1.1 Why the excluded attributes stay excluded

- **`serum_creatinine`, `egfr`, `potassium`**: UCI stored these as intervals and the Phase 1 notebook renamed them `*_estimated` then **dropped them** from the final common-field set. They are unavailable for Kaggle_Risk/Bangladesh rows and only estimated for UCI. Re-introducing them would create a column that is ~99% missing and, for the few non-null rows, an estimate. That violates availability and compatibility.
- **`blood_pressure_diastolic`**: Phase 1 established it is incompatible — UCI stores it as binary `[0,1]` while the other two sources store numeric mmHg. There is no safe mapping; the attribute is excluded.
- **Units**: the Phase 1 report lists units (age years, hemoglobin g/dL, sodium mmol/L) but the code should **verify ranges are consistent with those units per source** rather than assume. A per-source range check is included in the code below.

## 2. Selection Criteria Applied to the Five Surviving Features

| Feature | Availability across sources | Missingness (post-clean) | Redundancy | Predictive relevance | Leakage risk | Verdict |
|---|---|---|---|---|---|---|
| `age` | All three | ~0 after imputation | Low | Strong for CKD risk, diagnosis, early flag | None (not derived from target) | **Retain** |
| `hemoglobin` | All three | ~0 after imputation | Low–moderate correlation with age/eGFR (eGFR not present) | Strong (anemia is a CKD marker) | None | **Retain** |
| `sodium` | All three | ~0 after imputation | Low | Moderate (hyponatremia in CKD) | None | **Retain, but inspect the 3 flagged outliers** |
| `diabetes` | All three | ~0 | Moderate correlation with hypertension | Strong | None | **Retain** |
| `hypertension` | All three | ~0 | Moderate correlation with diabetes | Strong | None | **Retain** |

**Provenance of values matters for interpretation, not inclusion:** UCI rows have `values_are_estimated == True` for age/hemoglobin/sodium (range midpoints). This does not disqualify the feature, but it means UCI rows carry measurement uncertainty. The modeling stage should report per-source metrics and can optionally run a sensitivity analysis excluding estimated rows.

### 2.1 Features that are compatible vs. demonstrably useful

These are **two different questions** and the report must keep them separate:

- **Compatible across sources**: `age`, `hemoglobin`, `sodium`, `diabetes`, `hypertension` — all five exist in all three sources with consistent units and dtypes after transformation.
- **Demonstrably useful for a particular target**: this must be established **per target**, because the three targets are different constructs:
  - `ckd_risk_score` (continuous, Kaggle_Risk only) — regression; relevance measured by correlation / mutual information with the continuous score.
  - `ckd_diagnosis` (binary, UCI only) — classification; relevance measured by class-conditional distributions and point-biserial correlation.
  - `ckd_early_flag` (binary, Bangladesh_2025 only) — classification; same as above.

A feature can be compatible but weak for one target and strong for another. The code computes relevance **within each source's non-null target subset**, never pooled across targets.

## 3. Leakage Sources Specific to Feature Selection

1. **`data_source`** — encodes which target column is populated and the source-specific target distribution. Excluded from features (already enforced in transformation). It stays available for **grouped splitting** and **per-source evaluation**.
2. **`Patient_ID`** — repeated across visits; using it leaks patient identity. Excluded.
3. **`values_are_estimated`** — derived from `data_source`; including it would re-introduce source leakage. Excluded from features.
4. **`*_is_outlier`** flags — derived from feature distributions; using them as features would let the model exploit the cleaning rule. Excluded from features; usable only for sensitivity analysis.
5. **Derived-target leakage** — `ckd_risk_category` is derived from `ckd_risk_score`. Never use one to predict the other. Each task uses **only its own target** and its own non-null rows.
6. **Feature-selection fit on full data** — computing correlations/mutual information on the full table before the train/test split leaks test information into the selection. The code below computes relevance **for analysis and reporting**, and explicitly notes that the final selection decision must be **re-validated inside the training fold** during modeling. For a 5-feature problem this is a formality, but the report should state it.
7. **Repeated-patient leakage in CV** — if the same `Patient_ID` appears in train and test, scores inflate. UCI has all-NaN IDs, so grouped splitting is impossible there; use row-level split for UCI and grouped split by `(data_source, Patient_ID)` where IDs exist. Document this asymmetry.

## 4. Statistical Methods and How to Interpret Them

| Method | What it answers | Interpretation guidance |
|---|---|---|
| **Per-source missingness table** | Availability | A feature >50% missing in a source is unusable for that source's target; none of the five are. |
| **Per-source range / unit check** | Compatibility | Values should fall in physiological ranges for the stated units (age 0–120 yr, hemoglobin 0–25 g/dL, sodium 100–180 mmol/L). Out-of-range values signal unit or encoding errors, not feature irrelevance. |
| **Correlation matrix (Pearson/Spearman)** | Redundancy + linear relevance | High |r| between features (>0.8) signals redundancy. High |r| with the target signals linear relevance. Spearman is preferred for skewed features and binaries. |
| **Mutual information** | Non-linear relevance | MI ≥ 0 with high values indicating dependence. MI is **not** comparable across different target scales — compute per target, per source subset. For continuous `ckd_risk_score`, use `mutual_info_regression`; for binaries, `mutual_info_classif`. |
| **Point-biserial / ANOVA F-test** | Binary-target relevance | Tests whether feature means differ between classes. Report effect size (e.g., Cohen's d) alongside p-values; with n in the thousands, p-values are almost always significant and effect size is the meaningful number. |
| **Class-conditional distributions (plots)** | Interpretability | Overlapping distributions = weak discriminator; separated distributions = strong. Visual check complements the numbers. |
| **Variance inflation factor (VIF)** | Multicollinearity | VIF > 5–10 flags redundancy among features. With only five features, VIF is a sanity check, not a selection driver. |

**Interpretation caveats the report must state:**
- With ~50k Kaggle_Risk rows, **statistical significance is nearly guaranteed**; rely on effect sizes and cross-validated model performance, not p-values.
- MI and correlation computed on **imputed** values inherit the imputation's bias (per-source medians). Note this.
- UCI rows carry `values_are_estimated`; relevance computed on UCI is relevance on **estimated** values.
- Relevance to one target does **not** transfer to another target. Report per target.

## 5. Python Code for Google Colab (Feature Selection Analysis Only)

```python
# ============================================================
# Phase 2 — Feature Selection ANALYSIS (no modeling, no final drop yet)
# Input: CKD_transformed.csv (output of transformation stage)
# ============================================================
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.feature_selection import mutual_info_classif, mutual_info_regression
from sklearn.preprocessing import StandardScaler
from scipy import stats

pd.set_option("display.max_columns", 60)
pd.set_option("display.width", 170)

# ---------- Load ----------
df = pd.read_csv("CKD_transformed.csv", low_memory=False)
print("Loaded shape:", df.shape)

feature_cols = [c for c in ["age", "hemoglobin", "sodium", "diabetes", "hypertension"]
                if c in df.columns]
numeric_cols = [c for c in ["age", "hemoglobin", "sodium"] if c in df.columns]
binary_cols  = [c for c in ["diabetes", "hypertension"] if c in df.columns]

target_map = {
    "ckd_risk_score":   ("regression",     "Kaggle_Risk"),
    "ckd_diagnosis":    ("classification", "UCI"),
    "ckd_early_flag":   ("classification", "Kaggle_2025"),
}
target_map = {k: v for k, v in target_map.items() if k in df.columns}

# ---------- 5.1 Availability / missingness per source ----------
print("\n=== Missingness by source (features) ===")
miss = df.groupby("data_source", observed=True)[feature_cols].apply(
    lambda g: g.isnull().mean().round(4) * 100
)
display(miss)

# ---------- 5.2 Per-source range / unit sanity check ----------
print("\n=== Per-source numeric ranges (unit sanity) ===")
rows = []
for src, g in df.groupby("data_source", observed=True):
    for c in numeric_cols:
        rows.append({
            "source": src, "feature": c,
            "min": round(g[c].min(), 2), "max": round(g[c].max(), 2),
            "mean": round(g[c].mean(), 2), "std": round(g[c].std(), 2),
            "n_estimated": int(g.get("values_are_estimated",
                                     pd.Series(False)).sum()),
        })
display(pd.DataFrame(rows))

# ---------- 5.3 Redundancy: correlation + VIF ----------
print("\n=== Feature correlation (Spearman, all rows) ===")
corr = df[feature_cols].corr(method="spearman")
display(corr.round(3))

plt.figure(figsize=(6, 5))
sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm", center=0)
plt.title("Spearman correlation among candidate features")
plt.tight_layout(); plt.show()

# VIF (on imputed features)
from statsmodels.stats.outliers_influence import variance_inflation_factor
X_vif = df[feature_cols].copy()
X_vif[numeric_cols] = X_vif[numeric_cols].fillna(X_vif[numeric_cols].median())
for c in binary_cols:
    X_vif[c] = X_vif[c].fillna(X_vif[c].mode().iloc[0])
X_vif = X_vif.astype(float)
vif = pd.DataFrame({
    "feature": X_vif.columns,
    "VIF": [variance_inflation_factor(X_vif.values, i)
            for i in range(X_vif.shape[1])]
})
print("\n=== VIF (multicollinearity) ===")
display(vif.round(2))

# ---------- 5.4 Relevance PER TARGET, PER SOURCE ----------
# Never pool targets. Each target is evaluated only on its own non-null rows.
for target, (task, src) in target_map.items():
    print(f"\n{'='*60}\nTARGET: {target}  ({task}, source={src})\n{'='*60}")
    sub = df[df["data_source"].astype(str) == src].copy()
    sub = sub[sub[target].notna()]
    if len(sub) == 0:
        print("No rows with this target; skipping.")
        continue
    print(f"Rows used: {len(sub)}")

    # Prepare X (impute per-source medians for this subset only)
    X = sub[feature_cols].copy()
    for c in numeric_cols:
        X[c] = X[c].fillna(X[c].median())
    for c in binary_cols:
        X[c] = X[c].fillna(X[c].mode().iloc[0])
    y = sub[target]

    if task == "regression":
        y = pd.to_numeric(y, errors="coerce")
        mask = y.notna()
        X, y = X[mask], y[mask]
        print("Target describe:\n", y.describe().round(3))
        # Spearman correlation with continuous target
        rel = pd.DataFrame({
            "feature": feature_cols,
            "spearman_r": [X[c].corr(y, method="spearman") for c in feature_cols],
        })
        mi = mutual_info_regression(X, y, random_state=42)
        rel["mutual_info"] = mi
        display(rel.sort_values("mutual_info", ascending=False).round(4))
    else:
        y = pd.to_numeric(y, errors="coerce")
        mask = y.notna()
        X, y = X[mask], y[mask]
        print("Class balance:\n", y.value_counts(dropna=False))
        # Point-biserial correlation + class-conditional means + effect size
        rel_rows = []
        for c in feature_cols:
            r, p = stats.pointbiserialr(y, X[c])
            g0 = X[c][y == 0]; g1 = X[c][y == 1]
            d = (g1.mean() - g0.mean()) / np.sqrt((g0.var(ddof=1) + g1.var(ddof=1)) / 2) \
                if g0.var(ddof=1) > 0 and g1.var(ddof=1) > 0 else np.nan
            rel_rows.append({
                "feature": c, "point_biserial_r": round(r, 4),
                "cohen_d": round(d, 3) if pd.notna(d) else np.nan,
                "mean_class0": round(g0.mean(), 3),
                "mean_class1": round(g1.mean(), 3),
            })
        mi = mutual_info_classif(X, y, random_state=42)
        rel = pd.DataFrame(rel_rows)
        rel["mutual_info"] = mi
        display(rel.sort_values("mutual_info", ascending=False))

    # Class-conditional plots for classification
    if task == "classification":
        fig, axes = plt.subplots(1, len(feature_cols), figsize=(4*len(feature_cols), 3.5))
        axes = np.atleast_1d(axes)
        for ax, c in zip(axes, feature_cols):
            for cls in sorted(y.dropna().unique()):
                ax.hist(X[c][y == cls], bins=30, alpha=0.5, label=f"class {cls}")
            ax.set_title(f"{c} vs {target}")
            ax.legend()
        plt.tight_layout(); plt.show()

# ---------- 5.5 Leakage guard ----------
print("\n=== Leakage guard ===")
forbidden = set(target_map.keys()) | {"data_source", "Patient_ID",
                                       "values_are_estimated"} \
            | {c for c in df.columns if c.endswith("_is_outlier")}
overlap = forbidden & set(feature_cols)
assert not overlap, f"Leakage: {overlap} in feature_cols"
print("OK: no target, provenance, ID, or outlier-flag column in feature_cols.")

# ---------- 5.6 Recommended feature set (documented, not dropped) ----------
print("\n=== Recommended feature set for modeling stage ===")
print(feature_cols)
print("\nNote: final retain/drop decisions must be re-validated inside the")
print("training fold during modeling (per-target, per-source).")
```

## 6. How the Selected Features Should Be Evaluated During Modeling

1. **Per-target, per-source evaluation** — never pool sources. Train and evaluate each task on its own non-null subset:
   - `ckd_risk_score` (regression): RMSE on Kaggle_Risk rows.
   - `ckd_diagnosis` (classification): F1 (state macro or weighted; the requirement says to state which) on UCI rows.
   - `ckd_early_flag` (classification): F1 on Bangladesh_2025 rows.
2. **Grouped train/test split** — split by `(data_source, Patient_ID)` where IDs exist; row-level for UCI (all-NaN IDs), documented as a limitation.
3. **Ablation study** — train the baseline model on all five features, then drop each feature one at a time and record the metric delta. This is the defensible way to justify the final feature set: a feature stays if removing it hurts the metric meaningfully.
4. **Permutation importance** — on the validation fold, report mean importance ± std across folds. Complements ablation and is model-agnostic.
5. **Stability across folds** — report whether the top features are consistent across CV folds. A feature that ranks high in one fold and low in another is unreliable.
6. **Sensitivity to `values_are_estimated`** — rerun the evaluation excluding UCI rows (or reporting UCI separately) to show whether estimated values change conclusions.
7. **Compare against the "all five" baseline** — the improvement table in the report needs a baseline (no preparation) and a post-feature-selection score. If dropping features does not improve the metric, keep all five and say so; feature selection is not required to change the score, it is required to be **justified**.

## 7. Summary of Recommendations

- **Retain all five clinical features** (`age`, `hemoglobin`, `sodium`, `diabetes`, `hypertension`) as the default feature set. They are available in all three sources, compatible after transformation, and none is a leakage risk.
- **Exclude** `data_source`, `Patient_ID`, `values_are_estimated`, and `*_is_outlier` flags from features; keep them for grouping, traceability, and sensitivity analysis.
- **Keep the four target columns separate.** They are three different constructs (continuous risk score, diagnosis, early flag) and must not be unified, cross-used, or pooled.
- **Re-validate feature relevance per target and per source** using Spearman correlation, mutual information, point-biserial correlation with Cohen's d, and class-conditional plots — as implemented above.
- **Decide final retention by ablation during modeling**, not by a threshold on a correlation computed on full data. Report the metric delta for each dropped feature.
- **State the limitations**: imputation and relevance were computed on full data; strict evaluation must refit inside CV folds. UCI values are range-midpoint estimates; UCI IDs are missing, forcing row-level splits for that source.

## 8. What This Stage Does Not Do

- No final drop of features — the code produces evidence and a recommended set; the retain/drop decision is validated in modeling.
- No model training, no hyperparameter tuning.
- No assumption that the three targets are equivalent, and no pooling of targets or sources.
- No invented statistical results — every number printed comes from running the code on the actual `CKD_transformed.csv`.
