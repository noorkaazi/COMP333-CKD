o# Overview
In this stage of the project, we gave our two selected models, ChatGPT GPT-6.3 Astra-Light (ChatGPT+) and DeepSeek-V4.1-Flash-1241 (free version), the same prompt (see prompts/step-3/direct-prediction-comparison_prompt- 01 and 02 for full prompt). The first prompt (-01) consisted of giving the scope, context and the goal of the task at hand, as well as the specific requested output and format, and the training dataset. After a first answer from the LLM, we sent the second prompt (-02) along with the testing data. The LLM then presented its direct predictions of the ckd_diagnosis in a csv and GitHub format. On our side, we gathered the predictions of both models and plugged the results in the existing table calculating and displaying the F1-score, the macro F1-score, the accuracy, the precision, and the recall of each model. 

## Overall Comparison
<img width="1060" height="340" alt="image" src="https://github.com/user-attachments/assets/5ad405a1-cda7-431d-9a4e-216b282f9d9c" />
Above is a screenshot of the cell output of the comparison table.

## Comparing the Models
### Majority Baseline
The majority baseline achieved 65% accuracy, but its Macro F1 was only 0.394. This is important because it shows why accuracy alone can be misleading. The baseline predicts the majority class rather than learning to distinguish between CKD and non-CKD cases. Its recall of 1.000 does not mean it performs well on both classes.

### Logistic Regression (ChatGPT)
Logistic Regression achieved:
- 0.902 F1 for CKD.
- 0.875 accuracy.
- 0.885 recall.
It performed better than Random Forest and direct DeepSeek across most metrics. This suggests that a relatively simple supervised model was effective at identifying patterns in diagnosing chronic kidney disease.

### Random Forest (DeepSeek)
Random Forest achieved 0.775 accuracy and 0.824 F1 for predicting ckd_diagnosis. It performed worse than Logistic Regression in this experiment. This suggests that the Random Forest model did not generalize as well on this particular test set.

### Direct Prediction LLM using DeepSeek
Direct DeepSeek achieved 0.825 accuracy and 0.844 F1 for predicting ckd_diagnosis. Its precision was 1.000, meaning every case it predicted as CKD was actually CKD. However, its recall was 0.731, meaning it missed some actual CKD cases. This indicates that it was more conservative when predicting CKD.

### Direct LLM Prediction LLM using ChatGPT
Direct ChatGPT achieved perfect scores across all five metrics. It correctly classified every test example according to the reported evaluation. It outperformed the other approaches on this particular test set. However, a perfect score on a test set of only 40 examples does not establish that it will perform equally well on other datasets.

## Observations and Analysis
Logistic Regression outperformed both Random Forest and direct DeepSeek. This suggests that the simpler supervised approach was more effective than the Random Forest and DeepSeek approaches on this particular test set.
Direct DeepSeek had perfect precision but lower recall. It avoided false CKD predictions, but missed some actual CKD cases. This demonstrates why evaluating multiple metrics is important.
Direct ChatGPT achieved the highest scores. It classified all 40 test examples correctly according to your reported results. This is promising, but needs to be interpreted cautiously because the test set is relatively small.
