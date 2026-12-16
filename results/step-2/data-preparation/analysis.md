# Data Preparation - LLM Evaluation and Final Implementation

## Objective

The purpose of this stage is to prepare the integrated chronic kidney disease (CKD) datasets from the data integration step for machine learning. This involves identifying and addressing data quality issues such as missing values, inconsistent encodings, invalid records, and potential outliers, then converting attributes into consistent formats, and selecting features that may be useful for prediction.

Throughout this process, we are mindful of the differences between the three datasets and aim to preserve the meaning of the original data. We aim to avoid unsupported assumptions and any potential data leakage.

| **LLM** | **Model Identification** |
| --- | --- |
| DeepSeek | DeepSeek-V3 (deepseek-chat) |
| ChatGPT | OpenAI GPT-6.2 |

## LLM Recommendations

We provided both LLMs with three prompts that cover data cleaning, transformation, and feature selection. Please refer to the accompanying prompts and responses under prompts/step-2/data-preparation for more details. Here is a summary of the recommendations.

### 1. Data Cleaning

**ChatGPT:**
- Use median imputation for numerical values and mode imputation for categorical values.
- Check for duplicate records without removing valid repeated patient visits as those can count as 2 separate entities.
- Use functional dependencies to identify any potential inconsistencies.
- Use the z-score and IQR methods to detect the outliers.
- Calculate imputation values using only the training data to avoid data leakage.

**DeepSeek:**
- Analyze missing values separately for each dataset.
- Use median and mode imputation separately for each dataset.
- Check for exact duplicate records.
- Calculate z-scores separately for each dataset.
- Flag any unusual values instead of automatically removing them.
- Add a column to identify measurements estimated from numerical intervals.

**Comparison:**
Both models recommended very similar steps to handle missing values, duplicates, and outliers. The main difference was that DeepSeek suggested performing imputation and outlier detection separately for each dataset, while ChatGPT focused more on preventing data leakage by calculating imputation values from the training data.

### 2. Data Transformation

**ChatGPT:**
- Convert compatible attributes into consistent data types.
- Standardize binary values to 0 and 1.
- Preserve numerical intervals and their boundaries.
- Use midpoint estimates where appropriate.
- Keep the different target variables separate.
- Apply numerical scaling if required by the model.

**DeepSeek:**
- Check for remaining numerical values stored as strings.
- Verify that binary attributes contain only 0 and 1.
- Identify which measurements are midpoint estimates.
- Keep incompatible attributes and target variables separate.
- Leave numerical scaling for the modelling stage.
- Check for potential data leakage.

**Comparison:**
Both models recommended standardizing data types and binary values while keeping the target variables separate for the time being. ChatGPT was more focused on preserving the numerical intervals and their original meaning, whereas DeepSeek focused on validating the existing numerical values and identifying which measurements were estimates.

### 3. Feature Selection

**ChatGPT:**
- Select attributes that are available and compatible across the datasets.
- Analyze the percentage of missing values for each feature.
- Use Pearson correlation to identify redundant features.
- Use mutual information to measure the relevance of features to the target.
- Identify features with constant values.
- Exclude identifiers and attributes that could cause data leakage.

**DeepSeek:**
- Initially retain all five common clinical features.
- Use correlation and variance inflation factor (VIF) to identify redundant features.
- Evaluate feature relevance separately for each target variable.
- Test the effect of removing individual features on model performance.
- Use permutation importance to measure feature importance during modelling.
- Exclude identifiers, target-derived attributes, and source information from the predictors.

**Comparison:**
Both models recommended retaining the five common clinical features and using correlation analysis to identify redundant features. DeepSeek proposed additional methods, such as VIF and testing the effect of removing individual features, while ChatGPT suggested measuring how much information each feature provides about the target and identifying features whose values never change.

## Validation

### Data Cleaning

- Missing values: We counted the missing values before and after imputation to verify that all five clinical features had no remaining missing values in the imputed copy.
- Duplicates: We checked each original dataset for exact duplicate records and found none.
- Functional dependencies: We tested relationships between attributes and found that patient IDs could correspond to multiple observations with different clinical measurements.
- Outliers: Using the z-score method, we identified three sodium outliers and no outliers for age or hemoglobin.

