## Verification of Results

- We used the same held-out test set to evaluate the baseline models, the models after each data preparation step, and the direct LLM predictions.
- We calculated imputation and scaling values using only the training data in each fold to avoid data leakage.
- We checked for potential duplicate records across the three datasets and found no matching complete records. All 3,047 observations were retained.
- We compared the cross-validation and test F1-scores to evaluate model performance.

Data preparation improved Logistic Regression's test F1-score but slightly reduced Random Forest's test F1-score. The direct LLM predictions produced competitive results but were not clearly better than our trained classifiers.

### LLM Knowledge of the Dataset

We provided both LLMs with the following prompt to check their knowledge of the dataset:

> Based on your understanding of your task and of the data, describe what these columns mean/represent: pcc, ba and bgr.

**Comparison of Responses**

| Attribute | ChatGPT | DeepSeek |
| --- | --- | --- |
| `pcc` | Pus Cell Clumps | Pus Cell Clumps |
| `ba` | Bacteria | Bacteria |
| `bgr` | Random Blood Glucose | Random Blood Glucose |

Both LLMs correctly identified the three attributes and explained their meanings. ChatGPT also identified differences in how the attributes were represented across the datasets, while DeepSeek provided additional information about missing values and numerical ranges.

### Findings

The responses suggest that both LLMs were familiar with the UCI CKD dataset. However, correctly describing the attributes does not prove that they had previously seen individual records or that the dataset was part of their training data.

Therefore, we did not rely solely on their recommendations and used our own data and evaluation results to assess the final implementation.
