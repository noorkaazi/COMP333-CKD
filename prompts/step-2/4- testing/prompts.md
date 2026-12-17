## Prompt 1: Dataset choice and target labels
 
We are building a binary classifier for chronic kidney disease (CKD) for a data science course. We integrated three public datasets:
 
1. A 50,000-row Kaggle "CKD risk prediction" dataset. Its target is `CKD_Risk` (High / Moderate / Low), plus a numeric `CKD_Risk_Score`.
2. `ckd-dataset-v2`, 200 rows. Its target is `class` (ckd / notckd).
3. A 20,192-row Bangladesh 2025 dataset. Its target is `CKD_Flag_Early` (0/1), and some patients appear on several visits.
 
We renamed shared columns, concatenated everything into 70,392 rows, and kept each target in its own column (`ckd_risk_category`, `ckd_diagnosis`, `ckd_early_flag`). When we split for modelling on `ckd_diagnosis`, only 160 training rows and 40 test rows were left.
 
Please review this approach. What is wrong with it, and what should we change?
 
---
 
## Prompt 2: Binned values and midpoint conversion
 
One of our datasets (`ckd-dataset-v2`) stores most numeric fields as ranges, such as `"< 3.65"`, `"3.65 - 6.8"` or `"≥ 28.85"`. To combine it with the other two datasets, which have exact numbers, we replaced each range with its midpoint:
 
```python
def range_to_midpoint(value, minimum=None, maximum=None):
    match = re.fullmatch(r"(-?\d+(?:\.\d+)?)\s*-\s*(-?\d+(?:\.\d+)?)", str(value).strip())
    if match:
        lower, upper = map(float, match.groups())
        return (lower + upper) / 2
    if value.startswith("<") and minimum is not None:
        return (minimum + float(value[1:])) / 2
    ...
 
d2["age"] = d2["age"].apply(lambda x: range_to_midpoint(x, minimum=0, maximum=100))
```
 
After conversion, 159 of 200 creatinine values became 1.825 (from `"< 3.65"`) and 197 of 200 potassium values became 3.655 (from `"< 7.31"`). eGFR had 71 missing values afterwards.
 
Is this a reasonable way to integrate the data?
 
---
 
## Prompt 3: Choosing common features and units
 
Across our three datasets we found nine attributes that seem shared: age, diastolic blood pressure, serum creatinine, hemoglobin, sodium, potassium, eGFR, diabetes and hypertension.
 
We dropped blood pressure because one dataset stores it as 0/1. Creatinine, potassium and eGFR were renamed `_estimated` in the binned dataset and later dropped. Our final features were age, hemoglobin, sodium, diabetes and hypertension.
 
For units, we wrote down the "likely" units (mg/dL, g/dL, mmol/L) without checking each source.
 
How should we decide which features to keep, and is there anything we should check?
 
---
 
## Prompt 4: Imputation, outliers and data leakage
 
After integrating our datasets, we filled missing values and checked for outliers on the full combined table, before splitting into training and test sets:
 
```python
for col in ["age", "hemoglobin", "sodium"]:
    median_val = clean_imputed[col].median()
    clean_imputed[col] = clean_imputed[col].fillna(median_val)
 
for col in ["diabetes", "hypertension"]:
    clean_imputed[col] = clean_imputed[col].fillna(clean_imputed[col].mode()[0])
```
 
Outliers were flagged with z-scores (|z| > 3) on the same combined table. The medians were age 54.0, hemoglobin 13.3 and sodium 139.5.
 
Is there a problem with doing it this way?
 
---
 
## Prompt 5: Repeated patients and duplicate records
 
We ran a functional-dependency check on our integrated data. `Patient_ID → data_source` holds, but `Patient_ID → age`, `hemoglobin` and `sodium` does not. For example, patient P00001 in the Bangladesh dataset appears three times, at ages 79, 80 and 81, with different lab values.
 
Our duplicate check (`df.duplicated().sum()`) found 0 exact duplicates in each dataset. The datasets share no common patient ID.
 
What does this mean for our train/test split, and what else should we check?
 
---
 
## Prompt 6: Modelling and evaluation protocol
 
For modelling we split our 200 labelled rows 80/20 (160 development, 40 test), stratified by label, and saved five cross-validation fold assignments. Then two team members each generated modelling code with a different chatbot:
 
- **Logistic Regression (from ChatGPT):** median imputation and scaling in a pipeline, evaluated with 5-fold CV. Results: accuracy 0.900, balanced accuracy 0.892, recall 0.92, ROC-AUC 0.97. A majority-class baseline scored accuracy 0.638.
- **Random Forest (from DeepSeek):** a scaler plus a random forest with balanced class weights, trained on the development set and scored once on the 40 test rows. Result: 97.5% accuracy, with one misclassified patient.
 
Can we conclude that Random Forest is the better model? How should we structure modelling and evaluation for the final submission?
 
---
 
## Prompt 7: Class imbalance and choice of metric
 
In Phase 1 we reported accuracy as our main result. Our labelled data is 64% CKD. For the final project we plan to pool datasets with different CKD rates: one is about 50% CKD and another may be over 90% CKD.
 
Which metric should we use as our main metric, and how should we handle the imbalance?
 
