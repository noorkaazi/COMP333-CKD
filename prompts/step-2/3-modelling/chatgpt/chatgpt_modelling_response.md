Based on your existing notebook, I recommend keeping **Section 6 – Modelling** focused on selecting the best model and preparation configuration using training cross-validation results, then training the final models for a fair comparison between the two-dataset and three-dataset approaches.

You have already implemented most of the necessary training functions in Section 3, so there is no need to redefine your models or preprocessing pipelines.

## **1. Model selection based on your existing results**

Your previous sections produced the following cross-validation F1-scores:

Logistic Regression

Random Forest

**Baseline**

0.6642

0.8670

**Cleaning**

0.6818

**0.8700**

**Transformation**

0.6943

0.8683

**Feature selection**

0.6826

0.8543

Mean F1-score from five-fold cross-validation on the training partition. Scale: 0–1.

| Preparation stage | Logistic Regression | Random Forest |
| ----------------- | ------------------- | ------------- |
| Baseline          | 0.6642              | 0.8670        |
| Cleaning          | 0.6818              | **0.8700**    |
| Transformation    | **0.6943**          | 0.8683        |
| Feature selection | 0.6826              | 0.8543        |

The best-performing configuration is **Random Forest with cleaning only**, achieving a mean CV F1-score of 0.8700.

This means your final pipeline should use:

- Median imputation for missing values.
- All six shared numerical features.
- No standardization.
- No feature selection.
- Random Forest with 100 estimators and balanced class weights.
- Random seed of 42, consistent with the rest of your notebook.

Although feature selection reduced the number of predictors, it also reduced performance. Similarly, standardization improved Logistic Regression but did not improve Random Forest.

The difference between cleaning and transformation for Random Forest is small, so this selection reflects the highest observed mean CV score rather than a demonstrated statistically significant improvement.

## **2. Section 6 – Modelling**

Here is what I recommend adding directly to your Google Colab notebook, divided into Markdown and code cells to remain consistent with your previous sections.

### **Markdown cell — 6. Modelling**

## 6. Modelling

We select the final model and preparation configuration based exclusively on the mean F1-score obtained through five-fold cross-validation on the training data. This prevents the test set from influencing model selection.

To evaluate the effect of integrating the third dataset, we train the selected pipeline under two configurations:

- **Two-dataset model:** trained on UCI and BD-KDD.
- **Three-dataset model:** trained on UCI, BD-KDD and Kaggle CKD.

Both configurations use the same features, preprocessing techniques, model hyperparameters and random seed. The original training and testing partitions remain unchanged to ensure a fair comparison.

### **Code cell — 6.1 Final model selection**

This cell automatically selects the best configuration from your existing `cv_results` rather than hardcoding Random Forest and cleaning.

```
# 6.1 Select the final model using training CV results
cv_summary = pd.DataFrame(cv_results)

prepared_results = cv_summary[cv_summary["stage"] != "baseline"].copy()
prepared_results = prepared_results.sort_values(
    "cv_f1", ascending=False).reset_index(drop=True)
display(prepared_results)

best = prepared_results.iloc[0]
final_stage = best["stage"]
final_model_name = best["model"]

print("Selected model:", final_model_name)
print("Selected preparation:", final_stage)
print(f"Mean CV F1: {best['cv_f1']:.4f}")
print(f"CV standard deviation: {best['cv_std']:.4f}")

prepared_results.to_csv(OUT / "model_selection_cv.csv", index=False)
```

Expected output based on your previous cells:
```
Selected model: Random Forest
Selected preparation: cleaning
Mean CV F1: 0.8700
CV standard deviation: 0.0080
```

I excluded the baseline from the candidate configurations because your guidelines specifically ask you to select a final **prepared** model. Including it would not change the selected model in this case.

### **Markdown cell — Model selection results**

Random Forest with median imputation achieved the highest mean cross-validation F1-score of 0.8700. Standardization and feature selection did not improve its performance. Therefore, we retain all six numerical features and use median imputation with Random Forest as our final pipeline.

