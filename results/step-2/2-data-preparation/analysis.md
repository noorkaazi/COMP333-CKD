# Data Preparation - LLM Evaluation and Final Implementation

## Objective

The purpose of the data preparation stage in the context of this classification task is to prepare the integrated chronic kidney disease (CKD) datasets from the data integration step for machine learning. This involves identifying and addressing data quality issues such as missing values, inconsistent encodings, invalid records, and potential outliers; converting attributes into consistent formats; and lastly selecting features that may be useful for prediction.

Throughout this process, we are mindful of the differences between the three datasets and aim to preserve the original data's meaning as well as avoid unsupported assumptions and potential data leakage. The recommendations from both LLMs were fairly evaluated, adopted or modified where appropriate, and we applied our own judgment when additional methods or implementation decisions were necessary.

| **LLM** | **Model Identification** |
| --- | --- |
| DeepSeek | DeepSeek-V3 (deepseek-chat) |
| ChatGPT | OpenAI GPT-6.2 |

## LLM Recommendations

We provided both LLMs with three prompts that cover data cleaning, transformation, and feature selection. Please refer to the accompanying prompts and responses under prompts/step-2/2-data-preparation for more details. Here is a summary of the recommendations.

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
Both models have recommended very similar steps to handle missing values, duplicates, and outliers.  However, DeepSeek suggested performing imputation and outlier detection separately for each dataset to account for different groups of patients, and their measurements may have different distributions or may have been collected differently, whereas ChatGPT was more focused on preventing data leakage by calculating imputation values only from the training data.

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
Both models recommended standardizing data types and binary values while keeping the target variables separate because they represent different outcomes. ChatGPT focused on preserving numerical intervals because converting a range into a single value can lead to a loss of information. DeepSeek focused on validating the numerical values and identifying estimates as they may not be as accurate as actual measurements.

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
Both LLMs recommended retaining the five common clinical features and using correlation analysis to check whether any features provide similar information. DeepSeek suggested using additional methods, such as VIF, and testing whether removing individual features affects model performance. ChatGPT suggested measuring how useful each feature is for predicting the target and identifying features whose values never change, since these features provide no useful information for distinguishing between patients.

## Validation

### Data Cleaning

- Missing values: We counted how many missing values each of the six features had (in the training set) and replaced them with the median of that corresponding feature, using only the training data in each fold to avoid data leakage.
- Duplicates: We checked for potential duplicate observations during the data integration stage before splitting the data.
- Outliers: Using the Z-score method with an absolute threshold of 3 to identify a total of 29 values that were more than three standard deviations away from the mean. We kept these values because unusual medical measurements are not necessarily wrong.

### Data Transformation

- Data types: We verified that all six clinical features had numerical data types.
- Numerical scaling: We used StandardScaler to ensure that the numerical features were standardized (since their values have different ranges). We only used the training data in each fold to calculate the mean and standard deviation.
- Model performance: We evaluated both classifiers using five-fold cross-validation to check whether scaling the features improved the F1-scores across classifiers.

### Feature Selection

- Attribute compatibility: We retained six clinical features that were available and compatible across the three datasets.
- Correlation analysis: We used Pearson correlation to check whether any features provided similar information.
- Feature relevance: We used SelectKBest with ANOVA F-scores to rank the six features based on how well they could distinguish between patients with and without CKD.
- Selected features: Both fitted pipelines selected age, serum creatinine, blood urea, and sodium. Potassium and hemoglobin were excluded.
- Model performance: We compared the F1-scores before and after feature selection to see if using fewer features improved the performance of either classifier.

## Our Judgment and Modifications

- For data cleaning, we followed ChatGPT's recommendation to use median imputation within each training fold to avoid data leakage.
- We used pooled statistics instead of DeepSeek's source-specific approach for consistency across the datasets.
- We also used Z-scores and followed DeepSeek's recommendation to retain unusual values.
- For data transformation, we used ChatGPT's scaling recommendation and used StandardScaler because the numerical features have different ranges.
- Binary encoding and midpoint estimation is no longer necessary.

