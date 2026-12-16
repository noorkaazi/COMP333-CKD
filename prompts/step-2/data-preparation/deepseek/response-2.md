# Phase 2: Data Transformation Analysis and Recommendations

## 1. Representation Analysis of Attributes Across the Three Datasets

Based on the Phase 1 notebook and report, the integrated table (`CKD_Integrated_Final.csv`, ~70,394 rows) was built by keeping only attributes common to all three sources: `age`, `hemoglobin`, `sodium`, `diabetes`, `hypertension`, plus provenance (`data_source`, `Patient_ID`) and the four source-specific targets. The relevant representation facts are:

### 1.1 Numerical values
- **Kaggle_Risk** (50,000 rows, synthetic): exact numeric `Age`, `Hemoglobin`, `Sodium`, `Serum_Creatinine`, `eGFR`, `Potassium`.
- **UCI / ckd-dataset-v2** (~400 rows): several numerics were stored as **intervals** (`"12 - 20"`, `"< 3.65"`, `"≥ 90"`) and converted to **midpoints** in Phase 1. The notebook renamed these `potassium_estimated`, `serum_creatinine_estimated`, `egfr_estimated` but **dropped them** when keeping only common fields — so only `age`, `hemoglobin`, `sodium` survive, and for UCI these are **range-midpoint estimates**, not measurements. This is a provenance issue, not a representation one, but it directly affects transformation choices.
- **Bangladesh_2025** (~20k rows): exact numeric values.
- **Age**: years (all sources). **Hemoglobin**: g/dL. **Sodium**: mmol/L. The Phase 1 report states these units explicitly; the code should not assume otherwise but should document them.

### 1.2 Categorical values
- No genuine multi-class categorical feature survives in the integrated table. `data_source` is the only categorical string column (`"Kaggle_Risk"`, `"UCI"`, `"Kaggle_2025"`). `Patient_ID` is an identifier, not a feature.

### 1.3 Binary variables
- `diabetes`, `hypertension`: standardized to 0/1 in Phase 1. The Phase 1 code mapped `"yes"/"no"/"1"/"0"` for d1 and d3, and d2 used `dm`/`htn`. After cleaning, these should be numeric 0/1, but the cleaning stage must have validated no residual invalid values.

### 1.4 Numerical intervals
- UCI originally used intervals. Phase 1 converted them to midpoints with ad-hoc bounds (`minimum=0` for `sc`/`pot`; `minimum=0, maximum=100` for `age`). These midpoints are **lossy**: the width of the interval is discarded, and the midpoint of `"< 3.65"` depends on an assumed floor of 0. In the integrated table, only `age`, `hemoglobin`, `sodium` remain, and for UCI these are midpoints. This is a **compatibility uncertainty** that must be documented, not silently treated as equivalent to measured values.

### 1.5 Measurement units
- The Phase 1 report lists: Age = years, Hemoglobin = g/dL, Sodium = mmol/L, Serum_Creatinine = mg/dL, Potassium = mmol/L, eGFR = mL/min/1.73 m². Only age, hemoglobin, sodium are in the final table. Units appear consistent across sources per the report, but the code should **verify** ranges are plausible for those units rather than assume.

### 1.6 Data types
- Numeric columns may be `float64` after imputation; binaries `float64` or `int64` depending on how `pd.to_numeric` coerced them; `data_source` is `object`/`string`. Mixed dtypes after concatenation are a real risk (e.g., `diabetes` as `float64` with `0.0/1.0`).

### 1.7 Target variables (critical — three different targets)
- **Kaggle_Risk**: `ckd_risk_category` and `ckd_risk_score` — risk score is **continuous** (regression target per Phase 1 report); category is derived from it.
- **UCI**: `ckd_diagnosis` — binary classification (`ckd` / `notckd` originally, mapped to class).
- **Bangladesh_2025**: `ckd_early_flag` — binary early-detection flag.
- Each source contributes **only its own target**, so each target column is ~missing for the other two sources. This is the structural missingness the Phase 1 report noted. **They are not equivalent targets**: a continuous risk score, a diagnosis, and an early flag are different constructs. Treating them as one target would be invalid.

---

## 2. Recommended Transformations

The guiding principle: **make compatible attributes ML-ready while preserving meaning; never manufacture equivalence.**

