# **1. Independent review of the initial implementation**

Your initial implementation follows an appropriate general strategy for integrating heterogeneous datasets into a single dataset for binary CKD classification.

Several aspects should be retained:

- Explicit attribute mapping instead of directly concatenating columns with different names.
- Standardization of numerical attributes and missing-value representations.
- Harmonization of target labels, with CKD represented by 1 and non-CKD by 0.
- Preservation of source information, original target labels and record identifiers for traceability.
- Identification of identical predictor profiles without automatically deleting observations.
- Separation of data integration from imputation, scaling, feature selection and model training.

However, successfully integrating 3,047 observations does not necessarily establish that the resulting dataset is clinically comparable or methodologically reliable.

The main areas requiring further validation are measurement units, target semantics, potential patient overlap, conflicting labels, data leakage and differences in feature distributions across sources.

## **2. Validation of the actual datasets**

I inspected the three uploaded CSV files and reproduced the main integration operations, including the numerical conversions, target harmonization and BUN conversion.

### **2.1. Dataset dimensions and target distribution**

| Dataset        | Observations | Original columns | Non-CKD (0) | CKD (1)   |
| -------------- | ------------ | ---------------- | ----------- | --------- |
| UCI            | 400          | 25               | 150         | 250       |
| BD-KDD         | 988          | 26               | 481         | 507       |
| Kaggle CKD     | 1,659        | 54               | 135         | 1,524     |
| **Integrated** | **3,047**    | —                | **766**     | **2,281** |

The reported total of 3,047 observations is correct.

### **Target distribution by dataset**

CKD

Non-CKD

UCI

400 observations

62.5%

37.5%

BD-KDD

988 observations

51.3%

48.7%

Kaggle CKD

1,659 observations

91.9%

8.1%

Integrated

3,047 observations

74.9%

25.1%

The integrated dataset is imbalanced, with approximately 74.9% positive observations. More importantly, the proportion of positive observations differs considerably between sources.

This creates a potential risk that subsequent models learn characteristics associated with dataset origin rather than CKD itself.

### **2.2. Semantic comparability of the selected attributes**

The six selected attributes are reasonable candidates because they represent clinically relevant measurements available across all three datasets.

| Standard attribute | UCI  | BD-KDD | Kaggle CKD                 | Expected standardized unit |
| ------------------ | ---- | ------ | -------------------------- | -------------------------- |
| Age                | age  | age    | Age                        | Years                      |
| Serum creatinine   | sc   | sc     | SerumCreatinine            | mg/dL                      |
| Blood urea         | bu   | bu     | BUNLevels                  | mg/dL of urea              |
| Sodium             | sod  | sod    | SerumElectrolytesSodium    | mEq/L                      |
| Potassium          | pot  | pot    | SerumElectrolytesPotassium | mEq/L                      |
| Hemoglobin         | hemo | hemo   | HemoglobinLevels           | g/dL                       |

However, matching column names and plausible numerical ranges do not independently establish that the original measurement units and collection methods are identical.

The main semantic concern is blood urea versus blood urea nitrogen (BUN). The remaining attributes appear reasonably comparable, conditional on confirmation of their units in the original dataset documentation.

**Recommendation:** Retain the six attributes provisionally, but explicitly document their assumed units, applied conversions and verification status.

### **2.3. Measurement harmonization**

Your conversion of Kaggle's BUN to blood urea is chemically justified, provided that BUN is expressed in mg/dL.

The conversion is:

\\[ \text{Blood urea (mg/dL)} =\text{BUN (mg/dL)}\times2.14 \\]

BUN measures the nitrogen component of urea rather than the mass of the entire urea molecule.

For example:

\\[ 25\text{ mg/dL BUN}\times2.14 =53.5\text{ mg/dL urea} \\]

Your implementation correctly applies this conversion only to Kaggle CKD, assuming that UCI and BD-KDD already express `bu` as blood urea in mg/dL.

The limitation is that the CSV files themselves do not establish all these units. In particular, the interpretation of BD-KDD's `bu` should be confirmed through its documentation.

I recommend retaining the conversion while explicitly recording this assumption rather than presenting it as fully verified.

### **2.4. Comparison of numerical distributions**

The following values were calculated from the uploaded datasets after applying your BUN conversion.

### **Median measurements by source**

Serum creatinineAssumed standardized unit: mg/dL

UCI

1.3

BD-KDD

7.52

