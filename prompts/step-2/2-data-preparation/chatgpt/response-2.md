# **Data Preparation – Data Transformation**

## **1. Objective**

The objective of data transformation is to convert compatible attributes into consistent representations suitable for machine learning while preserving the meaning of the original data.

Based on the Phase 1 documentation, the three CKD datasets contain differences in:

- Numerical representations
- Categorical and binary encodings
- Numerical intervals
- Measurement units
- Target variable definitions

These differences must be addressed before the datasets can be used for modeling.

The following implementation assumes that the cleaned integrated DataFrame is named `clean`. The code has not been executed against the final integrated dataset.

## **2. Attribute compatibility**

Some attributes appear in all three datasets but are represented differently.

| Attribute              | Dataset 1 | Dataset 2       | Dataset 3 |
| ---------------------- | --------- | --------------- | --------- |
| Age                    | Numerical | Interval        | Numerical |
| Hemoglobin             | Numerical | Interval        | Numerical |
| Sodium                 | Numerical | Interval        | Numerical |
| Diabetes               | Yes/No    | 0/1             | 0/1       |
| Hypertension           | Yes/No    | 0/1             | 0/1       |
| Diastolic BP           | Numerical | Binary category | Numerical |
| Serum creatinine       | Numerical | Interval        | Numerical |
| Potassium              | Numerical | Interval        | Numerical |
| Kidney filtration rate | eGFR      | grf intervals   | eGFR      |

Although these attributes describe similar concepts, their compatibility cannot be established solely from their names.

Measurement units, definitions, and representations should be verified before combining them into common numerical features.

## **3. Numerical data type conversion**

### **Recommendation**

Numerical attributes should have consistent numerical data types.

However, numerical interval strings should not be converted directly using `pd.to_numeric()` because this could replace valid interval observations with missing values.

Only attributes confirmed to contain exact numerical measurements should undergo direct numerical conversion.

### **Python implementation**

```
import pandas as pdimport numpy as nptransformed = clean.copy()numerical_cols = [    "age",    "hemoglobin",    "sodium"]conversion_summary = []for col in numerical_cols:    if col not in transformed.columns:        continue    original = transformed[col].copy()    converted = pd.to_numeric(        original,        errors="coerce"    )    invalid_mask = original.notna() & converted.isna()    conversion_summary.append({        "Attribute": col,        "Original_Type": str(original.dtype),        "New_Type": str(converted.dtype),        "Unrecognized_Values": invalid_mask.sum()    })    if invalid_mask.any():
```

This approach identifies values that cannot be converted without silently replacing them with missing values.

If a column contains interval representations, it should be processed using an interval-aware transformation.

## **4. Numerical interval transformation**

### **Recommendation**

Dataset 2 represents several numerical attributes using intervals rather than exact measurements.

For closed intervals, one possible transformation is to calculate the midpoint:

\\[ x\_{\text{midpoint}}=\frac{x\_{\text{lower}}+x\_{\text{upper}}}{2} \\]

For example:

| Original representation | Midpoint |
| ----------------------- | -------- |
| 12–20                   | 16       |
| 11.3–12.6               | 11.95    |
| 138–143                 | 140.5    |

However, this transformation assumes that the midpoint is a reasonable representation of the unknown measurement.

Open-ended intervals are more difficult to transform because one boundary is unknown.

A midpoint can be calculated for a bounded interval. An open-ended interval requires an additional assumption.

I recommend preserving the original intervals, their boundaries, and their representation types. Midpoints can be generated as additional estimated values where appropriate.

### **Python implementation**

```
import redef parse_measurement(value):    result = {        "raw": value,        "lower": np.nan,        "upper": np.nan,        "midpoint": np.nan,        "type": "unrecognized"    }    if pd.isna(value):        result["type"] = "missing"        return result    value = str(value).strip()    # Exact numerical value    try:        number = float(value)        if np.isfinite(number):            result.update({                "lower": number,                "upper": number,                "midpoint": number,                "type": "exact"            })        return result    except ValueError:        pass    # Closed interval
```

### **Apply the transformation to Dataset 2**

The following example uses the cleaned Dataset 2 before its original measurement strings are discarded.

```
interval_cols = [    "age",    "hemo",    "sod",    "sc",    "pot",    "grf"]d2_transformed = df2.copy()for col in interval_cols:    if col not in d2_transformed.columns:        continue    parsed = (        d2_transformed[col]        .apply(parse_measurement)        .apply(pd.Series)    )    parsed.columns = [        f"{col}_{name}"        for name in parsed.columns    ]    d2_transformed = pd.concat(        [d2_transformed, parsed],        axis=1    )    print(f"\n{col} representation types:")    display(        d2_transformed[f"{col}_type"]
```

If Phase 1 has already preserved these boundaries and representation types, reuse those columns rather than generating duplicate representations.

