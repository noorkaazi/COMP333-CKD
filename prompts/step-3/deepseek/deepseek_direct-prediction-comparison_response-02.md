# CKD Test Predictions

Applying the patterns learned from the training data to each test row, here is a downloaded csv file to use for your Google Colab project:
- `final_predicted_ckd_diagnosis_output.csv`

## Final CSV Output Format
Here's the predictions table in Markdown format:
| row_index | target |
| --- | --- |
| 0 | ckd |
| 1 | notckd |
| ... | ... |

## Summary of Patterns Used
Hemoglobin < 10.0 → almost always ckd (regardless of other features)
Hemoglobin 10.0–11.5 → ckd if any comorbidity (diabetes/hypertension) or age ≥ 55; otherwise mixed (leaned ckd when age ≥ 47)
Hemoglobin 11.5–12.5 → ckd if comorbidities present OR age ≥ 55 (training shows several age-55 Hb-11.95 no-comorbidity cases as ckd); otherwise notckd
Hemoglobin ≥ 13.0 → notckd unless diabetes=1 AND hypertension=1 AND age ≥ 55 (rare CKD pattern)
Missing hemoglobin → ckd only if diabetes=1 AND hypertension=1; otherwise notckd
Sodium ≤ 125.5 with low Hb → reinforces ckd
Limitations

No statistical fitting: These predictions come from hand-crafted decision boundaries, not a trained model. Borderline cases (Hb 11.5–12.5, age 47–62.5) are where I'm least confident.
No probability calibration: I output hard labels only; I can't express confidence per row.
R² will likely be modest: With binary labels encoded as 0/1, R² is sensitive to class balance; my heuristic may over- or under-predict ckd in the borderline zone.
Missing-value handling is crude: I treat missing Hb as a simple rule rather than imputing from other features.
No interaction modeling: E.g., sodium × hemoglobin × age interactions are approximated by simple thresholds.
For a more rigorous comparison, your trained model (logistic regression / random forest) should outperform these heuristic predictions, especially on borderline rows.