- For feature selection, we retained six clinical attributes based on their availability and compatibility across the three datasets
- We followed both LLMs' recommendation to use Pearson correlation to identify potentially redundant features.
- We used our own judgment to apply SelectKBest with ANOVA F-scores and reduced it to the four highest-ranked features.

The LLM recommendations helped us improve our preprocessing approach and prevent data leakage. Cleaning improved the cross-validation F1-scores of both classifiers, while scaling further improved Logistic Regression. However, feature selection reduced both scores, showing that additional preparation does not always improve model performance.

## Measured Effects

### Data Quality

| **Check** | **Before Preparation** | **After Preparation** | **Effect** |
| --- | ---: | ---: | --- |
| Total observations | 3,047 | 3,047 | No observations removed |
| Training observations | 2,437 | 2,437 | Training partition retained |
| Testing observations | 610 | 610 | Testing partition retained |
| Cross-source duplicate matches | 0 | 0 | No matching complete records identified |
| Missing age values | 5 | Imputed | Median imputation |
| Missing serum creatinine values | 14 | Imputed | Median imputation |
| Missing blood urea values | 16 | Imputed | Median imputation |
| Missing sodium values | 71 | Imputed | Median imputation |
| Missing potassium values | 72 | Imputed | Median imputation |
| Missing hemoglobin values | 41 | Imputed | Median imputation |
| Potential outliers | 29 | 29 retained | No outliers removed |
| Number of predictors | 6 | 4 | Potassium and hemoglobin excluded (only during the feature selection stage)|

A total of 219 missing feature values were identified in the training data. These values were addressed through median imputation within the preprocessing pipeline. The median was calculated separately within each training fold in order to prevent data leakage.

The z-score analysis identified 29 potentially unusual feature values. We retained these values because unusual clinical measurements are not necessarily incorrect.

### Outlier Detection

| **Feature** | **Number of Potential Outliers** |
| --- | ---: |
| Age | 0 |
| Serum creatinine | 7 |
| Blood urea | 7 |
| Sodium | 13 |
| Potassium | 2 |
| Hemoglobin | 0 |
| **Total** | **29** |

### Model Performance

We evaluated the effect of each data preparation step using the mean F1-score from the five-fold cross-validation.

| **Preparation Stage** | **Logistic Regression F1** | **Random Forest F1** |
| --- | ---: | ---: |
| Baseline | 0.6642 | 0.8670 |
| Cleaning | 0.6818 | 0.8700 |
| Transformation | 0.6943 | 0.8683 |
| Feature selection | 0.6826 | 0.8543 |

Data cleaning improved the cross-validation F1-score of both classifiers. Numerical standardization further improved Logistic Regression, but had little effect on Random Forest. This is the expected result since logistic regression is very sensitive to differences in feature scales, whereas Random Forest makes predictions using decision trees.

Feature selection reduced the cross-validation F1-score of both classifiers compared with the transformation stage, suggesting that the excluded features may still contain useful information for prediction.

### LLM Comparison

| **Method** | **ChatGPT** | **DeepSeek** | **Final Implementation** |
| --- | --- | --- | --- |
| Missing-value treatment | Median and mode imputation using training data | Median and mode imputation separately for each source | Pooled median imputation within each training fold |
| Duplicate detection | Exact duplicate detection | Exact duplicate detection | Cross-source duplicate screening during integration |
| Functional dependencies | Check relationships between attributes | — | Not implemented in the revised preparation stage |
| Outlier detection | Z-score and IQR | Z-score separately for each source | Pooled training-data Z-scores with an absolute threshold of 3 |
| Outlier treatment | Investigate unusual observations | Flag unusual values rather than automatically removing them | All flagged observations retained |
| Interval transformation | Preserve boundaries and calculate optional midpoints | Identify estimated measurements | Not required in the revised dataset |
| Binary encoding | Standardize to 0 and 1 | Validate numerical binary values | Not required for the six numerical predictors |
| Numerical scaling | Apply depending on the model | Defer to modelling | StandardScaler fitted within each training fold |
| Feature selection | Correlation, mutual information, and constant feature detection | Correlation, VIF, and feature ablation | Pearson correlation and ANOVA F-scores using SelectKBest |
| Number of selected features | Based on feature compatibility and relevance | Initially retain common features | Four highest-ranked features selected based on team judgment |