### **Validation**

```
for col in interval_cols:    type_col = f"{col}_type"    if type_col not in d2_transformed.columns:        continue    unrecognized = d2_transformed[        d2_transformed[type_col] == "unrecognized"    ]    print(f"{col}: {len(unrecognized)} unrecognized values")    display(unrecognized[[col]].head())
```

Open-ended intervals should not receive arbitrary midpoint values unless their missing boundaries can be justified using reliable source documentation.

## **5. Binary variable encoding**

### **Recommendation**

Binary attributes should use a consistent numerical representation across all three datasets.

For example:

| Original value | Transformed value |
| -------------- | ----------------- |
| Yes            | 1                 |
| No             | 0                 |
| `"1"`          | 1                 |
| `"0"`          | 0                 |
| Missing        | Missing           |

Before applying the mapping, verify that unexpected categories are not silently converted into missing values.

### **Python implementation**

```
binary_map = {    "yes": 1,    "no": 0,    "1": 1,    "0": 0,    "1.0": 1,    "0.0": 0}binary_cols = [    "diabetes",    "hypertension"]for col in binary_cols:    if col not in transformed.columns:        continue    normalized = (        transformed[col]        .astype("string")        .str.strip()        .str.lower()    )    unexpected = (        normalized.notna()        & ~normalized.isin(binary_map.keys())    )    if unexpected.any():        print(f"\nUnexpected categories in {col}:")        display(
```

### **Validation**

```
for col in binary_cols:    if col in transformed.columns:        print(f"\n{col}")        print("Data type:", transformed[col].dtype)        display(            transformed[col].value_counts(                dropna=False            )        )        assert transformed[col].dropna().isin([0, 1]).all()
```

This ensures that binary features contain only the expected values.

## **6. Categorical variable encoding**

### **Recommendation**

Nominal categorical variables should generally use one-hot encoding rather than arbitrary numerical encoding.

For example, assigning occupations the values 1, 2, and 3 could introduce an artificial ordering that does not exist in the original data.

| Occupation | Student | Employed | Retired |
| ---------- | ------- | -------- | ------- |
| Student    | 1       | 0        | 0       |
| Employed   | 0       | 1        | 0       |
| Retired    | 0       | 0        | 1       |

However, categorical attributes should only be combined across sources when their definitions and categories are compatible.

For example, the gender attribute in Dataset 1 and the sex attribute in Dataset 3 should remain separate unless their definitions have been verified.

### **Python implementation**

The encoder must be fitted on training data only.

```
from sklearn.preprocessing import OneHotEncoderencoder = OneHotEncoder(    handle_unknown="ignore",    sparse_output=False)
```

```
def encode_categories(X_train, X_validation, columns):    encoder = OneHotEncoder(        handle_unknown="ignore",        sparse_output=False    )    encoded_train = encoder.fit_transform(        X_train[columns]    )    encoded_validation = encoder.transform(        X_validation[columns]    )    return (        encoded_train,        encoded_validation,        encoder.get_feature_names_out(columns)    )
```

This function can be applied once the modeling team determines which categorical attributes are appropriate for the prediction task.

## **7. Measurement units and compatibility**

### **Recommendation**

Attributes must not be combined merely because they have similar names.

| Attribute                | Recommended handling                                          |
| ------------------------ | ------------------------------------------------------------- |
| Age                      | Combine if measured consistently in years                     |
| Hemoglobin               | Verify units before combining                                 |
| Sodium                   | Verify units before combining                                 |
| Diastolic blood pressure | Preserve binary and continuous representations separately     |
| Serum creatinine         | Verify units and preserve estimated versus exact measurements |
| Potassium                | Verify units and preserve estimated versus exact measurements |
| eGFR / grf               | Preserve separately until equivalence is verified             |
| Diabetes                 | Standardize verified binary encodings                         |
| Hypertension             | Standardize verified binary encodings                         |

The original columns and source information should remain available so that transformations can be traced back to the original measurements.

Any unit conversion must be supported by dataset documentation. A conversion should not be inferred solely from the observed numerical distribution.

## **8. Numerical feature scaling**

### **Recommendation**

The importance of numerical scaling depends on the selected machine learning model.

| Model                  | Scaling recommendation |
| ---------------------- | ---------------------- |
| Logistic regression    | Recommended            |
| K-nearest neighbors    | Recommended            |
| Support vector machine | Recommended            |
| Neural network         | Generally recommended  |
| Decision tree          | Generally unnecessary  |
| Random forest          | Generally unnecessary  |

For models that are sensitive to feature magnitude, standardization is a reasonable starting point.

\\[ z_i=\frac{x_i-\mu\_{\text{train}}}{\sigma\_{\text{train}}} \\]

Standardization places numerical attributes on comparable scales.

### **Python implementation**