Kaggle CKD

2.73

| Attribute        | UCI median | BD-KDD median | Kaggle median |
| ---------------- | ---------- | ------------- | ------------- |
| Age              | 55         | 51            | 54            |
| Serum creatinine | 1.30       | 7.52          | 2.73          |
| Blood urea       | 42.00      | 106.50        | 60.09         |
| Sodium           | 138.00     | 140.00        | 139.86        |
| Potassium        | 4.40       | 4.99          | 4.51          |
| Hemoglobin       | 12.65      | 12.10         | 13.91         |

Serum creatinine and blood urea show particularly substantial differences between datasets.

BD-KDD has a median serum creatinine of 7.52 mg/dL despite approximately half of its observations being classified as negative. This warrants further investigation of its measurement distributions, label definition and data-generation or collection methodology.

Additionally, some UCI measurements warrant verification:

| Attribute        | Observed minimum | Observed maximum |
| ---------------- | ---------------- | ---------------- |
| Serum creatinine | 0.4              | 76               |
| Blood urea       | 1.5              | 391              |
| Sodium           | 4.5              | 163              |
| Potassium        | 2.5              | 47               |
| Hemoglobin       | 3.1              | 17.8             |

For example, sodium of 4.5 mEq/L and potassium of 47 mEq/L are highly implausible clinical measurements and may indicate recording errors.

**Recommendation:** Flag potentially implausible measurements for review without automatically correcting, removing or imputing them during integration.

### **2.5. Missing-value consistency**

The uploaded datasets contain the following missing values after standardization:

| Attribute               | UCI     | BD-KDD | Kaggle CKD |
| ----------------------- | ------- | ------ | ---------- |
| Age                     | 9       | 0      | 0          |
| Serum creatinine        | 17      | 0      | 0          |
| Blood urea              | 19      | 0      | 0          |
| Sodium                  | 87      | 0      | 0          |
| Potassium               | 88      | 0      | 0          |
| Hemoglobin              | 52      | 0      | 0          |
| **Total missing cells** | **272** | **0**  | **0**      |

Of the 3,047 observations, 2,917 have complete predictor profiles and 130 have at least one missing predictor.

All missing predictor values originate from UCI.

This is another potential source-related bias. Subsequent preprocessing or modeling may indirectly learn dataset origin through missing-value patterns.

No imputation should be performed at this stage.

## **3. Methodological limitations and recommended improvements**

### **3.1. Target harmonization**

Your numerical target mapping is consistent with binary classification.

| Dataset    | Original negative | Original positive | Standardized target |
| ---------- | ----------------- | ----------------- | ------------------- |
| UCI        | notckd            | ckd               | 0 / 1               |
| BD-KDD     | 0                 | 1                 | 0 / 1               |
| Kaggle CKD | 0                 | 1                 | 0 / 1               |

However, numerical compatibility does not necessarily imply semantic compatibility.

The BD-KDD positive label is assumed to represent CKD for this project. That assumption should remain explicitly documented because kidney disease and chronic kidney disease are not necessarily equivalent.

Your existing `label_scope` column is therefore useful and should be retained as metadata.

I would also validate the feature distributions separately for each source and target class. This can help identify possible inconsistencies in the relationship between clinical measurements and diagnostic labels.

### **3.2. Exact duplicate detection**

The original implementation identifies observations with identical values across all six predictors.

The actual results are:

| Validation                            | Result |
| ------------------------------------- | ------ |
| Raw duplicate rows — UCI              | 0      |
| Raw duplicate rows — BD-KDD           | 0      |
| Raw duplicate rows — Kaggle CKD       | 0      |
| Exact matching predictor-profile rows | 0      |

Although no exact duplicates were identified, exact matching alone is insufficient to rule out patient overlap.

For example, the following hypothetical observations would not be identified as exact matches:

| Attribute        | Dataset A | Dataset B |
| ---------------- | --------- | --------- |
| Age              | 55        | 55        |
| Serum creatinine | 1.2       | 1.203     |
| Blood urea       | 42        | 42.01     |
| Sodium           | 138       | 138.02    |
| Potassium        | 4.4       | 4.39      |
| Hemoglobin       | 12.5      | 12.51     |

These observations could represent the same measurements recorded at different numerical precisions.

A straightforward improvement is to introduce rounded predictor-profile matching in addition to exact matching.

