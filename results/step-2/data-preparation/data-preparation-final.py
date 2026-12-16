import os
from pathlib import Path
import pandas as pd
import numpy as np
import re
import seaborn as sns
import matplotlib.pyplot as plt

try:
    from IPython.display import display
except ImportError:
    display = print

DATA_DIR = Path(os.environ.get(
    "CKD_DATA_DIR", "/content" if Path("/content").is_dir() else "."
))

# ============================================================
# Input setup and cleaning: load sources, remove metadata, check duplicates
# ============================================================
df1 = pd.read_csv(DATA_DIR / "chronic_kidney_disease_risk_prediction_dataset.csv")
df2 = pd.read_csv(DATA_DIR / "ckd-dataset-v2.csv")
df3 = pd.read_csv(DATA_DIR / "Bangladesh_CKD_Dataset.csv")

assert "CKD_Risk" in df1.columns
assert "class" in df2.columns
assert "CKD_Flag_Early" in df3.columns

print("Dataset 1 shape:", df1.shape)
print("Dataset 1 Fields:")
print(df1.columns.tolist())
print("\nPREVIEW:")
display(df1.head())

print("Dataset 2 shape:", df2.shape)
print("\n\nDataset 2 Fields::")
print(df2.columns.tolist())
print("\nPREVIEW:")
display(df2.head())

print("Dataset 3 shape:", df3.shape)
print("\n\nDataset 3 Fields::")
print(df3.columns.tolist())
print("\nPREVIEW:")
display(df3.head())


df2 = df2.iloc[2:].reset_index(drop=True)

print("New dataset 2 shape:", df2.shape)
display(df2.head())


for i, df in enumerate([df1, df2, df3], 1):
    print(f"Dataset {i}")
    print("Duplicate records:", df.duplicated().sum())


# ============================================================
# Transformation: midpoint estimates, column names and binary encoding
# ============================================================
# Midpoints are estimates; the assumed range bounds are from the notebook.
# Open intervals with no assumed bound become missing, not exact values.
d1 = df1.copy()
d2 = df2.copy()
d3 = df3.copy()

def range_to_midpoint(value, minimum=None, maximum=None):
    if pd.isna(value):
        return np.nan

    value = str(value).strip()

    # closed intervals
    match = re.fullmatch(
        r"(-?\d+(?:\.\d+)?)\s*-\s*(-?\d+(?:\.\d+)?)",
        value
    )

    if match:
        lower, upper = map(float, match.groups())
        return (lower + upper) / 2

    # open lower interval
    if value.startswith("<") and minimum is not None:
        upper = float(value[1:].strip())
        return (minimum + upper) / 2

    # open closed interval
    if value.startswith(("≥", ">=")) and maximum is not None:
        lower = float(
            value.replace("≥", "").replace(">=", "").strip()
        )
        return (lower + maximum) / 2

    return np.nan


# ages are 0-100
d2["age"] = d2["age"].apply(
    lambda x: range_to_midpoint(x, minimum=0, maximum=100)
)

# for creatinine and potassium assume minimum 0
for col in ["sc", "pot"]:
    d2[col] = d2[col].apply(
        lambda x: range_to_midpoint(x, minimum=0)
          )

# all other fields, convert closed intervals only
for col in ["hemo", "sod", "grf"]:
    d2[col] = d2[col].apply(range_to_midpoint)

print("Converted UCI dataset:")
display(d2[["age", "sc", "hemo", "sod", "pot", "grf"]].head(10))

print("\nMissing values:")
print(d2[["age", "sc", "hemo", "sod", "pot", "grf"]].isna().sum())


comparison = pd.DataFrame({
    "original_sc": df2["sc"],
    "converted_sc": d2["sc"],
    "original_pot": df2["pot"],
    "converted_pot": d2["pot"],
    "original_grf": df2["grf"],
    "converted_grf": d2["grf"]
})

display(comparison.head(15))

print("\nsc originally:")
print(df2["sc"].value_counts(dropna=False))

print("\npotassium originally:")
print(df2["pot"].value_counts(dropna=False))


# df1
d1 = d1.rename(columns={
    "Age": "age",
    "Hemoglobin": "hemoglobin",
    "Sodium": "sodium",
    "Potassium": "potassium",
    "Serum_Creatinine": "serum_creatinine",
    "eGFR": "egfr",
    "Diabetes": "diabetes",
    "Hypertension": "hypertension"
})

# df2
# most inconsistent with respect to other table so keep names different
d2 = d2.rename(columns={
    "age": "age",
    "hemo": "hemoglobin",
    "sod": "sodium",
    "pot": "potassium_estimated",
    "sc": "serum_creatinine_estimated",
    "grf": "egfr_estimated",
    "dm": "diabetes",
    "htn": "hypertension"
})

