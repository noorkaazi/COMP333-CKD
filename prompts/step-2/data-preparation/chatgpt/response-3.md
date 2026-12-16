# **Data Preparation – Feature Selection**

## **1. Objective**

The objective of feature selection is to identify attributes that provide useful information for the prediction task while reducing unnecessary, redundant, incompatible, or potentially misleading information.

For the integrated CKD datasets, I recommend evaluating features based on six criteria:

- Availability across datasets
- Compatibility of definitions and measurement units
- Missing values
- Redundancy between features
- Predictive relevance
- Potential for data leakage

An important distinction is that a feature can be compatible across all three datasets without necessarily being useful for predicting the target variable.

The following recommendations are based on the available Phase 1 documentation. The statistical results must be obtained by executing the code against the actual dataset.

## **2. Feature availability and compatibility**

### **Recommendation**

The first step is to identify attributes that can be represented consistently across the three datasets.

| Feature          | Availability           | Initial recommendation                                  |
| ---------------- | ---------------------- | ------------------------------------------------------- |
| Age              | All three datasets     | Retain                                                  |
| Hemoglobin       | All three datasets     | Retain, subject to unit and representation verification |
| Sodium           | All three datasets     | Retain, subject to unit and representation verification |
| Diabetes         | All three datasets     | Retain                                                  |
| Hypertension     | All three datasets     | Retain                                                  |
| Diastolic BP     | All three datasets     | Keep incompatible representations separate              |
| Serum creatinine | All three datasets     | Investigate compatibility                               |
| Potassium        | All three datasets     | Investigate compatibility                               |
| eGFR / grf       | All three datasets     | Investigate compatibility                               |
| Patient ID       | Not all three datasets | Exclude as a predictor                                  |
| Data source      | All three datasets     | Retain as metadata, exclude as a default predictor      |
| CKD risk score   | Dataset 1              | Exclude when predicting CKD risk category               |

Five attributes could form an initial common feature set:

```
candidate_features = [    "age",    "hemoglobin",    "sodium",    "diabetes",    "hypertension"]
```

These features are proposed based on their availability and potential compatibility, not on measured predictive performance.

Features with uncertain compatibility should remain available in the integrated dataset for further analysis rather than being permanently deleted.

## **3. Missing-value analysis**

### **Recommendation**

Features with large amounts of missing data may provide limited predictive information. However, a high percentage of missing values does not automatically justify removing a feature.

In this project, some missing values result from structural differences between the three datasets.

Therefore, missingness should be evaluated independently for each source.

### **Python implementation**

```
import pandas as pdimport numpy as npimport seaborn as snsimport matplotlib.pyplot as pltcandidate_features = [    "age",    "hemoglobin",    "sodium",    "diabetes",    "hypertension"]missing_summary = pd.DataFrame({    "Missing_Count":        transformed[candidate_features].isna().sum(),    "Missing_Percent":        transformed[candidate_features].isna().mean() * 100})display(    missing_summary.sort_values(        "Missing_Percent",        ascending=False    ))
```

### **Missing values by source**

```
missing_by_source = (    transformed    .groupby("data_source")[candidate_features]    .agg(lambda x: x.isna().mean() * 100))display(missing_by_source.round(2))plt.figure(figsize=(10, 4))sns.heatmap(    missing_by_source,    annot=True,    fmt=".2f",    cmap="Reds",    vmin=0,    vmax=100)plt.title("Missing Values by Dataset (%)")plt.xlabel("Features")plt.ylabel("Data Source")plt.show()
```

A feature that is unavailable in one dataset may still be useful when modeling another dataset independently.

The source schema must also be examined to distinguish actual missing values from measurements represented by numerical intervals.

## **4. Correlation analysis**

### **Recommendation**

Correlation analysis can identify features that contain similar information.

I recommend using the Pearson correlation coefficient as an initial method for detecting linear relationships between numerical features.

\\[ r\_{XY}= \frac{\operatorname{Cov}(X,Y)} {\sigma_X\sigma_Y} \\]

The coefficient ranges from \\(-1\\) to \\(1\\).

Negative

r ≈ −1

Weak

r ≈ 0

Positive

r ≈ +1

Illustrative examples of correlation, not results from the CKD datasets.

| Absolute correlation | Interpretation |
| -------------------- | -------------- |
| 0.00–0.29            | Weak           |
| 0.30–0.69            | Moderate       |
| 0.70–0.89            | Strong         |
| 0.90–1.00            | Very strong    |

These thresholds are general guidelines rather than strict feature removal rules.

### **Python implementation**

For exploratory analysis, the following code generates a correlation matrix.

For final feature selection, use the training dataset rather than the complete dataset.