The rounded values should be used exclusively for duplicate detection. The original numerical measurements must remain unchanged in the integrated dataset.

### **3.3. Conflicting target labels**

The current implementation exports duplicate candidates but does not explicitly distinguish between:

- Matching profiles with consistent target labels.
- Matching profiles with conflicting target labels.
- Matching profiles within the same source.
- Matching profiles across different sources.

A matching profile with different target labels warrants particular attention because it could indicate inconsistent labeling, coincidental similarity or differences in diagnostic criteria.

However, even identical predictor profiles do not prove that two observations represent the same patient.

**Recommendation:** Export candidate matches with explicit cross-source and target-conflict indicators. Do not automatically delete observations or change their labels.

### **3.4. Rounded-profile validation results**

I tested two rounding strategies on the actual uploaded datasets.

| Attribute        | Moderate rounding | Coarse rounding |
| ---------------- | ----------------- | --------------- |
| Age              | 0 decimals        | 0 decimals      |
| Serum creatinine | 1 decimal         | 0 decimals      |
| Blood urea       | 0 decimals        | 0 decimals      |
| Sodium           | 0 decimals        | 0 decimals      |
| Potassium        | 1 decimal         | 0 decimals      |
| Hemoglobin       | 1 decimal         | 0 decimals      |

| Validation                     | Exact | Moderate | Coarse |
| ------------------------------ | ----- | -------- | ------ |
| Matching complete-profile rows | 0     | 0        | 0      |
| Cross-source matching rows     | 0     | 0        | 0      |
| Conflicting target rows        | 0     | 0        | 0      |

Neither rounding strategy identified additional matches.

This is still a useful improvement because it provides stronger validation than exact matching alone. However, rounding can miss similar observations that fall on opposite sides of a rounding boundary. It also cannot identify repeated patients whose measurements have changed over time.

Without shared patient identifiers, patient-level overlap cannot be conclusively excluded.

### **3.5. Potential data leakage**

Your integrated dataset contains six predictors and five additional columns.

The following distinction should be explicitly maintained:

| Column           | Role                 | Use as model input? |
| ---------------- | -------------------- | ------------------- |
| age              | Predictor            | Yes                 |
| serum_creatinine | Predictor            | Yes                 |
| blood_urea       | Predictor            | Yes                 |
| sodium           | Predictor            | Yes                 |
| potassium        | Predictor            | Yes                 |
| hemoglobin       | Predictor            | Yes                 |
| target           | Classification label | No                  |
| original_target  | Target metadata      | No                  |
| data_source      | Source metadata      | No                  |
| label_scope      | Label metadata       | No                  |
| record_id        | Record identifier    | No                  |

`original_target` would cause direct target leakage if accidentally included in the model.

`data_source`, `label_scope` and `record_id` could allow models to exploit source-specific characteristics rather than clinical relationships.

A simple improvement is to export two datasets:

- **Full integrated dataset:** Includes predictors, target and traceability metadata.
- **Modeling dataset:** Includes only the six predictors and the standardized target.

The full integrated dataset should remain available for source-aware validation and potential duplicate investigation before splitting.

This reduces the risk of accidental leakage without introducing statistical preprocessing.

### **3.6. Differences in the relationship between predictors and targets**

Comparing overall distributions is useful, but comparing measurements by source and target provides additional insight.

The following results were calculated from the uploaded datasets:

| Dataset    | Target | Median creatinine | Median blood urea | Median hemoglobin |
| ---------- | ------ | ----------------- | ----------------- | ----------------- |
| UCI        | 0      | 0.90              | 33.00             | 15.00             |
| UCI        | 1      | 2.25              | 53.00             | 10.90             |
| BD-KDD     | 0      | 7.10              | 102.00            | 12.10             |
| BD-KDD     | 1      | 7.71              | 110.00            | 12.10             |
| Kaggle CKD | 0      | 1.28              | 46.79             | 13.37             |
| Kaggle CKD | 1      | 2.84              | 60.94             | 13.93             |

### **Median serum creatinine by source and target**

Assumed unit: mg/dL

Non-CKD

CKD

**UCI**

0.90

2.25

**BD-KDD**

7.10

7.71

**Kaggle CKD**

1.28

2.84

These results reveal several important differences:

- UCI shows a substantial difference in creatinine and hemoglobin between positive and negative observations.
- BD-KDD shows elevated median creatinine in both classes, with relatively limited separation.
- Kaggle CKD shows higher median hemoglobin in positive observations, unlike UCI.