# df3
d3 = d3.rename(columns={
    "Age": "age",
    "Hemoglobin": "hemoglobin",
    "Sodium": "sodium",
    "Potassium": "potassium",
    "Serum_Creatinine": "serum_creatinine",
    "eGFR": "egfr",
    "Diabetes": "diabetes",
    "Hypertension": "hypertension"
})

print("new column names standardized.")


# standardize the binary across tables
binary_map = {
    "yes": 1,
    "no": 0,
    "1": 1,
    "0": 0,
    "1.0": 1,
    "0.0": 0
}

for df in [d1, d2, d3]:
    for col in ["diabetes", "hypertension"]:
        df[col] = (
            df[col].astype("string")
            .str.strip()
            .str.lower()
            .map(binary_map)
        )

#dataset sources
d1["data_source"] = "Kaggle_Risk"
d2["data_source"] = "UCI"
d3["data_source"] = "Kaggle_2025"

# rename targets of each table
d1 = d1.rename(columns={
    "CKD_Risk": "ckd_risk_category",
    "CKD_Risk_Score": "ckd_risk_score"
})

d2 = d2.rename(columns={
    "class": "ckd_diagnosis"
})

d3 = d3.rename(columns={
    "CKD_Flag_Early": "ckd_early_flag"
})

# combine tables
integrated = pd.concat(
    [d1, d2, d3],
    ignore_index=True,
    sort=False
)

print("Integrated shape:", integrated.shape)

print("\nRows by source:")
print(integrated["data_source"].value_counts())

display(integrated.head())


for col in ["diabetes", "hypertension"]:
    print(col, integrated[col].unique())


# Initial feature compatibility selection (required to reproduce the notebook).
# The original source CSVs retain the excluded clinical attributes.
#copy integrated dataset
clean = integrated.copy()

#combine equivalent columns if they exist
for common, estimated in [
    ("age", "age_estimated"),
    ("hemoglobin", "hemoglobin_estimated"),
    ("sodium", "sodium_estimated")
]:
    if estimated in clean.columns:
        clean[common] = clean[common].combine_first(
            clean[estimated]
        )

#keep the following
keep = [
    "data_source",
    "Patient_ID",
    "age",
    "hemoglobin",
    "sodium",
    "diabetes",
    "hypertension",
    "ckd_risk_category",
    "ckd_risk_score",
    "ckd_diagnosis",
    "ckd_early_flag"
]

#include only columns that exist
keep = [col for col in keep if col in clean.columns]

clean = clean[keep].copy()

print("after only keeping common fields, we have...", clean.shape)
display(clean.head())


clean.to_csv("CKD_Integrated_Final.csv", index=False)


# ============================================================
# Cleaning: missing-value analysis and exploratory imputation
# ============================================================
# Overall missing values
missing = clean.isnull().sum().sort_values(ascending=False)
missing_pct = (clean.isnull().mean() * 100).round(2)

missing_summary = pd.DataFrame({
    "Missing_Count": missing,
    "Missing_Percent": missing_pct
})

print("=== Overall Missing Values ===")
display(missing_summary)

# Missing values by data source
print("\n=== Missing Values by Data Source ===")
for source in clean["data_source"].unique():
    subset = clean[clean["data_source"] == source]
    miss = subset.isnull().sum()
    miss = miss[miss > 0]
    if len(miss) > 0:
        print(f"\n{source} ({len(subset)} rows):")
        print(miss)
    else:
        print(f"\n{source}: No missing values")


# Full-dataset imputation is for reproducing the descriptive notebook analysis.
# Never use this copy as input for held-out performance evaluation.
# Create a copy for imputation
clean_imputed = clean.copy()

# Median imputation for numerical features
for col in ["age", "hemoglobin", "sodium"]:
    median_val = clean_imputed[col].median()
    clean_imputed[col] = clean_imputed[col].fillna(median_val)
    print(f"Imputed {col} with median = {median_val}")

# Mode imputation for binary features
for col in ["diabetes", "hypertension"]:
    mode_val = clean_imputed[col].mode()[0]
    clean_imputed[col] = clean_imputed[col].fillna(mode_val)
    print(f"Imputed {col} with mode = {mode_val}")

print("\nMissing values after imputation (features only):")
print(clean_imputed[["age", "hemoglobin", "sodium", "diabetes", "hypertension"]].isnull().sum())


# Find some rows that originally had missing values
original_null_rows = clean[clean[["age", "hemoglobin", "sodium"]].isnull().any(axis=1)].head(5)

print("=== BEFORE imputation ===")
display(original_null_rows[["data_source", "Patient_ID", "age", "hemoglobin", "sodium", "diabetes", "hypertension"]])

