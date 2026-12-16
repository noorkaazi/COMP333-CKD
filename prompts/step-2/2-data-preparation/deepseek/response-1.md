# Phase 2: Data Cleaning Analysis and Recommendations

## 1. Data Quality Problems Identified

Based on the Phase 1 notebook and report, here are the data quality issues present in the integrated dataset (`CKD_Integrated_Final.csv`, 70,394 rows):

### 1.1 Missing Values
- **Age**: ~1.56% missing
- **Hemoglobin**: ~2.56% missing
- **Sodium**: ~0.01% missing
- **Diabetes / Hypertension**: nearly complete but have some missing
- **Target columns** (`ckd_risk_category`, `ckd_risk_score`, `ckd_diagnosis`, `ckd_early_flag`): high missingness, but this is **structural**, not a quality defect — each source dataset uses a different target variable. These are not cleaned in this stage.

### 1.2 Duplicate Records
The Phase 1 functional dependency analysis found that `Patient_ID` is **not** a global primary key:
- `Patient_ID` → `age`, `hemoglobin`, `sodium` do **not** hold.
- `P00001` appears in multiple rows.
- The `UCI` source has `Patient_ID = NaN` for all rows.

**Important distinction:** Some repeated `Patient_ID` values are legitimate repeated patient visits (temporal observations), not true duplicates. The Phase 1 report recommends a composite key of `(data_source, Patient_ID)`. However, even that is not guaranteed unique for UCI (where `Patient_ID` is missing). True duplicates should be identified on **full-row content**, not on IDs alone.

### 1.3 Inconsistent Values
- Binary fields (`diabetes`, `hypertension`) were standardized to 0/1 in Phase 1, but the cleaning stage should **verify** this and catch any residual non-binary values.
- UCI numeric attributes were converted from ranges to midpoints in Phase 1. These midpoint values are **estimates**, not measurements. The notebook renamed them with `_estimated` suffixes but then **dropped them** when keeping only common fields. This is a provenance concern: the final integrated table mixes exact and estimated values for age/hemoglobin/sodium from UCI without a flag.

### 1.4 Outliers
Phase 1 z-score analysis (|z| > 3) found:
- Age: 0 outliers
- Hemoglobin: 0 outliers
- Sodium: 3 outliers (all UCI, value 120.5, z = −3.73)

The report correctly notes these sodium values are **medically plausible** (hyponatremia in CKD) and likely real patients, not data-entry errors. The z-score method is also fragile here because the synthetic Kaggle_Risk dataset (50,000 rows) dominates the mean and standard deviation.

### 1.5 Functional Dependency Violations
- `Patient_ID` → `data_source` holds (ID spaces are partitioned), but `Patient_ID` → attributes does **not**.
- Biological FDs (`age → hemoglobin`, `sodium → diabetes`, `hemoglobin → hypertension`) do not hold, as expected.
- `ckd_risk_category → data_source` and `ckd_diagnosis → data_source` do not hold.

