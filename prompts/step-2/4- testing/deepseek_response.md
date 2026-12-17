 ## Response to Prompt 1: Test set size and comparing the two models
 
**Verdict:** not valid. The models were measured on different data, with different metrics and preprocessing, and the test set is too small for a confident headline.
 
**What differs between the two models**
 
| | Logistic Regression | Random Forest |
| --- | --- | --- |
| CV score | Yes | No |
| Test score | No | Yes (40 rows) |
| Imputation | Median | None |
| Reported metric | Accuracy, balanced accuracy, recall, AUC | Accuracy, classification report |
 
**How much one mistake matters on 40 rows**
 
| Correct out of 40 | Accuracy | 95% interval (Wilson) |
| --- | --- | --- |
| 39 | 97.5% | about 87% to 99.6% |
| 37 | 92.5% | about 80% to 97% |
 
The intervals overlap heavily, so 97.5% and 92.5% are hard to tell apart.
 
**Options to make testing more reliable**
 
| Option | Effect | Cost |
| --- | --- | --- |
| Add more labelled data | Larger test set, narrower interval | Needs compatible datasets |
| Compare models on CV mean and standard deviation | Uses all 160 training rows | Still small data |
| Repeated CV (several seeds) | Steadier estimate | More compute |
| Bootstrap the test set | Interval for any metric | Quantifies uncertainty, adds no data |
 
**A fair procedure:** one shared function builds every model's pipeline; all models use the same saved folds and scorer; pick the winner on CV; then score all models on the test set once. A generic helper:
 
```python
def evaluate(pipe, X, y, folds, scorer):
    scores = cross_val_score(pipe, X, y, cv=folds, scoring=scorer)
    return scores.mean(), scores.std()
```
 
---
 
## Response to Prompt 2: Metrics and comparators on the test set
 
**Verdict:** switch to a CKD-focused metric, label the output clearly, and add two kinds of reference point.
 
**Problems in the current output, most serious first**
 
1. No shared main metric across the two models.
2. Accuracy treats a missed CKD case and a false alarm the same.
3. The confusion matrix has no labels, and with string labels row 0 is "ckd".
 
**Which metric answers which question**
 
| Metric | Question it answers |
| --- | --- |
| F1 (CKD = positive) | Overall quality at detecting CKD; the headline |
| Recall | Of the CKD patients, how many did we catch? |
| Precision | Of the patients we flagged, how many had CKD? |
| Specificity | Of the non-CKD patients, how many did we clear? |
| Balanced accuracy | Average of recall and specificity |
 
**Reference point 1: a trivial model.** "Always predict CKD" scores 65% accuracy and 0.788 F1 on your test set. Your Random Forest clears it easily here, but on a larger, more imbalanced pooled dataset the gap can shrink.
 
**Reference point 2: the model before data preparation**
 
| Design | How it works | Shows |
| --- | --- | --- |
| Cumulative stages | Baseline → + cleaning → + scaling → + feature selection | Added effect of each step in order |
| Ablation | Full pipeline minus one step at a time | Each step's contribution with the others present |
 
Cumulative stages are simpler and suit a course report. A labelled confusion matrix:
 
```python
cm = confusion_matrix(y_test, y_pred, labels=[0, 1])
pd.DataFrame(cm, index=["actual 0", "actual 1"],
             columns=["predicted 0", "predicted 1"])
```
 
---
 
## Response to Prompt 3: Split design for pooled data and keeping the test set unseen
 
**Verdict:** the Phase 1 results are mildly compromised. For the pooled data, plan the split around the comparisons you want to make.
 
**Severity of each Phase 1 issue**
 
| Step | Leaks? | Severity |
| --- | --- | --- |
| Median/mode imputation on all rows | Yes | Low |
| Z-score outliers on all rows | Only if rows are changed | Low (report only) |
| Feature choice from all-data correlations | Yes | Moderate |
| Train and test in one cell | Encourages tuning on test | High in practice |
 
**Risks of a naive pooled split, most serious first**
 
1. A dataset that is over 90% CKD inflates the pooled score.
2. The model may learn which dataset a row came from instead of the disease.
3. If adding a dataset also changes which original rows are in the test set, any change in score is confounded.
 
**Design choices**
 
| Goal | Choice |
| --- | --- |
| No leakage | Imputation, scaling and feature selection inside a Pipeline (or compute statistics on training rows only, by hand) |
| Stable CKD rates | Stratify on dataset + label |
| Fair with/without comparison | Split the original datasets the same way regardless of the new one; split the new one separately |
| Reproducibility | Save record IDs with their train/test assignment |
 
```python
strata = df["data_source"] + "_" + df["target"].astype(str)
train_idx, test_idx = train_test_split(
    df.index, test_size=0.2, random_state=42, stratify=strata)
```
 
Report pooled metrics, per-dataset metrics, and the with/without comparison on identical test rows. Keep testing in its own section and run it once.
 
