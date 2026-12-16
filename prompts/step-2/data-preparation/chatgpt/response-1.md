# **Data Preparation – Data Cleaning**

## **1. Objective**

The objective of data cleaning is to identify and address data quality problems in the integrated CKD dataset while preserving valid clinical information.

Based on the Phase 1 documentation, the integrated dataset contains observations from three sources with different measurement formats, patient identifiers, and target variables.

The main areas to examine are:

- Missing values
- Duplicate records
- Inconsistent values
- Functional dependencies
- Outliers

The following recommendations use the Phase 1 information available to me. I have not executed the code against the final integrated CSV, so the code will generate the actual results when executed in Google Colab.

## **2. Missing-value analysis**

### **Recommendation**

Before treating missing values, distinguish between:

- **Actual missing values:** A measurement was expected but was not recorded.
- **Structural missing values:** An attribute does not exist in a particular source dataset.
- **Unrecognized values:** A recorded value could not be interpreted correctly.

This distinction is important because the three source datasets do not contain identical attributes.

For numerical features, I recommend considering median imputation because the median is less sensitive to extreme values than the mean.

For binary and categorical features, mode imputation is a reasonable initial approach.

However, target variables should not be imputed, and imputation parameters must be calculated from training data only.

### **Python implementation**

The following code assumes that the integrated DataFrame is named `integrated` and that its source column is named `data_source`. Adjust the column names if your final integration schema differs.

```
import pandas as pdimport numpy as npclean = integrated.copy()print("Initial dataset shape:", clean.shape)# Overall missing-value analysismissing_summary = pd.DataFrame({    "Missing_Count": clean.isna().sum(),    "Missing_Percent": (        clean.isna().mean() * 100    ).round(2)})display(    missing_summary.sort_values(        "Missing_Count",        ascending=False    ))
```

### **Missing values by source**

```
missing_by_source = (    clean.groupby("data_source")    .agg(lambda x: x.isna().sum()))display(missing_by_source)
```

```
missing_pct_by_source = (    clean.groupby("data_source")    .agg(lambda x: x.isna().mean() * 100)    .round(2))display(missing_pct_by_source)
```

The source-level analysis helps identify whether missing values occur throughout the integrated dataset or are concentrated in one source.

A column with 100% missing values within a particular source should be investigated against the source schema before any imputation decision is made.

### **Recommended imputation implementation**

```
def impute_features(train, validation,                    numerical_cols, categorical_cols):    train = train.copy()    validation = validation.copy()    imputation_values = {}    # Median imputation    for col in numerical_cols:        median = train[col].median()        if pd.notna(median):            train[col] = train[col].fillna(median)            validation[col] = validation[col].fillna(median)            imputation_values[col] = median    # Mode imputation    for col in categorical_cols:        modes = train[col].mode()        if not modes.empty:            mode = modes.iloc[0]            train[col] = train[col].fillna(mode)            validation[col] = validation[col].fillna(mode)            imputation_values[col] = mode    return train, validation, imputation_values
```

This function should be called after the team establishes the training and evaluation datasets. It should only receive features for which imputation is appropriate.

Structural missing values and missing target labels should not be included.

## **3. Duplicate detection**

### **Recommendation**

Distinguish between three types of repeated information:

| Type                                          | Recommended treatment                             |
| --------------------------------------------- | ------------------------------------------------- |
| Exact duplicate source records                | Investigate and remove if confirmed as duplicates |
| Repeated patient observations                 | Retain                                            |
| Matching patient IDs across different sources | Do not assume they identify the same patient      |

The Bangladesh dataset contains longitudinal patient observations. A patient may therefore appear multiple times with different measurements.

Removing records solely because their patient identifiers match could result in the loss of valid information.

### **Python implementation**

If the original source DataFrames remain available in the notebook, examine exact duplicates before integration.

```
datasets = {    "Dataset 1": df1,    "Dataset 2": df2,    "Dataset 3": df3}duplicate_summary = []for name, df in datasets.items():    duplicate_count = df.duplicated().sum()    duplicate_summary.append({        "Dataset": name,        "Total_Records": len(df),        "Duplicate_Records": duplicate_count    })display(pd.DataFrame(duplicate_summary))
```

### **Inspect potential duplicates**

