## Prompt 1: Size and reliability of the test set
 
Our labelled data had 200 rows (128 CKD, 72 not CKD). We split it 80/20, stratified by the label:
 
```python
development, test = train_test_split(
    labeled[features + [target]],
    test_size=0.20,
    random_state=42,
    stratify=labeled[target],
)
```
 
That left 40 test rows (26 CKD, 14 not CKD). Our Random Forest scored 97.5% accuracy on them, getting one patient wrong. We plan to report "97.5% accuracy" as our main result.
 
How much can we trust this number, and how should we present it?
 
---
 
## Prompt 2: Comparing two models evaluated in different ways
 
Two team members generated modelling code with different chatbots:
 
- **Logistic Regression (from ChatGPT)** was evaluated only with 5-fold cross-validation on the 160 development rows. It was never scored on the test set. CV results: accuracy 0.900, balanced accuracy 0.892, recall 0.92, ROC-AUC 0.97.
- **Random Forest (from DeepSeek)** was trained on the development rows and scored once on the 40 test rows, with no cross-validation:
 
```python
pipeline = Pipeline([
    ('scaler', StandardScaler()),
    ('classifier', RandomForestClassifier(random_state=42, class_weight='balanced'))
])
pipeline.fit(X_train, y_train)
y_pred = pipeline.predict(X_test)
print(f"Accuracy: {accuracy_score(y_test, y_pred) * 100:.2f}%")
```
 
Its test accuracy was 97.5%. We want to say Random Forest is our best model. Is that conclusion valid? How should testing be organised so the two models can be compared fairly?
 
---
 
## Prompt 3: Which metrics to report on the test set
 
For the Random Forest, we printed accuracy, a classification report and a confusion matrix. The labels were the strings "ckd" and "notckd":
 
```
              precision    recall  f1-score   support
         ckd       0.96      1.00      0.98        26
      notckd       1.00      0.93      0.96        14
    accuracy                           0.97        40
 
Confusion Matrix:
[[26  0]
 [ 1 13]]
```
 
For the Logistic Regression, we reported accuracy, balanced accuracy, recall and ROC-AUC from cross-validation. Our project goal is to detect CKD.
 
Which metrics should we report on the test set, and is anything about our current output ambiguous?
 
---
 
## Prompt 4: Comparators and baselines on the test set
 
During cross-validation we compared Logistic Regression against a majority-class baseline:
 
```python
models = {
    "Majority baseline": DummyClassifier(strategy="most_frequent"),
    "Logistic regression": make_pipeline(preprocessing, LogisticRegression(max_iter=1000)),
}
```
 
The majority baseline scored 0.638 accuracy in CV. On the test set we did not include any comparator; we only reported the Random Forest's score. We also did not measure whether our data preparation steps (median imputation, scaling, choosing five features) changed the test result.
 
What comparisons should our testing phase include so the test score is meaningful?
 
---
 
## Prompt 5: Test design when we pool several datasets
 
In Phase 1 all 200 labelled rows came from a single dataset, and the split was stratified by label only. For the final project we will pool three datasets that each have a CKD yes/no label. Their CKD rates are very different: roughly 50%, 62% and over 90%. We will also want to show whether adding the third dataset helped.
 
How should we design the train/test split and the test evaluation for the pooled data?
 
---
 
## Prompt 6: Keeping the test set unseen
 
Several steps in our Phase 1 notebook happened before the train/test split, on the full integrated table:
 
- median and mode imputation of age, hemoglobin, sodium, diabetes and hypertension
- z-score outlier detection on age, hemoglobin and sodium
- a correlation matrix used to decide which five features to keep
 
```python
for col in ["age", "hemoglobin", "sodium"]:
    median_val = clean_imputed[col].median()
    clean_imputed[col] = clean_imputed[col].fillna(median_val)
 
correlation_matrix = clean[features].corr()
```
 
The Random Forest was then trained and immediately scored on the test set in the same cell.
 
Does any of this compromise our test results? What rules should the testing phase follow?
 