These differences do not necessarily establish that any dataset is invalid. However, they suggest that the relationship between predictors and targets is not consistent across all three sources.

Consequently, a model trained on the combined dataset could encounter conflicting patterns, potentially affecting its generalizability and F1-score.

I recommend documenting these differences during integration and evaluating their impact during the modeling stage, including performance by source.

# **4. Summary of proposed modifications**

The revised implementation retains your original integration strategy while introducing targeted validation improvements.

| Component               | Initial implementation          | Proposed improvement                                |
| ----------------------- | ------------------------------- | --------------------------------------------------- |
| Feature selection       | Six common attributes           | Retain all six                                      |
| Measurement conversion  | BUN × 2.14                      | Retain and document unit assumptions                |
| Target harmonization    | Binary mapping                  | Retain and document label assumptions               |
| Duplicate detection     | Exact matching                  | Exact and rounded matching                          |
| Target conflicts        | Not explicitly checked          | Identify conflicting labels among matching profiles |
| Source overlap          | Not explicitly checked          | Identify cross-source matching profiles             |
| Measurement validity    | Infinity check                  | Flag potentially implausible measurements           |
| Distribution validation | Missing values and class counts | Add numerical summaries by source and target        |
| Leakage prevention      | Metadata retained               | Export a predictor-and-target-only dataset          |
| Observation retention   | All observations                | Retain all observations pending review              |

The revised implementation does not introduce imputation, scaling, feature engineering, resampling, feature selection, splitting or modeling.

# **5. Complete revised Python implementation**

The following code is designed to run directly in Google Colab. I adjusted the filenames to match the three files attached to your current message.

```
from pathlib import Path    "label_scope",    "record_id",}.intersection(model_data.columns)# Preserve row correspondence for source-aware validation.metadata = integrated[    ["record_id", "data_source", "original_target", "label_scope"]].copy()metadata.insert(0, "row_index", integrated.index)# ==================================================# 8. SAVE INTEGRATED DATA AND VALIDATION REPORTS# ==================================================outputs = {    "ckd_integrated.csv": integrated,    "ckd_model_data.csv": model_data,    "ckd_metadata.csv": metadata,    "column_mapping.csv": pd.DataFrame(mapping_rows),    "exact_candidates.csv": exact_candidates,    "all_exact_candidates.csv": all_exact,    "rounded_candidates.csv": rounded_candidates,    "coarse_candidates.csv": coarse_candidates,    "duplicate_summary.csv": duplicate_summary,    "measurement_flags.csv": measurement_flags,}for filename, dataframe in outputs.items():    dataframe.to_csv(        OUTPUT_DIR / filename,        index=False    )# Preserve group labels in descriptive reports.target_counts.to_csv(    OUTPUT_DIR / "target_distribution.csv")target_proportions.to_csv(    OUTPUT_DIR / "target_proportions.csv")missing_summary.to_csv(    OUTPUT_DIR / "missing_summary.csv")source_summary.to_csv(    OUTPUT_DIR / "source_summary.csv")target_feature_summary.to_csv(    OUTPUT_DIR / "target_feature_summary.csv")print("\n--- FINAL VALIDATION ---")print("Original observations:", sum(raw_counts.values()))print("Integrated observations:", len(integrated))print("Observations removed:",      sum(raw_counts.values()) - len(integrated))print("Number of predictors:", len(FEATURES))print("Integrated dataset shape:", integrated.shape)print("Modeling dataset shape:", model_data.shape)print("\nIntegration completed successfully.")print("Results saved to:", OUTPUT_DIR)
```

# **6. Validation outputs and measured effects**

Based on my independent execution of the core validation operations against your uploaded CSV files, the revised implementation should produce the following results.

## **6.1. Dataset integrity**

Integrated observations

# **3,047**

100% retained

Common predictors

# **6**

Unchanged

Complete observations

# **2,917**

Incomplete observations

# **130**

Full integrated dataset

**3,047 × 11**

Modeling dataset

**3,047 × 7**

Expected output:

```
--- FINAL VALIDATION ---

Original observations: 3047
Integrated observations: 3047
Observations removed: 0
Number of predictors: 6
Integrated dataset shape: (3047, 11)
Modeling dataset shape: (3047, 7)
```

## **6.2. Duplicate and target-conflict validation**