```
correlation_matrix = (    transformed[candidate_features].corr(        method="pearson"    ))plt.figure(figsize=(8, 6))sns.heatmap(    correlation_matrix,    annot=True,    fmt=".2f",    cmap="coolwarm",    vmin=-1,    vmax=1,    square=True)plt.title("Feature Correlation Matrix")plt.show()
```

### **Identify highly correlated features**

```
threshold = 0.9high_correlations = []for i in range(len(candidate_features)):    for j in range(i + 1, len(candidate_features)):        correlation = correlation_matrix.iloc[i, j]        if abs(correlation) >= threshold:            high_correlations.append({                "Feature_1": candidate_features[i],                "Feature_2": candidate_features[j],                "Correlation": correlation            })if high_correlations:    display(pd.DataFrame(high_correlations))else:    print("No highly correlated feature pairs identified.")
```

If two features have a very high correlation, consider retaining the feature with:

- Fewer missing values.
- More reliable measurements.
- Greater predictive relevance.
- Better compatibility across datasets.

Correlation alone does not demonstrate that one feature can safely replace another.

### **Correlation by source**

Because the three datasets represent different populations and measurement formats, a global correlation matrix may conceal source-specific relationships.

```
for source, subset in transformed.groupby("data_source"):    plt.figure(figsize=(7, 5))    sns.heatmap(        subset[candidate_features].corr(),        annot=True,        fmt=".2f",        cmap="coolwarm",        vmin=-1,        vmax=1    )    plt.title(f"Correlation Matrix – {source}")    plt.show()
```

Numerical correlations should be interpreted cautiously for datasets containing estimated interval values.

## **5. Predictive relevance using mutual information**

### **Recommendation**

Correlation analysis examines relationships between features, but it does not necessarily determine whether a feature provides information about the prediction target.

I recommend using mutual information to evaluate predictive relevance.

Mutual information measures how much information one variable provides about another.

Unlike Pearson correlation, mutual information can identify both linear and nonlinear statistical relationships.

A higher mutual information score generally indicates a stronger relationship between a feature and the target. However, the score does not establish causation or guarantee improvement in model performance.

### **Target-specific analysis**

The three datasets contain different prediction targets.

| Dataset   | Prediction target |
| --------- | ----------------- |
| Dataset 1 | CKD risk category |
| Dataset 2 | CKD diagnosis     |
| Dataset 3 | Early CKD flag    |

Predictive relevance must therefore be evaluated separately for each target.

For example, hemoglobin may provide useful information for predicting CKD diagnosis but have less predictive value for another outcome.

### **Python implementation**

Visit-level records must be assigned to training and evaluation datasets appropriately before performing supervised feature selection.

The following function accepts a training DataFrame for one prediction task.

```
from sklearn.feature_selection import mutual_info_classifdef calculate_mutual_information(    train_df,    features,    target):    data = train_df[features + [target]].copy()    # Exclude observations without known target labels    data = data.dropna(subset=[target])    X = data[features].copy()    y = data[target]    # Exclude unavailable and constant features    usable_features = [        col for col in features        if X[col].nunique(dropna=True) > 1    ]    X = X[usable_features].copy()    if X.empty or y.nunique() < 2:        raise ValueError(            "Insufficient data for mutual information."        )    binary_features = [        "diabetes",        "hypertension"    ]    # Temporary training-only imputation for this analysis    for col in usable_features:
```

### **Example application**

Once the team prepares the training dataset for a particular prediction task:

```
mi_results = calculate_mutual_information(    train_df,    candidate_features,    "ckd_risk_category")display(mi_results)
```

### **Visualization**

```
plt.figure(figsize=(8, 5))sns.barplot(    data=mi_results,    x="Mutual_Information",    y="Feature")plt.title("Feature Relevance – Mutual Information")plt.xlabel("Mutual Information Score")plt.ylabel("Feature")plt.show()
```

The same procedure can be repeated independently for CKD diagnosis and the early CKD flag.

Mutual information scores should not be compared directly across different prediction tasks as if they shared the same target distribution and sample size. In particular, estimates from the smaller Dataset 2 may be less stable.

## **6. Constant and low-variance features**

### **Recommendation**

Features that contain the same value for every observation cannot distinguish between target classes within that dataset.

I recommend checking for constant features before modeling.

### **Python implementation**

```
variance_summary = pd.DataFrame({    "Feature": candidate_features,    "Unique_Values": [        transformed[col].nunique()        for col in candidate_features    ],    "Variance": [        transformed[col].var()        for col in candidate_features    ]})display(variance_summary)
```

```
constant_features = [    col for col in candidate_features    if transformed[col].nunique(dropna=True) <= 1]print("Constant features:", constant_features)
```

This analysis should also be repeated on the task-specific training data.

I do not recommend removing a feature solely because its variance is small. For example, a binary medical condition may be uncommon but still provide predictive information.

