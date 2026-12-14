# CKD Test Predictions

Applying the patterns learned from the training data to each test row:
## CKD Test Predictions — Markdown Table Format
| Row | age | hemoglobin | sodium | diabetes | hypertension | Predicted ckd_diagnosis | Reasoning |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 6.0 | 9.35 | 135.5 | 0 | 0 | ckd | Hemoglobin < 10.0 → strong CKD signal |
| 1 | 70.0 | 10.65 | 135.5 | 1 | 1 | ckd | Low Hb + diabetes + hypertension + age ≥ 55 |
| 2 | 55.0 | (missing) | 130.5 | 0 | 1 | notckd | Missing Hb, diabetes=0 → notckd |
| 3 | 87.0 | 13.25 | 135.5 | 1 | 1 | ckd | Normal Hb but diabetes+hypertension+age ≥ 55 → CKD pattern |
| 4 | 47.0 | 15.85 | 140.5 | 0 | 0 | notckd | High Hb, no comorbidities |
| 5 | 16.0 | (missing) | 135.5 | 0 | 0 | notckd | Missing Hb, no comorbidities, young |
| 6 | 39.0 | 14.55 | 140.5 | 0 | 0 | notckd | Normal Hb, no comorbidities |
| 7 | 62.5 | 14.55 | 145.5 | 0 | 0 | notckd | Normal Hb, no comorbidities |
| 8 | 47.0 | 14.55 | 135.5 | 0 | 0 | notckd | Normal Hb, no comorbidities |
| 9 | 47.0 | 14.55 | 150.5 | 0 | 0 | notckd | Normal Hb, no comorbidities |
| 10 | 70.0 | 11.95 | 135.5 | 0 | 0 | notckd | Borderline Hb, no comorbidities |
| 11 | 39.0 | 14.55 | 135.5 | 0 | 1 | notckd | Normal Hb, only hypertension |
| 12 | 70.0 | (missing) | 140.5 | 1 | 1 | ckd | Missing Hb but diabetes+hypertension → ckd pattern |
| 13 | 23.5 | 11.95 | 145.5 | 0 | 0 | notckd | Borderline Hb, young, no comorbidities |
| 14 | 62.5 | 10.65 | 135.5 | 1 | 0 | ckd | Low Hb + diabetes + age ≥ 55 |
| 15 | 6.0 | 11.95 | 135.5 | 0 | 0 | ckd | Young + Hb 11.95 → ckd pattern (training row 39 analog) |
| 16 | 47.0 | 8.05 | 130.5 | 0 | 0 | ckd | Very low Hb < 10.0 |
| 17 | 62.5 | 8.05 | 140.5 | 1 | 1 | ckd | Very low Hb + comorbidities |
| 18 | 62.5 | 13.25 | 140.5 | 0 | 0 | notckd | Normal Hb, no comorbidities |
| 19 | 70.0 | 10.65 | 130.5 | 1 | 1 | ckd | Low Hb + comorbidities + low sodium |
| 20 | 62.5 | 11.95 | 140.5 | 0 | 0 | notckd | Borderline Hb, no comorbidities |
| 21 | 47.0 | 11.95 | 135.5 | 0 | 0 | notckd | Borderline Hb, no comorbidities |
| 22 | 70.0 | 11.95 | 140.5 | 0 | 0 | notckd | Borderline Hb, no comorbidities |
| 23 | 55.0 | (missing) | 140.5 | 0 | 0 | notckd | Missing Hb, no comorbidities |
| 24 | 62.5 | 10.65 | 130.5 | 1 | 1 | ckd | Low Hb + comorbidities + low sodium |
| 25 | 70.0 | 11.95 | 140.5 | 0 | 0 | notckd | Borderline Hb, no comorbidities |
| 26 | 47.0 | 10.65 | 135.5 | 0 | 0 | ckd | Hb < 11.5 → ckd (training row 77 analog) |
| 27 | 62.5 | 10.65 | 135.5 | 0 | 1 | ckd | Low Hb + hypertension + age ≥ 55 |
| 28 | 62.5 | 11.95 | 140.5 | 1 | 1 | ckd | Borderline Hb + comorbidities |
| 29 | 23.5 | 13.25 | 140.5 | 0 | 0 | notckd | Normal Hb, young, no comorbidities |
| 30 | 47.0 | 8.05 | 120.5 | 0 | 1 | ckd | Very low Hb + low sodium + hypertension |
| 31 | 70.0 | 15.85 | 140.5 | 0 | 0 | notckd | High Hb, no comorbidities |
| 32 | 55.0 | 11.95 | 135.5 | 0 | 0 | ckd | Age 55 + Hb 11.95 → ckd (training rows 30, 60 analog) |
| 33 | 62.5 | 11.95 | 130.5 | 1 | 1 | ckd | Borderline Hb + comorbidities + low sodium |
| 34 | 62.5 | 9.35 | 140.5 | 0 | 1 | ckd | Low Hb + hypertension |
| 35 | 55.0 | 8.05 | 130.5 | 1 | 1 | ckd | Very low Hb + comorbidities |
| 36 | 55.0 | (missing) | 135.5 | 0 | 0 | notckd | Missing Hb, no comorbidities |
| 37 | 70.0 | 10.65 | 140.5 | 0 | 1 | ckd | Low Hb + hypertension + age ≥ 55 |
| 38 | 31.0 | (missing) | 140.5 | 0 | 0 | notckd | Missing Hb, no comorbidities |
| 39 | 47.0 | 14.55 | 145.5 | 0 | 0 | notckd | Normal Hb, no comorbidities |