| Attribute | Transformation | Reasoning |
|---|---|---|
| `age`, `hemoglobin`, `sodium` | Keep as numeric; **do not scale yet** for tree-based models; **do scale** (StandardScaler) if using linear/kNN/NN models — provide both paths | Scaling is model-dependent, not a data-quality fix. The project uses F1/RMSE; scaling does not change tree-based results and is unnecessary for the baseline comparison. Provide an optional scaled copy for linear models. |
| `diabetes`, `hypertension` | Cast to `int8` after validating `{0,1}` | Removes `0.0/1.0` float ambiguity; ensures consistent dtype across sources. |
| `data_source` | **Keep as string**; optionally one-hot encode **only** if used as a feature — but it is provenance, not a clinical feature. Do not encode it into the modeling matrix by default; use it for **stratified splitting** and **per-source evaluation** to detect leakage. | Encoding `data_source` as a feature would let the model memorize source-specific target distributions (leakage). Keep it out of features; use it as a grouping variable. |
| `Patient_ID` | **Drop from features**; retain as a column for traceability | Identifier; no predictive meaning. |
| UCI midpoint-derived `age`/`hemoglobin`/`sodium` | **Add `values_are_estimated` flag** (already recommended in cleaning); do **not** impute differently or rescale. Document that UCI rows are estimates. | Cannot recover interval width; flagging is the honest fix. Do not assume midpoint == measurement. |
| Target columns | **Do not merge or unify.** Keep all four; each modeling task uses its own target and its own non-null subset. | Three different constructs (continuous risk score, diagnosis, early flag) are not equivalent despite similar names. |
| Numeric dtypes | Coerce to `float64` for features; `int8` for binaries | Prevents silent object dtype after concat. |
| Intervals (UCI, already converted) | No further transformation; **verify** no residual string intervals remain in numeric columns | If any `"12 - 20"` strings slipped through, `pd.to_numeric(errors="coerce")` will expose them as NaN for inspection. |

### 2.1 Handling uncertain compatibility
- **UCI midpoints vs. exact values**: flag, do not "fix." Do not rescale UCI rows to match others — that would fabricate precision. If the modeling stage wants to exclude estimated rows, the flag enables that.
- **`data_source` as feature**: explicitly **excluded** from the feature matrix. Including it is the single largest leakage risk because each source has its own target column and its own target distribution.
- **Targets with different semantics**: never concatenate into one label. Build **three separate modeling views**: (a) `ckd_risk_score` regression on Kaggle_Risk rows, (b) `ckd_diagnosis` classification on UCI rows, (c) `ckd_early_flag` classification on Bangladesh rows. Or, if the team chooses one task, document the choice and use only that source's rows.

### 2.2 Is numerical scaling necessary?
- **For tree-based models (RandomForest, GradientBoosting, XGBoost)**: **No.** Scaling does not affect splits. Skip it for the baseline to keep the pipeline minimal.
- **For linear models, kNN, SVM, neural nets**: **Yes.** Provide `StandardScaler` fit **on the training split only** (fit after train/test split, never on the full table) to avoid leakage. Standardization is also safer than min-max here because the sodium outliers (120.5) would distort min-max bounds.
- **Recommendation for this project**: fit scaler inside the modeling pipeline (not in the transformation stage), on the training fold only. The transformation stage should produce **unscaled** numeric features plus a documented note that scaling belongs in the model pipeline.

### 2.3 Data leakage sources (explicit list)
1. **`data_source` as a feature** — directly encodes which target column is non-null and the source-specific target distribution. Must be excluded from features.
2. **Target columns used as features** — e.g., using `ckd_risk_score` to predict `ckd_risk_category` (they are derived from each other). Never cross-use targets.
3. **`Patient_ID` as a feature** — repeated IDs across visits could leak patient identity.
4. **Imputation/scaling fit on full data before split** — fit medians/scalers on training fold only. (Cleaning used per-source medians on full data; for strict evaluation, refit inside CV. Document this as a known limitation of the cleaning stage.)
5. **Row-level leakage from repeated `Patient_ID`** — if the same patient appears in train and test, performance is inflated. Split **grouped by `(data_source, Patient_ID)`** where `Patient_ID` is non-null; for UCI (all NaN IDs) use row-level split and document it.
6. **Derived targets** — `ckd_risk_category` is derived from `ckd_risk_score`; using one to predict the other is leakage.

---

## 3. Python Code for Google Colab (Transformation Only)

