# COMP 333 – CKD Data Discovery Review
I will limit this review to Section 0: Setup & Data Loading & Discovery, including only code cells that have recorded outputs. I will not evaluate the integration, cleaning, feature selection, modelling, or testing sections.

The review will focus on whether your existing discovery process provides enough information to understand the three datasets before combining them, and what additions would make the discovery stage more complete.

One important distinction: data discovery is not the same as data preparation. At this stage, the objective is to understand the datasets, their structure, quality, distributions, inconsistencies, and suitability for the classification task—not to modify them to make them compatible.

## What your existing discovery section accomplishes
Your current work already covers several important aspects of data discovery.
| Discovery activity | Existing implementation | Assessment |
|---|---|---|
| Environment setup | Google Drive mounting and imports | Covered |
| File identification | `os.listdir()` and CSV filtering | Covered |
| Dataset loading | Explicitly loads all three CSV files | Covered |
| Dataset dimensions | `df.shape` | Covered |
| Column identification | `df.columns.tolist()` | Covered |
| Initial inspection | `df.head()` | Covered |
| Dataset-specific target checks | Assertions for three target columns | Partial |
| Duplicate inspection | `df.duplicated().sum()` | Partial |
| Attribute similarities | Column mapping across datasets | Covered |
| Data type inspection | `df.dtypes` / `df.info()` | Missing |
| Missing-value inspection | `df.isnull().sum()` | Missing |
| Target distribution | Positive and negative class counts | Missing |
| Individual feature distributions | Descriptive statistics and categorical frequencies | Missing |
| Unique patient identification | Patient ID and repeated-record inspection | Missing |

The distinction between partial and missing is important: some existing cells provide preliminary information, but they do not fully establish the quality or suitability of the data.

## 2. Important observations about your existing code
### A. Dataset identification and loading
Your code loads the datasets explicitly:
```
df1 = pd.read_csv("/content/chronic_kidney_disease_risk_prediction_dataset.csv")
df2 = pd.read_csv("/content/ckd-dataset-v2.csv")
df3 = pd.read_csv("/content/Bangladesh_CKD_Dataset.csv")
```
This is good because you are not actually relying on the order returned by os.listdir() to assign the datasets.
However, I recommend printing the filename associated with each DataFrame.
For example:
```
dataset_info = {
    "Dataset 1 - Synthetic CKD Risk": df1,
    "Dataset 2 - CKD Dataset": df2,
    "Dataset 3 - Bangladesh CKD": df3
}
```
This makes subsequent discovery results easier to interpret.
Important: Your actual notebook assignment is:
| DataFrame | Actual dataset | Records after row removal |
|---|---|---:|
| df1 | Synthetic CKD Risk Prediction | 50,000 |
| df2 | CKD Dataset v2 | 200 |
| df3 | Bangladesh CKD Dataset | 20,192 |

This is worth explicitly documenting because the DataFrame numbering is not the same as the order in which the files appear in os.listdir().

### B. Dataset 2: Removing the first two rows
Your current code:
```
df2 = df2.iloc[2:].reset_index(drop=True)
```
The output confirms that:
- Original shape: 202 rows × 29 columns.
- New shape: 200 rows × 29 columns.
- The first row contained the word discrete across the columns.
- The second row contained metadata, including meta and class.
Removing these two rows is reasonable because they are not ordinary patient records.

However, I recommend documenting this more explicitly.

For example:
```
print("Dataset 2 before removal:", df2.shape)

print("\nFirst two rows:")
display(df2.head(2))

df2 = df2.iloc[2:].reset_index(drop=True)

print("\nDataset 2 after removal:", df2.shape)
```
This is useful because it demonstrates why those rows were excluded rather than silently removing them.
I would also avoid calling this general data cleaning in your report. At this point, you are identifying and handling a non-patient header/metadata structure so that the dataset can be inspected correctly.

### C. Duplicate record inspection
Your current code:
```
for i, df in enumerate([df1, df2, df3], 1):
    print(f"Dataset {i}")
    print("Duplicate records:", df.duplicated().sum())
```

Your output shows zero exact duplicate rows in all three datasets.

This is useful, but there is an important limitation.

`df.duplicated()` only detects rows where all column values match. It does not establish that there are no repeated patients.

This is particularly important for Dataset 3.

Your Dataset 3 contains:
- Patient_ID
- Visit_Month
- Visit_Date
- Data_Type
The preview already shows P00002 appearing twice, with different visit information.

This suggests that the dataset contains longitudinal patient records rather than necessarily one record per patient.

I recommend adding:
```
for name, df in dataset_info.items():
    print(f"\n{name}")

    if "Patient_ID" in df.columns:
        print("Unique patients:", df["Patient_ID"].nunique())
        print("Repeated patient records:",
              df["Patient_ID"].duplicated().sum())
```
This would help distinguish:
- Exact duplicate records.
- Multiple visits belonging to the same patient.
- The number of unique patients.
Why this matters: 20,192 records do not necessarily represent 20,192 different patients.

This is a particularly important discovery for a CKD prediction project because repeated patient visits can affect how observations should be interpreted later.

### D. Similarity mapping
Your mapping in Cell 13 is a good starting point.
You have identified nine shared attributes:

| Standard attribute | Dataset 1 | Dataset 2 | Dataset 3 |
|---|---|---|---|
| Age | Age | age | Age |
| Diastolic BP | Blood_Pressure_Diastolic | bp (Diastolic) | Diastolic_BP |
| Serum creatinine | Serum_Creatinine | sc | Serum_Creatinine |
| Hemoglobin | Hemoglobin | hemo | Hemoglobin |
| Sodium | Sodium | sod | Sodium |
| Potassium | Potassium | pot | Potassium |
| eGFR | eGFR | grf | eGFR |
| Diabetes | Diabetes | dm | Diabetes |
| Hypertension | Hypertension | htn | Hypertension |

This is a valuable discovery step because it establishes potential common attributes.

However, there is an important distinction:

Identical or similar column meanings do not guarantee compatible data.

For example:
- Age might be stored as a numerical value in one dataset and an interval in another.
- Blood pressure might be represented differently.
- Diabetes might be represented using different categorical encodings.
- eGFR might be a continuous measurement in one dataset and an interval in another.
Your mapping identifies potential similarities, but it does not yet establish whether the underlying values are comparable.

I recommend retaining this mapping and adding a systematic inspection of the actual values.

## 3. Most important missing discovery: target variable inspection
High priority
This is the biggest issue I noticed in relation to your stated classification objective.

You mentioned that your intended target is:
- Target column: ckd_diagnosis
- Positive class: ckd
However, the notebook's actual columns are:
| Dataset | Target column currently present |
|---|---|
| Dataset 1 | `CKD_Risk` |
| Dataset 2 | `class` |
| Dataset 3 | `CKD_Flag_Early` |

There is no ckd_diagnosis column in the three displayed column lists.
There is also no confirmation in the discovery outputs that all three datasets use ckd as their positive class.
This needs to be investigated before proceeding.

For example, your first dataset has values such as:
- High
- Moderate
in CKD_Risk, according to its preview.

These are risk categories, not necessarily confirmed CKD diagnoses.
Dataset 2 has a class column, with ckd visible in the preview.
Dataset 3 has CKD_Flag_Early, with 1 visible in the preview.
These labels should not automatically be treated as equivalent.
I recommend adding the following discovery cell:
```
target_columns = {
    "Dataset 1": (df1, "CKD_Risk"),
    "Dataset 2": (df2, "class"),
    "Dataset 3": (df3, "CKD_Flag_Early")
}

for name, (df, target) in target_columns.items():

    print(f"\n========== {name} ==========")

    print("Target column:", target)

    print("\nClass distribution:")
    print(df[target].value_counts(dropna=False))

    print("\nClass proportions:")
    print(df[target].value_counts(
        normalize=True,
        dropna=False
    ) * 100)

    print("\nMissing target values:",
          df[target].isnull().sum())
```
This will establish:
1. What labels actually exist.
2. How many observations belong to each class.
3. Whether the datasets have class imbalance.
4. Whether any records have missing target values.
It will also provide evidence for determining whether the three targets can legitimately represent the same classification outcome.

My recommendation: Do not assume that CKD_Risk, class, and CKD_Flag_Early are interchangeable with ckd_diagnosis. Their meanings and label definitions need to be established first.

## 4. Recommended additions to Section 0
These are the additions I would prioritize. They are all discovery activities and do not require you to integrate or modify the datasets.
### Addition 1: Inspect data types
Missing
You currently inspect column names, but not their underlying data types.

Add:
```
for name, df in dataset_info.items():

    print(f"\n========== {name} ==========")

    print("Data types:")
    print(df.dtypes)

    print("\nDataset information:")
    df.info()
```
Why this matters:

You need to know whether attributes are:
- int64: integer values.
- float64: decimal values.
- object: often strings or mixed values.
- bool: Boolean values.
For example, Dataset 2 contains intervals such as 1.019 - 1.021 and categorical values such as ckd.

These may be stored as strings rather than numerical values.

This inspection helps identify potential compatibility issues before integration.

### Addition 2: Inspect missing values
Missing
Your current discovery section does not report missing values.

Add:
```
for name, df in dataset_info.items():

    print(f"\n========== {name} ==========")

    missing = df.isnull().sum()

    missing_summary = pd.DataFrame({
        "Missing_Count": missing,
        "Missing_Percentage": (
            missing / len(df) * 100
        )
    })

    missing_summary = missing_summary[
        missing_summary["Missing_Count"] > 0
    ].sort_values(
        by="Missing_Percentage",
        ascending=False
    )

    display(missing_summary)
```
Why this matters:

Missing values can affect:
- The reliability of individual features.
- The number of usable observations.
- The comparability of datasets.
- The completeness of the target variable.
It is particularly useful to know whether missingness is concentrated in specific medical measurements.

For example, missing serum creatinine or eGFR values could be more consequential than missing optional demographic information.

At this stage, simply identify and quantify missingness. Do not impute anything.

## Final recommendation
Your existing Section 0 is a reasonable foundation, but it currently emphasizes dataset structure and column similarities more than dataset quality and statistical characteristics.

I would preserve your existing work and add the following five discovery activities before integration:
1. Data type inspection.
2. Missing-value analysis.
3. Numerical descriptive statistics.
4. Categorical frequency analysis.
5. Target distribution and patient-record analysis.
Most importantly, investigate the target definitions before treating the three datasets as equivalent CKD classification sources.

I would not add outlier removal, imputation, encoding, normalization, or feature selection to Section 0. Those belong to subsequent preparation stages.

My overall assessment: Your discovery process is partially complete. The additions above would make it substantially more informative and provide a stronger justification for the decisions made in the subsequent pipeline.