```
--- DUPLICATE VALIDATION ---

Complete profiles: 2917
Incomplete profiles: 130
Exact matches including incomplete profiles: 0

Method          Candidates  Cross-source  Conflicts
Exact                    0             0          0
Rounded                  0             0          0
Coarse rounded           0             0          0
```

The additional checks do not change the dataset size but increase the coverage of duplicate validation.

## **6.3. Potentially implausible measurements**

Using the proposed review thresholds, six measurements are flagged in UCI.

| Source | Attribute        | Flagged value |
| ------ | ---------------- | ------------- |
| UCI    | Serum creatinine | 76.0          |
| UCI    | Serum creatinine | 32.0          |
| UCI    | Serum creatinine | 48.1          |
| UCI    | Sodium           | 4.5           |
| UCI    | Potassium        | 39.0          |
| UCI    | Potassium        | 47.0          |

These measurements are retained in the integrated dataset and exported separately for review.

The thresholds are proposed screening thresholds, not validated clinical reference ranges. In particular, severely elevated creatinine may represent genuine disease rather than an error.

## **6.4. Comparison with the initial implementation**

| Validation criterion                                      | Initial       | Revised |
| --------------------------------------------------------- | ------------- | ------- |
| Integrated observations                                   | 3,047         | 3,047   |
| Retention rate                                            | 100%          | 100%    |
| Common predictors                                         | 6             | 6       |
| Missing predictor values                                  | 272           | 272     |
| Exact duplicate candidates                                | 0             | 0       |
| Rounded duplicate candidates                              | Not evaluated | 0       |
| Conflicting target matches                                | Not evaluated | 0       |
| Potentially implausible measurements                      | Not evaluated | 6       |
| Explicitly excluded metadata columns from modeling export | No            | 4       |
| Source-specific feature summaries                         | No            | Yes     |
| Source-and-target feature summaries                       | No            | Yes     |
| Measurement unit assumptions documented                   | Partially     | Yes     |

The improvement is primarily methodological rather than quantitative. It increases the reliability, transparency and reproducibility of the integration process without unnecessarily modifying the observations.

# **7. Recommended output files**

The most important generated files are:

| File                         | Purpose                                                |
| ---------------------------- | ------------------------------------------------------ |
| `ckd_integrated.csv`         | Complete integrated dataset with traceability metadata |
| `ckd_model_data.csv`         | Six predictors and binary target                       |
| `ckd_metadata.csv`           | Source and record information for later validation     |
| `column_mapping.csv`         | Attribute mappings, units and conversion assumptions   |
| `duplicate_summary.csv`      | Summary of duplicate and conflict checks               |
| `exact_candidates.csv`       | Exact matching complete profiles                       |
| `rounded_candidates.csv`     | Potential matches after rounding                       |
| `measurement_flags.csv`      | Measurements requiring investigation                   |
| `source_summary.csv`         | Numerical distributions by source                      |
| `target_feature_summary.csv` | Predictor medians by source and target                 |
| `missing_summary.csv`        | Missing-value counts                                   |

The modeling dataset should not be shuffled independently of its metadata before source-aware validation and splitting.

# **8. Remaining limitations**

The revised implementation improves the integration methodology, but several limitations remain unresolved.

**Measurement documentation:** The original units are not independently confirmed by the CSV contents. The BUN conversion is mathematically correct under the stated unit assumptions.

**Target semantics:** BD-KDD's positive kidney disease label is treated as CKD under the project's assumption, rather than a verified diagnostic equivalence.

**Patient overlap:** Exact and rounded matching cannot conclusively establish that all observations represent different patients.

**Source heterogeneity:** The differences in feature distributions, missingness and class proportions may affect subsequent model performance. These differences should be evaluated during model validation rather than corrected arbitrarily during integration.

**Validation scope:** I inspected all three uploaded CSVs and independently executed the core integration, duplicate-screening, measurement-screening and distribution calculations. I did not execute the complete revised script end-to-end in Colab. The separate project requirements document was not among the three accessible attachments, so I relied on the requirements stated in your message.

# **9. Final recommendation**

I recommend retaining all 3,047 observations and the six selected attributes at this stage, conditional on documenting the measurement and target assumptions.

The most valuable improvements are the explicit detection of conflicting target labels, rounded-profile duplicate screening, measurement-quality flags, source-specific distribution analysis and separation of modeling predictors from metadata.

These changes provide a stronger foundation for subsequent classification while respecting the scope of data integration.