print("\n=== AFTER imputation ===")
display(clean_imputed.loc[original_null_rows.index, ["data_source", "Patient_ID", "age", "hemoglobin", "sodium", "diabetes", "hypertension"]])


# Functional dependencies (original exploratory tests).
# Missing IDs are grouped together; repeated visits need not satisfy these
# dependencies. These tests do not establish a valid primary key.
def check_functional_dependency(df, X, Y):
  grouped = df.groupby(X, dropna=False)[Y].nunique(dropna=False)
  max_unique = grouped.max()
  is_fd = max_unique == 1
  print(f"Function Dependency {X} -> {Y} | Holds: {is_fd} (Max unique {Y} per {X}: {max_unique})")
  return is_fd

fd_df = pd.read_csv("CKD_Integrated_Final.csv", low_memory=False)


# 1. Identifier-to-Source
check_functional_dependency(fd_df, "Patient_ID", "data_source")

# 2. Identifier-to-Attributes
check_functional_dependency(fd_df, "Patient_ID", "age")
check_functional_dependency(fd_df, "Patient_ID", "hemoglobin")
check_functional_dependency(fd_df, "Patient_ID", "sodium")

# 3. Biological Relationships
check_functional_dependency(fd_df, "age", "hemoglobin")
check_functional_dependency(fd_df, "sodium", "diabetes")
check_functional_dependency(fd_df, "hemoglobin", "hypertension")

# 4. Target and Source
check_functional_dependency(fd_df, "ckd_risk_category", "data_source")
check_functional_dependency(fd_df, "ckd_diagnosis", "data_source")


p00001_rows = fd_df[fd_df["Patient_ID"].astype(str).str.lower().isin(["p00001"])]
print(f"Total records found for Patient P00001: {len(p00001_rows)}")
print(p00001_rows[["data_source", "Patient_ID", "age", "hemoglobin", "sodium"]])


# Outlier detection: flag with |z| > 3; retain observations.
outlier_cols = ["age", "hemoglobin", "sodium"]
outlier_df = clean_imputed.copy()

summary = []
for col in outlier_cols:
    mean = outlier_df[col].mean()
    std = outlier_df[col].std()
    outlier_df[col + "_z"] = (outlier_df[col] - mean) / std
    n_out = (outlier_df[col + "_z"].abs() > 3).sum()
    summary.append({
        "attribute": col,
        "mean": round(mean, 2),
        "std": round(std, 2),
        "lower bound (mean-3σ)": round(mean - 3 * std, 2),
        "upper bound (mean+3σ)": round(mean + 3 * std, 2),
        "outliers": n_out,
        "outliers %": round(100 * n_out / len(outlier_df), 2),
    })

print("=== Z-score outlier detection (|z| > 3) ===")
display(pd.DataFrame(summary))


for col in outlier_cols:
    out = outlier_df[outlier_df[col + "_z"].abs() > 3]
    out = out.reindex(out[col + "_z"].abs().sort_values(ascending=False).index)
    print(f"\n=== Top 5 outliers for {col} ===")
    display(out[["data_source", "Patient_ID", col, col + "_z"]].head(5).round(2))


# ============================================================
# Feature selection: correlation and redundancy check
# ============================================================
features = [
    "age",
    "hemoglobin",
    "sodium",
    "diabetes",
    "hypertension"
]

correlation_matrix = clean[features].corr()

plt.figure(figsize=(8, 6))

sns.heatmap(
    correlation_matrix,
    annot=True,
    cmap="coolwarm",
    vmin=-1,
    vmax=1
)

plt.title("Feature Correlation Matrix")
plt.tight_layout()
plt.savefig("CKD_Feature_Correlation.png", dpi=150)
plt.show()


for i in range(len(features)):
    for j in range(i + 1, len(features)):

        correlation = correlation_matrix.iloc[i, j]

        if abs(correlation) >= 0.9:
            print(
                features[i],
                features[j],
                correlation
            )


# Keep all five candidate features for the modelling handoff.
# Correlation is descriptive; predictive relevance still requires evaluation.
print("Dataset 1 target:")
print(d1["ckd_risk_category"].value_counts(dropna=False))

print("\nDataset 2 target:")
print(d2["ckd_diagnosis"].value_counts(dropna=False))

print("\nDataset 3 target:")
print(d3["ckd_early_flag"].value_counts(dropna=False))


# Export the non-imputed data, including its separate target columns.
clean.to_csv(
    "CKD_Prepared_Dataset.csv",
    index=False
)

print("Final dataset shape:", clean.shape)

print("\nMissing values:")
print(clean.isna().sum())

print("\nData types:")
print(clean.dtypes)

print("\nRecords by source:")
print(clean["data_source"].value_counts())