```
for name, df in datasets.items():    duplicates = df[df.duplicated(keep=False)]    print(f"\n{name}")    print("Records involved in duplicates:", len(duplicates))    display(duplicates.head())
```

If duplicates are confirmed to be accidental, use:

```
df_cleaned = df.drop_duplicates().reset_index(drop=True)
```

Unique observation identifiers generated during integration should not be used to determine whether the original records are duplicates, because these identifiers can make identical observations appear different.

## **4. Inconsistent values**

### **Recommendation**

Inspect the values of categorical and binary attributes to identify unexpected representations.

For example, diabetes and hypertension should contain only the documented categories for each source.

The Phase 1 documentation also identifies blood pressure categories in Dataset 2 that must not be treated as continuous blood pressure measurements.

At this stage, I recommend identifying and reporting inconsistent values rather than automatically replacing them.

### **Python implementation**

```
binary_cols = [    "diabetes",    "hypertension"]for col in binary_cols:    if col in clean.columns:        print(f"\nAttribute: {col}")        display(            clean.groupby("data_source")[col]            .value_counts(dropna=False)        )
```

If these attributes have already been standardized into numerical binary values during integration, validate them as follows:

```
for col in binary_cols:    if col in clean.columns:        invalid_mask = (            clean[col].notna()            & ~clean[col].isin([0, 1])        )        invalid_rows = clean[invalid_mask]        print(f"{col}: {len(invalid_rows)} invalid values")        display(invalid_rows.head())
```

Unexpected values should be inspected against the original dataset before they are corrected or classified as missing.

This prevents the introduction of artificial or incorrect clinical information.

## **5. Functional dependency analysis**

### **Recommendation**

A functional dependency \\(X\rightarrow Y\\) holds when every value of \\(X\\) determines exactly one value of \\(Y\\).

Functional dependency analysis can help identify inconsistent identifiers, conflicting records, and incorrect assumptions about relationships between attributes.

However, not all functional dependency violations indicate data quality problems.

For example:

| Proposed dependency          | Interpretation                                   |
| ---------------------------- | ------------------------------------------------ |
| Observation ID → Data source | Expected to hold for unique observation IDs      |
| Patient ID → Age             | May not hold because patients age between visits |
| Patient ID → Hemoglobin      | May not hold because measurements change         |
| Age → Hemoglobin             | Not expected to hold                             |
| Sodium → Diabetes            | Not expected to hold                             |

Patient-level dependencies should account for the source dataset and observation date when available.

### **Python implementation**

```
def check_functional_dependency(df, X, Y):    if isinstance(X, str):        X = [X]    # Exclude missing determinants    valid = df.dropna(subset=X + [Y])    grouped = (        valid.groupby(X)[Y]        .nunique()    )    violations = grouped[grouped > 1]    return {        "Dependency": f"{X} -> {Y}",        "Holds_On_Observed_Records": (            len(grouped) > 0 and violations.empty        ),        "Groups_Checked": len(grouped),        "Violating_Groups": len(violations),        "Maximum_Unique_Values": grouped.max()    }
```

### **Example dependency checks**

```
dependencies = [    (["data_source", "Patient_ID"], "age"),    (["data_source", "Patient_ID"], "hemoglobin"),    (["data_source", "Patient_ID"], "sodium"),    ("age", "hemoglobin"),    ("sodium", "diabetes"),    ("hemoglobin", "hypertension")]fd_results = []for X, Y in dependencies:    determinants = X if isinstance(X, list) else [X]    required_cols = determinants + [Y]    if all(col in clean.columns for col in required_cols):        fd_results.append(            check_functional_dependency(clean, X, Y)        )display(pd.DataFrame(fd_results))
```

The results should be interpreted according to the meaning of each attribute. A medical relationship or statistical association does not necessarily constitute a functional dependency.

## **6. Outlier detection**

### **Recommendation**

I recommend using the z-score method and the interquartile range (IQR) method to identify potential numerical outliers.

The z-score measures the distance of a value from the mean in units of standard deviation.

\\[ z_i=\frac{x_i-\mu}{\sigma} \\]

A common detection threshold is:

\\[ |z_i|>3 \\]

The IQR method identifies values outside the following boundaries:

\\[ IQR=Q_3-Q_1 \\]

\\[ \text{Lower bound}=Q_1-1.5(IQR) \\]

\\[ \text{Upper bound}=Q_3+1.5(IQR) \\]