Importantly, **an improvement in F1-score cannot yet be claimed**. The measured improvements at this stage concern data integrity, validation coverage and leakage prevention. Any effect on classification performance must be established during subsequent modeling using a consistent evaluation protocol.

Code:

````from pathlib import Path
import numpy as np
import pandas as pd

DATA_DIR = Path("/content")
OUTPUT_DIR = DATA_DIR / "ckd_results"
OUTPUT_DIR.mkdir(exist_ok=True)

FILES = {
    "UCI": "UCI_Chronic_Kidney_Disease.csv",
    "BD-KDD": "BD-KDD Dataset.csv",
    "Kaggle CKD": "Chronic_Kidney_Dsease_data.csv",
}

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

ID_COL = {
    "UCI": None,
    "BD-KDD": "sl. no.",
    "Kaggle CKD": "patientid",
}

MISSING = {
    "", "?", "na", "n/a", "nan", "null", "none"
}

# Assumed standardized measurement units.
# Confirm against original dataset documentation.
UNITS = {
    "age": "years",
    "serum_creatinine": "mg/dL",
    "blood_urea": "mg/dL of urea",
    "sodium": "mEq/L",
    "potassium": "mEq/L",
    "hemoglobin": "g/dL",
}

# Rounding is used only for duplicate screening.
ROUNDING = {
    "age": 0,
    "serum_creatinine": 1,
    "blood_urea": 0,
    "sodium": 0,
    "potassium": 1,
    "hemoglobin": 1,
}

# Broad review thresholds, not clinical reference ranges.
# Values outside these limits are flagged, not removed.
REVIEW_LIMITS = {
    "age": (0, 120),
    "serum_creatinine": (0.1, 30),
    "blood_urea": (1, 400),
    "sodium": (100, 180),
    "potassium": (1.5, 10),
    "hemoglobin": (2, 25),
}

frames = []
raw_counts = {}
mapping_rows = []

# ==================================================
# 1. LOAD AND HARMONIZE EACH DATASET
# ==================================================

for source, filename in FILES.items():

    raw = pd.read_csv(
        DATA_DIR / filename,
        dtype="string",
        keep_default_na=False
    )

    raw.columns = raw.columns.str.strip().str.lower()

    assert raw.columns.is_unique, (
        f"{source}: duplicate column names"
    )

    raw_counts[source] = len(raw)

    print(f"\n{source}: {raw.shape}")
    print("Raw duplicate rows:", raw.duplicated().sum())

    # Standardize text and missing-value representations.
    clean = raw.apply(
        lambda s: s.str.strip().str.lower()
    )

    clean = clean.mask(clean.isin(MISSING))

    mapping = KAGGLE if source == "Kaggle CKD" else COMMON

    target_col = (
        "diagnosis" if source == "Kaggle CKD" else "class"
    )

    id_col = ID_COL[source]

    # Validate required columns before selecting them.
    required = list(mapping) + [target_col]

    if id_col:
        required.append(id_col)

    missing_columns = set(required) - set(clean.columns)

    assert not missing_columns, (
        f"{source}: missing columns {missing_columns}"
    )

    part = clean[list(mapping)].rename(
        columns=mapping
    ).copy()

    # Convert predictors to numerical values.
    for feature in FEATURES:

        part[feature] = pd.to_numeric(
            part[feature],
            errors="raise"
        ).astype(float)

    # Convert Kaggle BUN to blood urea.
    # Assumes BUN is expressed in mg/dL.
    if source == "Kaggle CKD":
        part["blood_urea"] *= 2.14

    # Document mappings, units and conversions.
    for original, standard in mapping.items():

        is_bun = (
            source == "Kaggle CKD"
            and original == "bunlevels"
        )

        mapping_rows.append({
            "data_source": source,
            "original_column": original,
            "standard_column": standard,
            "assumed_original_unit": (
                "mg/dL of BUN" if is_bun
                else UNITS[standard]
            ),
            "standard_unit": UNITS[standard],
            "multiplier": 2.14 if is_bun else 1,
            "unit_verification": (
                "Confirm with source documentation"
            ),
        })

    # ==================================================
    # 2. HARMONIZE TARGET VARIABLES
    # ==================================================

    codes = (
        {"ckd": 1, "notckd": 0}
        if source == "UCI"
        else {"0": 0, "1": 1}
    )

    labels = clean[target_col].map(codes)

    assert labels.notna().all(), (
        f"{source}: unexpected or missing target labels"
    )

    assert set(labels) == {0, 1}, (
        f"{source}: expected both target classes"
    )

    part["target"] = labels.astype(int)
    part["original_target"] = raw[target_col]
    part["data_source"] = source

    part["label_scope"] = (
        "Kidney disease assumed to be CKD"
        if source == "BD-KDD"
        else "CKD diagnosis"
    )

    # Preserve identifiers for traceability.
    ids = (
        clean[id_col]
        if id_col
        else pd.Series(
            range(1, len(part) + 1),
            index=part.index
        ).astype(str)
    )

    assert ids.notna().all()
    assert ids.is_unique

    part["record_id"] = source + ":" + ids.astype(str)

    frames.append(part)

