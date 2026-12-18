## Baseline and Improvement

- **Models:** Logistic Regression and Random Forest
- **Evaluation metric:** Binary F1-score on the held-out test set
- **Prediction target:** CKD diagnosis
- **Dataset:** Three integrated CKD datasets (3,047 observations)
- **Train/test split:** 80/20, stratified, with random state 42

Please note that we chose to evaluate both Logistic Regression and Random Forest to compare how each data preparation step affects the performance of different classifiers.

### Logistic Regression

| Data Preparation Step | Baseline Score | New Score | Delta (New − Baseline) |
| --- | ---: | ---: | ---: |
| Cleaning | 0.6482 | 0.6740 | +0.0258 |
| Transformation | 0.6482 | 0.6886 | +0.0404 |
| Feature selection | 0.6482 | 0.7005 | +0.0523 |

### Random Forest

| Data Preparation Step | Baseline Score | New Score | Delta (New − Baseline) |
| --- | ---: | ---: | ---: |
| Cleaning | 0.8583 | 0.8545 | -0.0039 |
| Transformation | 0.8583 | 0.8512 | -0.0071 |
| Feature selection | 0.8583 | 0.8412 | -0.0171 |