The IQR method is less sensitive to extreme values and does not require a normally distributed feature.

**Z-score method**

Flags values more than three standard deviations from the mean.

**IQR method**

Flags values outside the boundaries calculated from the quartiles.

Because the datasets contain medical observations from different populations, I also recommend examining outliers by source.

### **Python implementation**

```
numerical_cols = [    "age",    "hemoglobin",    "sodium"]outlier_summary = []for col in numerical_cols:    if col not in clean.columns:        continue    if not pd.api.types.is_numeric_dtype(clean[col]):        print(f"{col} skipped: not an exact numerical column")        continue    values = clean[col].dropna()    if values.empty:        continue    # Z-score method    mean = values.mean()    std = values.std()    if pd.notna(std) and std > 0:        z_scores = (values - mean) / std        z_outliers = z_scores.abs() > 3    else:        z_outliers = pd.Series(False, index=values.index)    # IQR method    q1 = values.quantile(0.25)    q3 = values.quantile(0.75)
```

### **Outlier inspection by source**

```
for source, subset in clean.groupby("data_source"):    print(f"\nData source: {source}")    for col in numerical_cols:        if col not in subset.columns:            continue        if not pd.api.types.is_numeric_dtype(subset[col]):            continue        std = subset[col].std()        if pd.isna(std) or std == 0:            continue        z_scores = (            subset[col] - subset[col].mean()        ) / std        outliers = subset[z_scores.abs() > 3]        print(f"{col}: {len(outliers)} potential outliers")        display(outliers.head())
```

### **Recommended outlier treatment**

I do not recommend automatically removing all detected outliers.

In medical datasets, extreme measurements can represent valid observations associated with disease. Removing these observations could reduce the amount of clinically relevant information available to the model.

Where measurements are represented by numerical intervals, standard z-score and IQR calculations should not be applied directly to the interval strings. These measurements require separate, interval-aware validation.

Only remove or correct observations when there is sufficient evidence that they are incorrect.

## **7. Before-and-after validation**

The final cleaning stage should measure and document the effects of the applied operations.

```
def dataset_summary(df):    return {        "Rows": len(df),        "Columns": len(df.columns),        "Missing_Values": df.isna().sum().sum(),        "Exact_Duplicates": df.duplicated().sum()    }comparison = pd.DataFrame({    "Before_Cleaning": dataset_summary(integrated),    "After_Cleaning": dataset_summary(clean)})comparison["Difference"] = (    comparison["After_Cleaning"]    - comparison["Before_Cleaning"])display(comparison)
```

### **Validate observations retained by source**

```
source_comparison = pd.concat([    integrated["data_source"]        .value_counts()        .rename("Before_Cleaning"),    clean["data_source"]        .value_counts()        .rename("After_Cleaning")], axis=1).fillna(0)source_comparison["Difference"] = (    source_comparison["After_Cleaning"]    - source_comparison["Before_Cleaning"])display(source_comparison)
```

These summaries will show the actual effects once the validated cleaning decisions have been applied.

## **8. Summary of recommendations**

| Data quality issue         | Recommended method               | Recommended treatment                  |
| -------------------------- | -------------------------------- | -------------------------------------- |
| Numerical missing values   | Missing-value analysis           | Median imputation where appropriate    |
| Categorical missing values | Frequency analysis               | Mode imputation where appropriate      |
| Structural missing values  | Source-level analysis            | Preserve unless justified otherwise    |
| Duplicate records          | Exact duplicate detection        | Remove confirmed accidental duplicates |
| Repeated patient visits    | Patient and observation analysis | Retain                                 |
| Inconsistent values        | Domain and category validation   | Correct only verified errors           |
| Functional dependencies    | Grouped uniqueness analysis      | Investigate meaningful violations      |
| Numerical outliers         | Z-score and IQR                  | Inspect before removal                 |

## **Conclusion**

The primary objective of cleaning should be to improve data quality without changing the original meaning of the observations.

I recommend retaining potentially valid medical outliers, preserving repeated patient observations, and applying median or mode imputation only where justified. All data-dependent imputation parameters should be calculated from training data when the team establishes its evaluation procedure.

The proposed validation code measures changes in data quality. The effect on predictive performance cannot be established until the team trains the baseline model and evaluates the cleaned dataset using the agreed F1 metric.
