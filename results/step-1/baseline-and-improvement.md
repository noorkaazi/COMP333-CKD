## Baseline and Improvement *UPDATE PLZ*

- **Model:** Logistic Regression
- **Evaluation metric:** Binary F1-score
- **Prediction target:** CKD diagnosis
- **Dataset:** D2 — CKD Dataset V2
- **Train/test split:** 80/20, stratified, with random state 42

| Data Preparation Step | Baseline Score | New Score | Delta (New − Baseline) |
| --- | ---: | ---: | ---: |
| Cleaning | 1.000 | 1.000 | 0.000 |
| Transformation | 1.000 | 0.889 | -0.111 |
| Feature Selection | 1.000 | 0.902 | -0.098 |

### Analysis

- **Cleaning:** The F1-score remained unchanged because no duplicate or outlier records were removed.

- **Transformation:** The F1-score decreased from 1.000 to 0.889 because converting intervals into numerical estimates changed how the original information was represented.

- **Feature selection:** Reducing the number of features from nine to five improved the F1-score from 0.889 to 0.902 since the retained features were also more compatible across the three datasets.

Even though the final model did not outperform the baseline, data preparation improved consistency and compatibility across the datasets.