### Data Transformation

- Numerical intervals: We compared the original interval values with their calculated midpoints to verify the conversion.
- Binary encoding: We checked the unique values of diabetes and hypertension to confirm that all non-missing values were represented as numerical 0 and 1.
- Data types: We verified that all five clinical features had numerical data types.
- Target variables: We examined the distribution of each target and confirmed that they represented different prediction tasks.

### Feature Selection

- Attribute compatibility: We compared the definitions and representations of attributes across the three datasets.
- Correlation analysis: We generated a Pearson correlation matrix to identify the redundant features.
- Redundancy: No feature pairs had an absolute correlation of 0.9 or greater, so we provisionally retained all five features.

## Our Judgment and Modifications

For data cleaning, we opted for median imputation for numerical attributes because the median is less affected by extreme values. We used mode imputation for binary attributes. Although DeepSeek suggested performing imputation separately for each dataset, our initial implementation used the entire integrated dataset for exploratory analysis. We exported the data before imputation so that the modelling stage could calculate imputation values from the training data and avoid data leakage.

We checked for duplicate records and looked for functional dependencies. Since some patients had multiple entries with different measurements, we decided not to remove records based on patient IDs as they are distinct. For outlier detection, we used the z-score method rather than implementing multiple detection methods. We kept the sodium outliers because unusual medical measurements are not necessarily incorrect.

For data transformation, we standardized binary attributes to numerical values and converted numerical intervals into midpoint estimates where possible. We excluded any attributes whose representations were not compatible across the datasets. We also kept the target variables separate because CKD risk, CKD diagnosis, and early CKD do not necessarily represent the same outcome.

For feature selection, we initially retained age, hemoglobin, sodium, diabetes, and hypertension based on their compatibility across the three datasets. We then used Pearson correlation to check whether any of these features contained highly redundant information. Since no feature pairs had an absolute correlation of 0.9 or greater, we provisionally retained all five.

Both LLMs suggested additional statistical methods; however, we kept correlation analysis as our initial approach because further feature relevance analysis and scaling decisions were left to the modelling stage, where we could evaluate their actual effects on predictive performance.

## Measured Effects
### Data Quality

| **Check** | **Before Preparation** | **After Preparation** | **Effect** |
| --- | ---: | ---: | --- |
| Total observations | 70,392 | 70,392 | No observations removed in the saved notebook |
| Duplicate records | 0 | 0 | No duplicate records required removal |
| Missing age values | 1,101 | 0 | Median imputation |
| Missing hemoglobin values | 1,801 | 0 | Median imputation |
| Missing sodium values | 7 | 0 | Median imputation |
| Missing diabetes values | 2 | 0 | Mode imputation |
| Missing hypertension values | 2 | 0 | Mode imputation |
| Invalid binary values | Not measured | 0 | All non-missing binary values standardized to 0 or 1 |
| Outliers removed | 0 | 0 | Three sodium outliers detected and retained |
| Number of columns | 96 | 11 | Retained five clinical features, two identifiers and four target columns |

A total of 2,913 missing feature values were addressed in the 
exploratory imputed dataset. The exported dataset retains its missing 
values so that imputation can be performed using the training data 
during modelling.

### LLM Comparison

| **Method** | **ChatGPT** | **DeepSeek** | **Final Implementation** |
| --- | --- | --- | --- |
| Missing-value treatment | Median and mode imputation using training data | Median and mode imputation separately for each source | Median and mode imputation for exploratory analysis |
| Duplicate detection | Exact duplicate detection | Exact duplicate and repeated patient analysis | Exact duplicate detection and functional dependency analysis |
| Outlier detection | Z-score and IQR | Z-score separately for each source | Z-score with an absolute threshold of 3 |
| Interval transformation | Preserve boundaries and calculate optional midpoints | Preserve information about estimated measurements | Convert numerical intervals into midpoint estimates |
| Binary encoding | Standardize to 0 and 1 | Validate numerical binary values | Standardize and verify numerical 0 and 1 |
| Numerical scaling | Apply depending on the model | Defer to modelling | Deferred to modelling |
| Feature selection | Correlation, mutual information and constant feature detection | Correlation, VIF and feature ablation | Attribute compatibility and Pearson correlation |
