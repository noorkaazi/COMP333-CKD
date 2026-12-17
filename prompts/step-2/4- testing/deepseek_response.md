## Response to Prompt 1: Size and reliability of the test set
 
**Verdict:** "97.5% accuracy" overstates what 40 rows can tell you. Report it, but with its uncertainty and next to your CV results.
 
**How much each extra mistake would move the score**
 
| Correct out of 40 | Accuracy | 95% interval (Wilson) |
| --- | --- | --- |
| 39 | 97.5% | about 87% to 99.6% |
| 37 | 92.5% | about 80% to 97% |
 
The two intervals overlap heavily. A model that scored 92.5% on this test set could be just as good as one that scored 97.5%.
 
**Options to make the test score more reliable**
 
| Option | Effect | Cost |
| --- | --- | --- |
| Add more labelled data | Larger test set, narrower interval | Requires compatible datasets |
| Report CV mean and standard deviation as the main comparison | Uses all 160 development rows across 5 folds | Still small data |
| Repeated CV (several seeds) | Steadier estimate | More compute; still not a true hold-out |
| Bootstrap the test set | Gives an interval for any metric | Does not add information, only quantifies it |
 
The first option matters most. With several hundred test rows, one mistake costs well under 1 point.
 
A generic sketch for a bootstrap interval on any metric:
 
```python
rng = np.random.default_rng(42)
scores = []
for _ in range(1000):
    idx = rng.integers(0, len(y_test), len(y_test))
    scores.append(f1_score(y_test.iloc[idx], y_pred[idx]))
low, high = np.percentile(scores, [2.5, 97.5])
```
 
---
 
## Response to Prompt 2: Comparing two models evaluated in different ways
 
**Verdict:** not valid. Each model was measured on different data, with different metrics and different preprocessing.
 
**What differs**
 
| | Logistic Regression | Random Forest |
| --- | --- | --- |
| CV score | Yes | No |
| Test score | No | Yes (40 rows) |
| Imputation | Median | None |
| Scaling | Yes | Yes (no effect on trees) |
| Reported metric | Accuracy, balanced accuracy, recall, AUC | Accuracy, classification report |
 
**A fair procedure in four steps**
 
1. **Same inputs.** Every model gets the same features and the same preprocessing pipeline, built by one function.
2. **Same validation.** Every model runs on the same saved CV folds with the same scorer.
3. **Select on validation.** Pick the model with the best mean CV score. Write the choice down.
4. **Test everything once.** Score all models on the test set after the choice, and report them all.
 
A generic sketch of a shared helper:
 
```python
def evaluate(pipe, X, y, folds, scorer):
    scores = cross_val_score(pipe, X, y, cv=folds, scoring=scorer)
    return scores.mean(), scores.std()
```
 
**Why test all models, not just the winner?** If you only test the chosen model, readers cannot see whether CV picked well. Showing both also lets you report honestly if the test ranking differs from CV.
 
---
 
## Response to Prompt 3: Which metrics to report on the test set
 
**Verdict:** switch from accuracy to a CKD-focused metric, and remove the label ambiguity.
 
**Problems in the current output, most serious first**
 
1. **No shared main metric across models.** Nothing in the two outputs can be compared directly.
2. **Accuracy hides the type of error.** For CKD screening, a missed CKD case and a false alarm have different consequences. Accuracy treats them the same.
3. **Confusing confusion matrix.** With string labels, row 0 is "ckd" (alphabetical order), the opposite of the usual "0 = negative" reading. The printed matrix has no labels.
 
**Which metric answers which question**
 
| Metric | Question it answers |
| --- | --- |
| F1 (CKD = positive) | Overall quality at detecting CKD; use as the headline |
| Recall (sensitivity) | Of the CKD patients, how many did we catch? |
| Precision | Of the patients we flagged, how many really had CKD? |
| Specificity | Of the non-CKD patients, how many did we correctly clear? |
| Balanced accuracy | Average of recall and specificity; fair under imbalance |
 
Make the matrix explicit:
 