```
from sklearn.preprocessing import StandardScalerdef scale_features(X_train, X_validation, numerical_cols):    X_train = X_train.copy()    X_validation = X_validation.copy()    scaler = StandardScaler()    X_train[numerical_cols] = scaler.fit_transform(        X_train[numerical_cols]    )    X_validation[numerical_cols] = scaler.transform(        X_validation[numerical_cols]    )    return X_train, X_validation, scaler
```

Scaling should be performed after appropriate missing-value treatment. The mean and standard deviation must be calculated from the training dataset only.

Binary attributes do not necessarily require scaling.

## **9. Target variable representation**

The three datasets contain different prediction targets.

| Dataset   | Target         | Representation      |
| --------- | -------------- | ------------------- |
| Dataset 1 | CKD risk       | Low, Moderate, High |
| Dataset 2 | CKD diagnosis  | CKD, Not CKD        |
| Dataset 3 | Early CKD flag | 0, 1                |

Dataset 1 represents an ordinal risk classification, while Dataset 2 represents a diagnosis and Dataset 3 represents an early CKD indicator.

I recommend encoding these targets separately.

```
risk_map = {    "low": 0,    "moderate": 1,    "high": 2}diagnosis_map = {    "notckd": 0,    "ckd": 1}if "ckd_risk_category" in transformed.columns:    transformed["ckd_risk_encoded"] = (        transformed["ckd_risk_category"]        .astype("string")        .str.strip()        .str.lower()        .map(risk_map)        .astype("Int64")    )if "ckd_diagnosis" in transformed.columns:    transformed["ckd_diagnosis_encoded"] = (        transformed["ckd_diagnosis"]        .astype("string")        .str.strip()        .str.lower()        .map(diagnosis_map)        .astype("Int64")    )
```

The original targets should be retained.

Although Dataset 2 and Dataset 3 both contain binary targets, assigning them the same numerical values does not establish that they represent the same clinical outcome.

## **10. Potential data leakage**

The following issues should be considered before modeling:

| Potential leakage       | Reason                                                 |
| ----------------------- | ------------------------------------------------------ |
| CKD risk score          | May directly determine the risk category               |
| Patient identifiers     | May allow the model to memorize patients               |
| Data source             | May reveal which target or labeling procedure applies  |
| Other target variables  | May contain outcome information                        |
| Repeated patient visits | The same patient could occur in training and test sets |
| Global imputation       | Uses information from evaluation records               |
| Global scaling          | Uses statistics from evaluation records                |

These attributes and procedures should be documented for review during feature selection and modeling.

In particular, the Bangladesh dataset should be evaluated using a split that prevents observations from the same patient from appearing in both training and evaluation sets.

## **11. Final transformation validation**

```
print("Before transformation:", clean.shape)print("After transformation:", transformed.shape)assert len(clean) == len(transformed), \    "Unexpected change in row count"validation_summary = pd.DataFrame({    "Before_Type": clean.dtypes.astype(str),    "After_Type": transformed.dtypes.astype(str),    "Missing_Before": clean.isna().sum(),    "Missing_After": transformed.isna().sum()})validation_summary["Missing_Difference"] = (    validation_summary["Missing_After"]    - validation_summary["Missing_Before"])display(validation_summary)
```

### **Source distribution validation**

```
source_validation = pd.concat([    clean["data_source"]        .value_counts()        .rename("Before"),    transformed["data_source"]        .value_counts()        .rename("After")], axis=1)source_validation["Difference"] = (    source_validation["After"]    - source_validation["Before"])display(source_validation)
```

The number of observations should remain unchanged during transformation unless a separate, justified cleaning operation is performed.

## **12. Summary of recommendations**

| Transformation             | Recommendation                                            |
| -------------------------- | --------------------------------------------------------- |
| Numerical conversion       | Convert verified exact measurements                       |
| Closed numerical intervals | Preserve boundaries and optionally calculate midpoints    |
| Open-ended intervals       | Preserve boundaries without inventing values              |
| Binary encoding            | Standardize to numerical 0 and 1                          |
| Categorical encoding       | Use one-hot encoding where appropriate                    |
| Measurement units          | Verify compatibility before combining                     |
| Scaling                    | Apply standardization when the selected model requires it |
| Target encoding            | Encode each prediction target separately                  |
| Data leakage               | Fit data-dependent transformations on training data only  |

## **Conclusion**

Data transformation should improve consistency without introducing unsupported assumptions about the original measurements.

I recommend standardizing compatible numerical and binary attributes, preserving interval information, and maintaining separate representations for attributes with uncertain compatibility.

The proposed validation checks measure representation consistency, missing-value changes, and observation retention. They do not establish an improvement in predictive performance. This improvement must be measured during modeling using the baseline F1 score.

No feature selection or model training has been performed at this stage. All execution results must be obtained from the actual dataset.