These are **not cleaning targets** — they are structural properties of the integrated data that must be respected (e.g., don't treat `Patient_ID` as a unique key).

---

## 2. Recommended Cleaning Methods and Reasoning

| Problem | Method | Reasoning |
|---|---|---|
| Missing numeric features | Median imputation **within each `data_source`** | The three sources have different distributions (synthetic vs. real cohorts). Global median imputation would leak the dominant Kaggle_Risk distribution into UCI/Bangladesh rows. Per-source median preserves cohort structure. |
| Missing binary features | Mode imputation **within each `data_source`** | Same cohort-structure argument; binary mode is robust. |
| True duplicate rows | `drop_duplicates()` on full row content (excluding ID columns) | ID-based deduplication would wrongly collapse legitimate repeated visits. Full-row duplicates are almost certainly data errors. |
| Residual non-binary values | Validate `isin([0, 1, NaN])`; flag and investigate | Phase 1 mapping may have produced `NaN` for unexpected tokens (e.g., `"Yes "` with whitespace, or numeric `1.0`). |
| Outliers | **Do not remove**; flag with a boolean column | The 3 sodium outliers are medically plausible. Removing them would bias the model against severe hyponatremia. Flagging lets the modeling stage decide. |
| Provenance of estimated values | Add `is_estimated` flag for rows from UCI where numeric values came from range midpoints | The current table silently mixes exact and estimated values. This is a **documentation fix**, not a value change — but it is essential for honest validation. |
| Range/domain checks | Validate age ∈ [0, 120], hemoglobin ∈ [0, 25], sodium ∈ [100, 180] | Catch impossible values. Values outside these bounds are likely errors; values near the bounds are unusual but valid. |

### Incorrect vs. Unusual-but-Valid

- **Incorrect**: Non-binary values in binary columns (e.g., `2`, `-1`, `"yes"` left unmapped); age < 0 or > 120; sodium < 100 or > 180; full-row duplicates.
- **Unusual but valid**: Sodium = 120.5 (severe hyponatremia, plausible in CKD); extreme but medically possible hemoglobin; repeated `Patient_ID` across visits.

---

## 3. Python Code for Google Colab

```python
# ============================================================
# Phase 2 — Data Cleaning (no transformation, no feature selection, no modeling)
# Input: CKD_Integrated_Final.csv (from Phase 1)
# ============================================================
import pandas as pd
import numpy as np

pd.set_option("display.max_columns", 50)
pd.set_option("display.width", 160)

# ---------- Load ----------
df = pd.read_csv("CKD_Integrated_Final.csv", low_memory=False)
print("Loaded shape:", df.shape)
print("Columns:", df.columns.tolist())
print("\nRows by source:")
print(df["data_source"].value_counts(dropna=False))

# ---------- 3.1 Missing-value summary (before) ----------
def missing_summary(frame, label):
    m = frame.isnull().sum()
    pct = (frame.isnull().mean() * 100).round(2)
    out = pd.DataFrame({"Missing_Count": m, "Missing_Percent": pct})
    out = out[out["Missing_Count"] > 0].sort_values("Missing_Count", ascending=False)
    print(f"\n=== Missing values: {label} ===")
    display(out if len(out) else pd.DataFrame({"note": ["No missing values"]}))
    return out

missing_before = missing_summary(df, "BEFORE cleaning")

# Per-source missingness (key diagnostic)
print("\n=== Missingness by source (features only) ===")
feature_cols = [c for c in ["age", "hemoglobin", "sodium", "diabetes", "hypertension"] if c in df.columns]
for src in df["data_source"].dropna().unique():
    sub = df[df["data_source"] == src]
    miss = sub[feature_cols].isnull().sum()
    miss = miss[miss > 0]
    print(f"\n{src} ({len(sub)} rows):")
    print(miss if len(miss) else "  no missing feature values")

# ---------- 3.2 Duplicate detection ----------
# Full-row duplicates (excluding nothing — IDs are part of the row)
n_full_dupes = df.duplicated().sum()
print(f"\nFull-row duplicates: {n_full_dupes}")

# Duplicates on content excluding Patient_ID (to catch same-visit re-entries with different IDs)
content_cols = [c for c in df.columns if c not in ["Patient_ID"]]
n_content_dupes = df.duplicated(subset=content_cols).sum()
print(f"Duplicates on all columns except Patient_ID: {n_content_dupes}")

# Repeated Patient_ID (legitimate visits vs. errors — informational only)
if "Patient_ID" in df.columns:
    id_counts = df["Patient_ID"].value_counts(dropna=False)
    print("\nTop 5 most frequent Patient_ID values:")
    print(id_counts.head())
    print("Number of Patient_IDs appearing >1 time:",
          (id_counts > 1).sum())
    print("Number of Patient_IDs that are NaN:", df["Patient_ID"].isna().sum())

# ---------- 3.3 Binary column validation ----------
binary_cols = [c for c in ["diabetes", "hypertension"] if c in df.columns]
print("\n=== Binary column validation (BEFORE) ===")
for c in binary_cols:
    vals = df[c].dropna().unique()
    bad = df[~df[c].isna() & ~df[c].isin([0, 1])]
    print(f"{c}: unique non-null = {vals}, invalid count = {len(bad)}")

# ---------- 3.4 Range / domain checks ----------
domain_bounds = {
    "age": (0, 120),
    "hemoglobin": (0, 25),
    "sodium": (100, 180),
}
print("\n=== Domain checks (BEFORE) ===")
for col, (lo, hi) in domain_bounds.items():
    if col not in df.columns:
        continue
    s = df[col]
    below = (s < lo).sum()
    above = (s > hi).sum()
    print(f"{col}: below {lo} = {below}, above {hi} = {above}, "
          f"min={s.min():.3f}, max={s.max():.3f}")

# ---------- 3.5 Outlier flagging (z-score, per source, |z|>3) ----------
# We FLAG, not remove. Per-source z-score avoids the Kaggle_Risk dominance problem.
print("\n=== Outlier flags (per-source z-score, |z|>3) ===")
df_clean = df.copy()
for col in ["age", "hemoglobin", "sodium"]:
    if col not in df_clean.columns:
        continue
    flag_col = f"{col}_is_outlier"
    df_clean[flag_col] = False
    for src, idx in df_clean.groupby("data_source").groups.items():
        sub = df_clean.loc[idx, col]
        mu, sd = sub.mean(), sub.std()
        if sd > 0:
            z = (sub - mu) / sd
            df_clean.loc[idx, flag_col] = z.abs() > 3
    n_flag = df_clean[flag_col].sum()
    print(f"{col}: flagged outliers = {n_flag} "
          f"({100*n_flag/len(df_clean):.4f}%)")

# ---------- 3.6 Cleaning operations ----------
# (a) Drop full-row duplicates only
before = len(df_clean)
df_clean = df_clean.drop_duplicates().reset_index(drop=True)
print(f"\nDropped full-row duplicates: {before - len(df_clean)}")

# (b) Coerce binary columns to numeric, invalid -> NaN (then impute)
for c in binary_cols:
    df_clean[c] = pd.to_numeric(df_clean[c], errors="coerce")
    # any value not in {0,1} becomes NaN so it can be imputed
    df_clean.loc[~df_clean[c].isin([0, 1, np.nan]), c] = np.nan

# (c) Per-source median / mode imputation
print("\n=== Imputation (per data_source) ===")
for src, idx in df_clean.groupby("data_source").groups.items():
    sub = df_clean.loc[idx]
    for col in ["age", "hemoglobin", "sodium"]:
        if col in df_clean.columns:
            med = sub[col].median()
            df_clean.loc[idx, col] = sub[col].fillna(med)
    for c in binary_cols:
        mode = sub[c].mode()
        fill = mode.iloc[0] if len(mode) else 0
        df_clean.loc[idx, c] = sub[c].fillna(fill)
    print(f"{src}: imputed {len(idx)} rows")

# (d) Provenance flag for UCI (range-midpoint-derived values)
if "data_source" in df_clean.columns:
    df_clean["values_are_estimated"] = df_clean["data_source"].eq("UCI")
    print("\nEstimated-value rows (UCI):", df_clean["values_are_estimated"].sum())

# ---------- 3.7 Validation checks (AFTER) ----------
missing_after = missing_summary(df_clean, "AFTER cleaning (features)")

print("\n=== Post-cleaning checks ===")
print("Shape:", df_clean.shape)
print("Full-row duplicates remaining:", df_clean.duplicated().sum())
for c in binary_cols:
    print(f"{c}: unique non-null = {df_clean[c].dropna().unique()}")
for col, (lo, hi) in domain_bounds.items():
    if col in df_clean.columns:
        s = df_clean[col]
        print(f"{col}: below {lo} = {(s<lo).sum()}, above {hi} = {(s>hi).sum()}, "
              f"min={s.min():.3f}, max={s.max():.3f}")
print("Any NaN in feature cols:",
      df_clean[feature_cols].isnull().any().any())

# ---------- 3.8 Before / after summary table ----------
summary_rows = []
summary_rows.append({
    "Check": "Rows",
    "Before": len(df),
    "After": len(df_clean),
})
for c in feature_cols:
    summary_rows.append({
        "Check": f"Missing {c}",
        "Before": int(df[c].isnull().sum()),
        "After": int(df_clean[c].isnull().sum()),
    })
summary_rows.append({
    "Check": "Full-row duplicates",
    "Before": int(df.duplicated().sum()),
    "After": int(df_clean.duplicated().sum()),
})
summary_rows.append({
    "Check": "Total outlier flags",
    "Before": 0,
    "After": int(sum(df_clean.get(f"{c}_is_outlier", pd.Series(False)).sum()
                     for c in ["age", "hemoglobin", "sodium"])),
})
summary = pd.DataFrame(summary_rows)
print("\n=== Before/After Cleaning Summary ===")
display(summary)

# ---------- 3.9 Save cleaned data ----------
df_clean.to_csv("CKD_cleaned.csv", index=False)
print("\nSaved CKD_cleaned.csv — shape:", df_clean.shape)
print("Added columns:", [c for c in df_clean.columns if c not in df.columns])
```

---

## 4. Key Design Decisions (and why)

1. **Per-source imputation, not global.** The three cohorts are structurally different (50k synthetic, 200 Bangladeshi, ~20k Bangladeshi). A global median would leak Kaggle_Risk's distribution into the other two cohorts and distort the very comparisons this project needs to make.

2. **Flag outliers, don't delete.** The 3 sodium outliers (120.5 mmol/L) are the only statistical outliers, and the Phase 1 report itself argues they are medically plausible. Deleting them would remove the most clinically interesting rows and bias the model. Flagging preserves information for the modeling stage.

3. **Full-row deduplication only.** The Phase 1 FD analysis proved `Patient_ID` is not a key (multiple visits, reused IDs across sources). Deduplicating on ID would destroy legitimate repeated observations. Full-row duplicates are the only defensible deletion target.

4. **Validate binaries before imputing.** Phase 1's `map()` on strings could silently produce `NaN` for tokens it didn't recognize. Coercing to numeric and re-checking `isin([0,1])` catches those before mode imputation.

5. **Add `values_are_estimated` provenance flag.** This is not a value change, but it is a **necessary honesty fix**: the integrated table mixes exact measurements (Kaggle_Risk, Bangladesh) with range-midpoint estimates (UCI). Without the flag, downstream validation cannot tell which rows are trustworthy.

6. **Domain bounds are sanity checks, not cleaning rules.** Age ∈ [0,120] and sodium ∈ [100,180] are broad physiological bounds. Values outside them are errors; values inside them — even extreme ones — are left alone.

7. **Do not touch target columns.** The four target columns have high missingness by design (each source contributes only its own target). That is a structural property, not a cleaning problem.

## 5. What This Code Does *Not* Do

- No transformation (no normalization, encoding, range conversion — already done in Phase 1 integration).
- No feature selection.
- No model training.
- No invented medical equivalence claims (e.g., it does not assume `potassium_estimated` means the same thing as measured potassium).
- No fabricated execution results — the code prints real summaries when run on the actual `CKD_Integrated_Final.csv`.

## 6. Expected Effect on the Baseline Metric

The baseline model (trained on the raw integrated data before any preparation) will see `NaN`s, potential invalid binaries, and duplicates. After this cleaning stage, the **only** changes are: (a) full-row duplicates removed, (b) missing features imputed per source, (c) binaries validated, (d) outlier/provenance flags added (not removed). The F1/RMSE delta from cleaning should be **small but positive** — the main benefit is stability and reproducibility, not a large score jump. Transformation (next stage) is where larger gains are expected. This distinction matters for the improvement table in the report.