# ==================================================
# 3. COMBINE DATASETS AND VALIDATE INTEGRITY
# ==================================================

integrated = pd.concat(frames, ignore_index=True)

assert integrated.groupby(
    "data_source"
).size().to_dict() == raw_counts

assert len(integrated) == sum(raw_counts.values())
assert integrated["record_id"].is_unique
assert integrated["target"].notna().all()
assert set(integrated["target"]) == {0, 1}

assert not np.isinf(
    integrated[FEATURES].to_numpy()
).any()

print("\nIntegrated shape:", integrated.shape)

# ==================================================
# 4. DETECT POTENTIAL DUPLICATE OBSERVATIONS
# ==================================================

def find_duplicate_candidates(data, rounding=None):

    # Only complete predictor profiles are compared.
    # Missing measurements are not evidence of a match.
    complete = data.dropna(subset=FEATURES)

    profiles = complete[FEATURES].copy()

    if rounding is not None:
        profiles = profiles.round(rounding)

    # Assign a group to each unique predictor profile.
    groups = profiles.groupby(
        FEATURES,
        sort=False
    ).ngroup()

    matching = groups.duplicated(keep=False)

    candidates = complete.loc[matching].copy()

    candidates["match_group"] = groups.loc[matching]

    grouped = candidates.groupby("match_group")

    # Determine whether matches involve multiple sources.
    candidates["cross_source"] = grouped[
        "data_source"
    ].transform("nunique").gt(1)

    # Determine whether matching profiles disagree on target.
    candidates["target_conflict"] = grouped[
        "target"
    ].transform("nunique").gt(1)

    candidates["match_type"] = (
        "rounded" if rounding is not None else "exact"
    )

    return candidates.sort_values("match_group")


# Exact matches, including incomplete profiles,
# are also retained as a separate diagnostic.
all_exact = integrated[
    integrated.duplicated(FEATURES, keep=False)
].copy()

exact_candidates = find_duplicate_candidates(integrated)

rounded_candidates = find_duplicate_candidates(
    integrated,
    rounding=ROUNDING
)

# Additional coarse-rounding sensitivity check.
coarse_candidates = find_duplicate_candidates(
    integrated,
    rounding={feature: 0 for feature in FEATURES}
)

print("\n--- DUPLICATE VALIDATION ---")

print("Complete profiles:",
      integrated[FEATURES].notna().all(axis=1).sum())

print("Incomplete profiles:",
      integrated[FEATURES].isna().any(axis=1).sum())

print("Exact matches including incomplete profiles:",
      len(all_exact))

duplicate_summary = []

for method, candidates in [
    ("Exact", exact_candidates),
    ("Rounded", rounded_candidates),
    ("Coarse rounded", coarse_candidates),
]:

    duplicate_summary.append({
        "method": method,
        "candidate_rows": len(candidates),
        "candidate_groups": candidates[
            "match_group"
        ].nunique(),
        "cross_source_rows": int(
            candidates["cross_source"].sum()
        ),
        "conflicting_target_rows": int(
            candidates["target_conflict"].sum()
        ),
    })

duplicate_summary = pd.DataFrame(duplicate_summary)

print(duplicate_summary.to_string(index=False))

# Candidate matches are not automatically removed.
if not exact_candidates.empty or not rounded_candidates.empty:
    print("Review candidate matches before splitting.")

# ==================================================
# 5. FLAG POTENTIALLY IMPLAUSIBLE MEASUREMENTS
# ==================================================

flagged_frames = []