## **7. Feature exclusion based on data leakage**

### **Recommendation**

Some attributes should be excluded from the model because they may provide information that would not be available or appropriate at prediction time.

| Attribute         | Reason for exclusion                                            |
| ----------------- | --------------------------------------------------------------- |
| Patient ID        | May allow the model to memorize individual patients             |
| Observation ID    | Administrative identifier                                       |
| Data source       | May introduce dataset-specific shortcuts                        |
| CKD risk score    | May directly determine the CKD risk category                    |
| CKD diagnosis     | Exclude when it is the target or unavailable at prediction time |
| Early CKD flag    | Exclude when it is the target or an inappropriate outcome proxy |
| CKD risk category | Exclude when it is the target or an inappropriate outcome proxy |

These fields should be preserved in the dataset for traceability, splitting, and evaluation, but excluded from the default predictor set.

```
excluded_features = [    "Patient_ID",    "observation_id",    "data_source",    "ckd_risk_score",    "ckd_risk_category",    "ckd_diagnosis",    "ckd_early_flag",    "ckd_risk_encoded",    "ckd_diagnosis_encoded"]selected_features = [    col for col in candidate_features    if col in transformed.columns    and col not in excluded_features]print("Initial selected features:")print(selected_features)
```

## **8. Initial feature selection recommendation**

Based on compatibility, I recommend beginning with the following candidate feature set:

| Feature      | Reason for provisional retention |
| ------------ | -------------------------------- |
| Age          | Common demographic attribute     |
| Hemoglobin   | Candidate clinical measurement   |
| Sodium       | Candidate clinical measurement   |
| Diabetes     | Common medical history attribute |
| Hypertension | Common medical history attribute |

The final decision to retain all five features depends on the statistical results and their measured effect on model performance.

Other potentially informative clinical attributes, such as serum creatinine and kidney filtration rate, should not be permanently excluded solely because their representations differ. Their usefulness should be reconsidered if reliable compatibility can be established or if separate source-specific models are developed.

## **9. Before-and-after summary**

```
X_selected = transformed[selected_features].copy()summary = pd.DataFrame({    "Measurement": [        "Total integrated columns",        "Candidate common features",        "Provisionally selected features",        "Number of observations"    ],    "Value": [        transformed.shape[1],        len(candidate_features),        len(selected_features),        X_selected.shape[0]    ]})display(summary)print("\nSelected features:")print(X_selected.columns.tolist())
```

This summary documents the reduction in candidate attributes without removing patient observations from the integrated dataset.

## **10. Evaluation during modeling**

The effectiveness of feature selection should ultimately be evaluated through an experiment.

Train the same classification model using:

1. The eligible feature set before feature selection.
2. The reduced feature set after feature selection.

Both experiments must use the same data split, target variable, model configuration, preprocessing procedure, and evaluation metric.

For multiclass classification, macro F1 is a reasonable choice because it assigns equal importance to each class, regardless of its frequency. However, the team must use its agreed metric consistently throughout the project.

The improvement relative to the original baseline is calculated as:

\\[ \Delta F_1=F\_{1,\text{selected}}-F\_{1,\text{baseline}} \\]

An additional comparison against the transformed dataset can isolate the effect of feature selection:

\\[ \Delta F\_{1,\text{selection}}=F\_{1,\text{selected}}-F\_{1,\text{transformed}} \\]

| Experiment              | F1 score       | Difference from baseline |
| ----------------------- | -------------- | ------------------------ |
| Original baseline       | To be measured | 0                        |
| After cleaning          | To be measured | To be calculated         |
| After transformation    | To be measured | To be calculated         |
| After feature selection | To be measured | To be calculated         |

Feature selection should not be assumed to improve F1. It may reduce model complexity without improving predictive performance, or it may remove useful information and reduce performance.

## **11. Summary of recommendations**

| Method                           | Purpose                                        |
| -------------------------------- | ---------------------------------------------- |
| Attribute compatibility analysis | Identify comparable features across datasets   |
| Missing-value analysis           | Evaluate feature availability                  |
| Pearson correlation              | Identify potential linear redundancy           |
| Mutual information               | Evaluate target-specific predictive relevance  |
| Variance analysis                | Identify constant features                     |
| Leakage analysis                 | Exclude inappropriate predictors               |
| F1 comparison                    | Measure the actual effect of feature selection |

## **Conclusion**

I recommend combining domain-based feature selection with statistical validation rather than relying exclusively on either approach.

Age, hemoglobin, sodium, diabetes, and hypertension form a reasonable initial common feature set. However, their compatibility and predictive usefulness are separate questions.

The final feature selection decision should be supported by correlation analysis, target-specific relevance analysis, and measured performance during modeling.

No statistical results or improvements are claimed here because the proposed implementation has not been executed against the final dataset.