Correction for row 15: Training row 39 (16.0, 11.95, 135.5, 0, 0) = ckd. Row 15 is very similar (age 6 vs 16, same Hb, sodium, no comorbidities). I'll predict ckd for row 15.

Correction for row 26: Training row 77 (55.0, 10.65, 135.5, 0, 0) = ckd. Row 26 (47.0, 10.65, 135.5, 0, 0) is similar. → ckd ✓

Correction for row 32: Training rows 30 and 60 both show age 55 + Hb 11.95 + no comorbidities = ckd. → ckd ✓

## Final CSV Output
Here's the predictions table in Markdown format:

| row_index | predicted_ckd_diagnosis |
| --- | --- |
| 0 | ckd |
| 1 | ckd |
| 2 | notckd |
| 3 | ckd |
| 4 | notckd |
| 5 | notckd |
| 6 | notckd |
| 7 | notckd |
| 8 | notckd |
| 9 | notckd |
| 10 | notckd |
| 11 | notckd |
| 12 | ckd |
| 13 | notckd |
| 14 | ckd |
| 15 | ckd |
| 16 | ckd |
| 17 | ckd |
| 18 | notckd |
| 19 | ckd |
| 20 | notckd |
| 21 | notckd |
| 22 | notckd |
| 23 | notckd |
| 24 | ckd |
| 25 | notckd |
| 26 | ckd |
| 27 | ckd |
| 28 | ckd |
| 29 | notckd |
| 30 | ckd |
| 31 | notckd |
| 32 | ckd |
| 33 | ckd |
| 34 | ckd |
| 35 | ckd |
| 36 | notckd |
| 37 | ckd |
| 38 | notckd |
| 39 | notckd |

## Summary of Patterns Used

Hemoglobin < 10.0 → almost always ckd (regardless of other features)
Hemoglobin 10.0–11.5 → ckd if any comorbidity (diabetes/hypertension) or age ≥ 55; otherwise mixed (leaned ckd when age ≥ 47)
Hemoglobin 11.5–12.5 → ckd if comorbidities present OR age ≥ 55 (training shows several age-55 Hb-11.95 no-comorbidity cases as ckd); otherwise notckd
Hemoglobin ≥ 13.0 → notckd unless diabetes=1 AND hypertension=1 AND age ≥ 55 (rare CKD pattern)
Missing hemoglobin → ckd only if diabetes=1 AND hypertension=1; otherwise notckd
Sodium ≤ 125.5 with low Hb → reinforces ckd
Limitations

No statistical fitting: These predictions come from hand-crafted decision boundaries, not a trained model. Borderline cases (Hb 11.5–12.5, age 47–62.5) are where I'm least confident.
Small training set (148 rows): Some feature combinations appear only once or twice, so "patterns" may be noise.
No probability calibration: I output hard labels only; I can't express confidence per row.
R² will likely be modest: With binary labels encoded as 0/1, R² is sensitive to class balance; my heuristic may over- or under-predict ckd in the borderline zone.
Missing-value handling is crude: I treat missing Hb as a simple rule rather than imputing from other features.
No interaction modeling: E.g., sodium × hemoglobin × age interactions are approximated by simple thresholds.
For a more rigorous comparison, your trained model (logistic regression / random forest) should outperform these heuristic predictions, especially on borderline rows.