for feature, (lower, upper) in REVIEW_LIMITS.items():

    values = integrated[feature]

    flagged = (
        values.notna()
        & ~values.between(lower, upper)
    )

    review = integrated.loc[
        flagged,
        ["record_id", "data_source", "target"]
    ].copy()

    review["attribute"] = feature
    review["value"] = values.loc[flagged]
    review["review_min"] = lower
    review["review_max"] = upper

    flagged_frames.append(review)

measurement_flags = pd.concat(
    flagged_frames,
    ignore_index=True
)

print("\n--- MEASUREMENT REVIEW ---")

print("Flagged measurements:", len(measurement_flags))

print(
    "Affected observations:",
    measurement_flags["record_id"].nunique()
)

if not measurement_flags.empty:
    print(measurement_flags.to_string(index=False))

# No measurements are corrected or removed.

# ==================================================
# 6. VALIDATE SOURCE AND TARGET DISTRIBUTIONS
# ==================================================

target_counts = pd.crosstab(
    integrated["data_source"],
    integrated["target"]
)

target_proportions = pd.crosstab(
    integrated["data_source"],
    integrated["target"],
    normalize="index"
).mul(100).round(2)

missing_summary = integrated.groupby(
    "data_source"
)[FEATURES].agg(
    lambda s: s.isna().sum()
)

# Descriptive summaries only.
source_summary = integrated.groupby(
    "data_source"
)[FEATURES].agg(
    ["min", "median", "max"]
).round(2)

target_feature_summary = integrated.groupby(
    ["data_source", "target"]
)[FEATURES].median().round(2)

print("\n--- TARGET DISTRIBUTION ---")
print(target_counts)

print("\n--- TARGET PROPORTIONS (%) ---")
print(target_proportions)

print("\n--- MISSING VALUES ---")
print(missing_summary)

print("\n--- FEATURE DISTRIBUTIONS BY SOURCE ---")
print(source_summary.to_string())

print("\n--- FEATURE MEDIANS BY SOURCE AND TARGET ---")
print(target_feature_summary.to_string())

# ==================================================
# 7. SEPARATE MODELING DATA FROM METADATA
# ==================================================

# Explicit predictor allowlist prevents accidental
# inclusion of identifiers or target-related metadata.
model_data = integrated[FEATURES + ["target"]].copy()

assert model_data.columns.tolist() == FEATURES + ["target"]
assert len(model_data) == len(integrated)

assert not {
    "original_target",
    "data_source",
    "label_scope",
    "record_id",
}.intersection(model_data.columns)

# Preserve row correspondence for source-aware validation.
metadata = integrated[
    ["record_id", "data_source", "original_target", "label_scope"]
].copy()

metadata.insert(0, "row_index", integrated.index)

# ==================================================
# 8. SAVE INTEGRATED DATA AND VALIDATION REPORTS
# ==================================================

outputs = {
    "ckd_integrated.csv": integrated,
    "ckd_model_data.csv": model_data,
    "ckd_metadata.csv": metadata,
    "column_mapping.csv": pd.DataFrame(mapping_rows),
    "exact_candidates.csv": exact_candidates,
    "all_exact_candidates.csv": all_exact,
    "rounded_candidates.csv": rounded_candidates,
    "coarse_candidates.csv": coarse_candidates,
    "duplicate_summary.csv": duplicate_summary,
    "measurement_flags.csv": measurement_flags,
}

for filename, dataframe in outputs.items():

    dataframe.to_csv(
        OUTPUT_DIR / filename,
        index=False
    )

# Preserve group labels in descriptive reports.
target_counts.to_csv(
    OUTPUT_DIR / "target_distribution.csv"
)

target_proportions.to_csv(
    OUTPUT_DIR / "target_proportions.csv"
)

missing_summary.to_csv(
    OUTPUT_DIR / "missing_summary.csv"
)

source_summary.to_csv(
    OUTPUT_DIR / "source_summary.csv"
)

target_feature_summary.to_csv(
    OUTPUT_DIR / "target_feature_summary.csv"
)

print("\n--- FINAL VALIDATION ---")

print("Original observations:", sum(raw_counts.values()))
print("Integrated observations:", len(integrated))
print("Observations removed:",
      sum(raw_counts.values()) - len(integrated))

print("Number of predictors:", len(FEATURES))
print("Integrated dataset shape:", integrated.shape)
print("Modeling dataset shape:", model_data.shape)

print("\nIntegration completed successfully.")
print("Results saved to:", OUTPUT_DIR)```
````