```python
# ============================================================
# Phase 2 — Data Transformation (no feature selection, no modeling)
# Input: CKD_cleaned.csv (output of cleaning stage)
# ============================================================
import pandas as pd
import numpy as np

pd.set_option("display.max_columns", 60)
pd.set_option("display.width", 170)

# ---------- Load ----------
df = pd.read_csv("CKD_cleaned.csv", low_memory=False)
print("Loaded shape:", df.shape)
print("Dtypes BEFORE:\n", df.dtypes)

feature_cols = [c for c in ["age", "hemoglobin", "sodium", "diabetes", "hypertension"]
                if c in df.columns]
binary_cols  = [c for c in ["diabetes", "hypertension"] if c in df.columns]
numeric_cols = [c for c in ["age", "hemoglobin", "sodium"] if c in df.columns]
target_cols  = [c for c in ["ckd_risk_category", "ckd_risk_score",
                            "ckd_diagnosis", "ckd_early_flag"] if c in df.columns]

# ---------- 3.1 Verify no residual string intervals in numeric cols ----------
print("\n=== Residual non-numeric values in numeric columns ===")
for c in numeric_cols:
    coerced = pd.to_numeric(df[c], errors="coerce")
    n_bad = (df[c].notna() & coerced.isna()).sum()
    print(f"{c}: non-numeric count = {n_bad}, "
          f"dtype = {df[c].dtype}, sample = {df[c].dropna().astype(str).head(3).tolist()}")

# ---------- 3.2 Coerce dtypes ----------
df_t = df.copy()
for c in numeric_cols:
    df_t[c] = pd.to_numeric(df_t[c], errors="coerce").astype("float64")
for c in binary_cols:
    df_t[c] = pd.to_numeric(df_t[c], errors="coerce")
    # validate {0,1}; invalid -> NaN (should already be clean)
    invalid = df_t[c].notna() & ~df_t[c].isin([0, 1])
    if invalid.any():
        print(f"WARNING: {c} has {invalid.sum()} invalid values -> set NaN")
        df_t.loc[invalid, c] = np.nan
    df_t[c] = df_t[c].astype("Int8")  # nullable integer, preserves NaN

print("\nDtypes AFTER coercion:\n", df_t.dtypes)

# ---------- 3.3 Provenance / identifier handling ----------
# data_source: keep as category, NOT a feature
if "data_source" in df_t.columns:
    df_t["data_source"] = df_t["data_source"].astype("category")
    print("\ndata_source categories:", df_t["data_source"].cat.categories.tolist())

# Patient_ID: keep for traceability, mark as identifier
if "Patient_ID" in df_t.columns:
    df_t["Patient_ID"] = df_t["Patient_ID"].astype("string")

# values_are_estimated flag (from cleaning stage; ensure present)
if "values_are_estimated" not in df_t.columns and "data_source" in df_t.columns:
    df_t["values_are_estimated"] = df_t["data_source"].astype(str).eq("UCI")
print("\nEstimated-value rows:", int(df_t.get("values_are_estimated",
                                               pd.Series(False)).sum()))

# ---------- 3.4 Target representation summary (NO unification) ----------
print("\n=== Target columns: representation & non-null counts by source ===")
for t in target_cols:
    print(f"\n--- {t} ---")
    print("dtype:", df_t[t].dtype)
    print("non-null total:", int(df_t[t].notna().sum()))
    print("non-null by source:")
    print(df_t.groupby("data_source", observed=True)[t]
              .apply(lambda s: int(s.notna().sum())))

# Explicitly show targets are source-specific and NOT equivalent
print("\n=== Target non-null overlap matrix (rows where target is present) ===")
if target_cols:
    present = pd.DataFrame({t: df_t[t].notna() for t in target_cols})
    print(present.groupby(df_t["data_source"], observed=True).sum())

# ---------- 3.5 Define feature matrix and leakage guards ----------
# Features: numeric + binary ONLY. data_source, Patient_ID, targets, flags excluded.
feature_matrix_cols = numeric_cols + binary_cols
print("\nFeature matrix columns (for modeling stage):", feature_matrix_cols)

# Leakage guard: confirm excluded columns
excluded = set(df_t.columns) - set(feature_matrix_cols)
print("Excluded from features:", sorted(excluded))

# ---------- 3.6 Optional scaling demonstration (NOT applied to saved data) ----------
# Scaling belongs in the modeling pipeline (fit on train only).
# Here we only show what it would look like, on a copy, for documentation.
from sklearn.preprocessing import StandardScaler
scaled_preview = df_t[feature_matrix_cols].copy()
scaler = StandardScaler()
# NOTE: for real use, fit on TRAIN split only. This is a preview on full data.
scaled_preview[numeric_cols] = scaler.fit_transform(
    scaled_preview[numeric_cols].fillna(scaled_preview[numeric_cols].median())
)
print("\nStandardScaler preview (full-data fit — DO NOT use for evaluation):")
print(scaled_preview[numeric_cols].describe().round(2))

# ---------- 3.7 Validation checks ----------
print("\n=== Validation checks ===")
checks = []
for c in numeric_cols:
    checks.append({
        "column": c,
        "dtype": str(df_t[c].dtype),
        "n_nan": int(df_t[c].isna().sum()),
        "min": round(float(df_t[c].min()), 3),
        "max": round(float(df_t[c].max()), 3),
    })
for c in binary_cols:
    vals = df_t[c].dropna().unique().tolist()
    checks.append({
        "column": c,
        "dtype": str(df_t[c].dtype),
        "n_nan": int(df_t[c].isna().sum()),
        "unique_values": vals,
    })
display(pd.DataFrame(checks))

# Leakage guard assertion
assert not any(t in feature_matrix_cols for t in target_cols), \
    "Target column leaked into feature matrix"
assert "data_source" not in feature_matrix_cols, \
    "data_source leaked into feature matrix"
assert "Patient_ID" not in feature_matrix_cols, \
    "Patient_ID leaked into feature matrix"
print("Leakage guards passed: targets, data_source, Patient_ID excluded from features.")

# ---------- 3.8 Before/after transformation summary ----------
summary = pd.DataFrame([
    {"item": "shape", "before": df.shape, "after": df_t.shape},
    {"item": "numeric dtypes",
     "before": str(df[numeric_cols].dtypes.unique().tolist()),
     "after": str(df_t[numeric_cols].dtypes.unique().tolist())},
    {"item": "binary dtypes",
     "before": str(df[binary_cols].dtypes.unique().tolist()),
     "after": str(df_t[binary_cols].dtypes.unique().tolist())},
    {"item": "feature matrix cols",
     "before": "N/A", "after": feature_matrix_cols},
])
print("\n=== Before/After Transformation Summary ===")
display(summary)

# ---------- 3.9 Save transformed data ----------
df_t.to_csv("CKD_transformed.csv", index=False)
print("\nSaved CKD_transformed.csv — shape:", df_t.shape)
print("Added/kept columns:", df_t.columns.tolist())
```

