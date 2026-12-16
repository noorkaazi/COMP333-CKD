# Data Preparation - LLM Evaluation and Final Implementation

## Objective

The purpose of this stage is to prepare the integrated chronic kidney disease (CKD) datasets from the data integration step for machine learning. This involves identifying and addressing data quality issues such as missing values, inconsistent encodings, invalid records, and potential outliers, then converting attributes into consistent formats, and selecting features that may be useful for prediction.

Throughout this process, we are mindful of the differences between the three datasets and aim to preserve the meaning of the original data. We aim to avoid unsupported assumptions and any potential data leakage.

| **LLM** | **Model Identification** |
| --- | --- |
| DeepSeek | DeepSeek-V3 (deepseek-chat) |
| ChatGPT | OpenAI GPT-6.2 |

## LLM Recommendations

We provided both LLMs with three prompts covering data cleaning,
transformation, and feature selection.

Please refer to the accompanying prompts and responses available
in the repository.

### 1. Data Cleaning

**ChatGPT:**



**DeepSeek:**



**Comparison:**



### 2. Data Transformation

**ChatGPT:**



**DeepSeek:**



**Comparison:**



### 3. Feature Selection

**ChatGPT:**



**DeepSeek:**



**Comparison:**



## Validation

### Data Cleaning

- Missing values:
- Duplicate records:
- Functional dependencies:
- Inconsistent values:
- Outliers:

### Data Transformation

- Numerical intervals:
- Binary encoding:
- Attribute compatibility:
- Measurement units:
- Data types:

### Feature Selection

- Feature availability:
- Correlation analysis:
- Predictive relevance:
- Data leakage:

## Our Judgment and Modifications

After reviewing the recommendations of both LLMs and inspecting
the dataset, we made the following decisions.

1. **Missing-value treatment**



2. **Duplicate records and functional dependencies**



3. **Outlier treatment**



4. **Numerical interval transformation**



5. **Binary encoding**



6. **Attribute compatibility**



7. **Numerical scaling**



8. **Feature selection**



9. **Target variables and data leakage**



## Measured Effects

### Data Quality

| **Check** | **Before Preparation** | **After Preparation** | **Effect** |
| --- | ---: | ---: | --- |
| Total observations | | | |
| Duplicate records | | | |
| Missing age values | | | |
| Missing hemoglobin values | | | |
| Missing sodium values | | | |
| Missing diabetes values | | | |
| Missing hypertension values | | | |
| Invalid binary values | | | |
| Outliers removed | | | |
| Number of features | | | |

### LLM Comparison

| **Method** | **ChatGPT** | **DeepSeek** | **Final Implementation** |
| --- | --- | --- | --- |
| Missing-value treatment | | | |
| Duplicate detection | | | |
| Outlier detection | | | |
| Interval transformation | | | |
| Binary encoding | | | |
| Numerical scaling | | | |
| Feature selection | | | |

### Model Performance

**Evaluation metric:**

**Prediction target:**

| **Data Preparation Step** | **Baseline Score** | **New Score** | **Delta (New - Baseline)** |
| --- | ---: | ---: | ---: |
| Cleaning | | | |
| Transformation | | | |
| Feature selection | | | |

## Limitations



## Conclusion

### Did working with both LLMs improve our approach?



### Lessons learned# Data Preparation - LLM Evaluation and Final Implementation

## Objective



| **LLM** | **Model Identification** |
| --- | --- |
| DeepSeek | DeepSeek-V3 (deepseek-chat) |
| ChatGPT | OpenAI GPT-6.2 |

## LLM Recommendations

We provided both LLMs with three prompts covering data cleaning,
transformation, and feature selection.

Please refer to the accompanying prompts and responses available
in the repository.

### 1. Data Cleaning

**ChatGPT:**



**DeepSeek:**



**Comparison:**



### 2. Data Transformation

**ChatGPT:**



**DeepSeek:**



**Comparison:**



### 3. Feature Selection

**ChatGPT:**



**DeepSeek:**



**Comparison:**



## Validation

### Data Cleaning

- Missing values:
- Duplicate records:
- Functional dependencies:
- Inconsistent values:
- Outliers:

### Data Transformation

- Numerical intervals:
- Binary encoding:
- Attribute compatibility:
- Measurement units:
- Data types:

### Feature Selection

- Feature availability:
- Correlation analysis:
- Predictive relevance:
- Data leakage:

## Our Judgment and Modifications

After reviewing the recommendations of both LLMs and inspecting
the dataset, we made the following decisions.

1. **Missing-value treatment**



2. **Duplicate records and functional dependencies**



3. **Outlier treatment**



4. **Numerical interval transformation**



5. **Binary encoding**



6. **Attribute compatibility**



7. **Numerical scaling**



8. **Feature selection**



9. **Target variables and data leakage**



## Measured Effects

### Data Quality

| **Check** | **Before Preparation** | **After Preparation** | **Effect** |
| --- | ---: | ---: | --- |
| Total observations | | | |
| Duplicate records | | | |
| Missing age values | | | |
| Missing hemoglobin values | | | |
| Missing sodium values | | | |
| Missing diabetes values | | | |
| Missing hypertension values | | | |
| Invalid binary values | | | |
| Outliers removed | | | |
| Number of features | | | |

### LLM Comparison

| **Method** | **ChatGPT** | **DeepSeek** | **Final Implementation** |
| --- | --- | --- | --- |
| Missing-value treatment | | | |
| Duplicate detection | | | |
| Outlier detection | | | |
| Interval transformation | | | |
| Binary encoding | | | |
| Numerical scaling | | | |
| Feature selection | | | |

### Model Performance

**Evaluation metric:**

**Prediction target:**

| **Data Preparation Step** | **Baseline Score** | **New Score** | **Delta (New - Baseline)** |
| --- | ---: | ---: | ---: |
| Cleaning | | | |
| Transformation | | | |
| Feature selection | | | |

## Limitations



## Conclusion

### Did working with both LLMs improve our approach?



### Lessons learned
