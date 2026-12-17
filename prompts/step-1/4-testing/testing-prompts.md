# Testing stage: prompt ideas

> Suggested prompts, not prompts that were sent. Only add a prompt to the repository once you have actually sent it and saved the reply.

# Part A: Starting the testing stage from scratch

## Prompt 1

I'm working on a binary classification project that predicts chronic kidney disease (CKD) from three integrated datasets. I'm responsible for the testing stage. Our main metric is F1 with CKD as the positive class. What should a good testing stage include for a classification pipeline? What mistakes do students commonly make here?

## Prompt 2

Our project requires reporting the improvement in F1 over a baseline after each data preparation step (cleaning, transformation, feature selection). How should we use the held-out test set for this without using it to make decisions?

## Prompt 3

We have 3047 rows from three sources: UCI (400 rows, 62.5% CKD), BD-KDD (988 rows, 51% CKD) and Kaggle (1659 rows, 92% CKD). How should we split the data into training and test sets? Should we stratify by label only, or by label and source? Explain why.

## Prompt 4

When should the test set be created and used in the pipeline? Which steps (imputation, scaling, feature selection, model choice) must be fitted only on training data, and how do we make sure of that in scikit-learn?

## Prompt 5

One of our sources is 92% positive and the pooled data is about 75% positive. Is F1 for the positive class enough on its own? Which other metrics and simple comparators should we report next to it, and why?

## Prompt 6

What is the F1 score of a model that always predicts CKD when 75% of rows are CKD? What does that mean for how we should interpret our model's F1?

## Prompt 7

Should we report test results separately for each data source? What could a pooled score hide?

## Prompt 8

We want to know whether adding the third dataset (Kaggle) helped. How do we test that fairly, given that its class balance is very different from the other two?

## Prompt 9

Write a testing cell for Google Colab. It should assume fitted scikit-learn pipelines already exist for four cumulative stages and two models, along with X_test, y_test and source_test. It should report F1, precision, recall, specificity and balanced accuracy for each stage, the change from baseline, an always-predict-CKD comparator, results per source, and save the tables as CSV.

## Prompt 10

Here are our test results. Interpret them. Is anything suspicious? What can we honestly claim in our report, and what should we not claim?

## Prompt 11

Another AI reviewed our testing approach and said. Which of its points are correct, which are wrong, and what did it miss?

# Part B: Follow-up prompts on our actual results

## Prompt 12

Our final Random Forest has test F1 = 0.8412, but always predicting CKD gives 0.8566 on the same 610 rows. Its balanced accuracy is 0.63 and specificity 0.39. Explain in plain language why a model that discriminates better than chance can still lose on F1. Which metric should we put first in our slides, and why?

## Prompt 13

In 5-fold CV our Random Forest's F1 was 0.854–0.870, and the training data is about 75% positive. Estimate what an always-predict-CKD model would score in CV. Should we have added that comparator to the CV table before opening the test set?

## Prompt 14

Here is our Random Forest confusion matrix on the test set: [[59, 94], [57, 400]] (rows = actual 0/1, columns = predicted 0/1). Compute F1, precision, recall, specificity and balanced accuracy step by step, so I can check them against our notebook.

## Prompt 15

Kaggle CKD has 27 negatives in our test set, and our model identified 3 of them. What is the 95% confidence interval for specificity? Explain whether we can say anything reliable about Kaggle specificity.

## Prompt 16

Our Logistic Regression has balanced accuracy below 0.5 in every data source (UCI 0.46, BD-KDD 0.48, Kaggle 0.42), but 0.55 when pooled. Explain how this is possible, and what it says about whether the model learned CKD or learned which dataset a row came from.

## Prompt 17

How could we test, using only training data, whether our six features (age, serum creatinine, blood urea, sodium, potassium, hemoglobin) can identify which of the three datasets a row came from? Explain what each possible outcome would mean for our results.

## Prompt 18

Our preparation stages changed Random Forest test F1 by −0.004, −0.007 and −0.017 on 610 rows. How would we use a paired bootstrap to tell whether these differences are real? Describe the method briefly. Don't write a full implementation.

## Prompt 19

Adding the Kaggle dataset lowered F1 on the same 278 UCI + BD-KDD test rows (RF 0.656 → 0.634, LR 0.554 → 0.486). What is the correct way to word this conclusion in a report, given that we didn't run a significance test?

## Prompt 20

Summarise the 5 most important things a grader should check to trust our testing results, in one sentence each.

## Prompt 21

Here is our improvement table. Suggest how to present it on one slide so the always-predict-CKD comparator is impossible to miss.