```python
cm = confusion_matrix(y_test, y_pred, labels=[0, 1])
pd.DataFrame(cm, index=["actual 0", "actual 1"],
             columns=["predicted 0", "predicted 1"])
```
 
---
 
## Response to Prompt 4: Comparators and baselines on the test set
 
**Verdict:** the test score needs two kinds of reference points: a trivial model, and the same model before data preparation.
 
**1. A trivial comparator**
 
| Comparator | Test accuracy | Test F1 (CKD) |
| --- | --- | --- |
| Always predict CKD | 65.0% | 0.788 |
| Your Random Forest | 97.5% | 0.98 |
 
Here the Random Forest clearly beats it. In a larger, more imbalanced pooled dataset the gap can shrink or vanish, which is why the comparator must always be shown.
 
**2. A preparation baseline**
 
To claim that data preparation improved results, measure the model with and without it. Two designs:
 
| Design | How it works | Shows |
| --- | --- | --- |
| Cumulative stages | Baseline → + cleaning → + scaling → + feature selection | The added effect of each step in order |
| Ablation | Full pipeline minus one step at a time | What each step contributes when the others are present |
 
Cumulative stages are simpler and fit a course report well. For each stage, record CV F1, test F1 and the change from baseline, then plot test F1 by stage with the trivial comparator as a dashed line.
 
**Keep in mind:** these test-set comparisons describe results; they should not be used to go back and choose a stage or model.
 
---
 
## Response to Prompt 5: Test design when we pool several datasets
 
**Verdict:** a single label-stratified split is not enough once sources differ this much. Plan the split around the comparisons you want to make.
 
**Risks of a naive pooled split, most serious first**
 
1. **One source dominates the overall score.** A source that is over 90% CKD inflates the pooled F1.
2. **The model learns the source instead of the disease.** If source-level patterns correlate with the label, the model can score well without learning anything clinical.
3. **No fair test of the new dataset.** If adding the new source also changes which original rows land in the test set, any change in score is confounded.
 
**Split design**
 
| Goal | Design choice |
| --- | --- |
| Keep each source's CKD rate stable | Stratify on a combined key: source + label |
| Fair with/without comparison | Split each original source the same way regardless of the new source; split the new source separately; combine |
| Reproducibility | Save record IDs and their train/test assignment |
 
A generic sketch of a combined stratification key:
 
```python
strata = df["data_source"] + "_" + df["target"].astype(str)
train_idx, test_idx = train_test_split(
    df.index, test_size=0.2, random_state=42, stratify=strata)
```
 
**What to report**
 
- Pooled test metrics.
- Per-source test metrics, with row counts and CKD rates.
- With versus without the new source, scored on identical original-source test rows.
 
---
 
## Response to Prompt 6: Keeping the test set unseen
 
**Verdict:** the test results are mildly compromised. The bigger risk is the habit of training and testing in the same cell.
 
**Severity of each issue**
 
| Step before the split | Leaks? | Severity |
| --- | --- | --- |
| Median/mode imputation on all rows | Yes | Low: medians move little |
| Z-score outlier detection on all rows | Only if rows are removed or changed | Low here: report only |
| Feature choice from all-data correlations | Yes, a decision informed by test rows | Moderate; higher if the label is involved |
| Train and test in one cell | Encourages tuning on test | High in practice, because it repeats |
 
**Two ways to make it safe**
 
| Approach | How |
| --- | --- |
| Pipeline-based (recommended) | Put imputation, scaling and feature selection inside a scikit-learn Pipeline; CV refits them on each training fold |
| Manual | Compute statistics on the training split only, store them, and apply them to the test split |
 
The pipeline approach is less error-prone, because it is impossible to forget a step during CV.
 
**Workflow rules**
 
1. Split before anything is learned from the data.
2. Do all selection and tuning with CV on training data.
3. Put testing in its own notebook section, after the model choice is recorded.
4. Run the test section once. If it has to be rerun after a bug fix, say so in the report.
5. Save the predictions and metrics to files, so the reported numbers can be traced to one run.
 