---

## 4. Validation Checks Included

1. **Residual interval strings**: `pd.to_numeric(errors="coerce")` on each numeric column; count non-numeric non-null values. If any survive, they surface as NaN for inspection rather than silently breaking.
2. **Binary validity**: after coercion, any value not in `{0,1}` is flagged and set to NaN before casting to nullable `Int8`.
3. **Target non-null matrix by source**: demonstrates that each target is populated only for its own source — proving they are not interchangeable.
4. **Leakage guard assertions**: `assert` that no target, `data_source`, or `Patient_ID` is in the feature matrix; the code fails loudly if violated.
5. **Dtype check**: prints before/after dtypes to confirm `float64` numerics and `Int8` binaries.
6. **Scaling preview** clearly labeled "DO NOT use for evaluation" — documents the option without contaminating the saved data.

## 5. Key Judgments and Why

- **No target unification.** The four target columns encode three different constructs (continuous risk score, diagnosis, early flag). Concatenating them or mapping them to one label would be invalid. The code keeps them separate and shows their source-specific non-null structure.
- **`data_source` excluded from features.** It is provenance, and because each source has its own target column, including it as a feature would leak the target distribution. It remains available for grouped splitting and per-source evaluation.
- **No scaling in the saved data.** Scaling is model-dependent and must be fit on the training split. The transformation stage outputs unscaled numerics and documents the StandardScaler path for linear/kNN/NN models.
- **UCI midpoints flagged, not "fixed."** The interval width is unrecoverable; the honest treatment is the `values_are_estimated` flag, already added in cleaning and preserved here.
- **No feature selection, no modeling.** The code stops at producing a clean, typed, leakage-guarded `CKD_transformed.csv` plus the feature-column list for the next stage.

## 6. Known Limitations to Report

- Cleaning-stage imputation used per-source medians fit on the **full** data. For strict evaluation, medians and scalers should be refit inside each CV fold on the training split only. This is a documented limitation of the pipeline, not something this transformation stage silently fixes.
- UCI `Patient_ID` is entirely NaN, so grouped splitting by patient is impossible for that source; row-level splitting must be used and documented.
- Interval-to-midpoint conversion from Phase 1 is lossy and irreversible; the flag makes this visible but cannot restore precision.
