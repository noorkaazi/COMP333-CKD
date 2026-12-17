# Overview
In this stage of the project, we gave our two selected models, ChatGPT GPT-6.3 Astra-Light (ChatGPT+) and DeepSeek-V4.1-Flash-1241 (free version), the same prompt (see prompts/step-3/direct-prediction-comparison_prompt- 01 and 02 for full prompt). The first prompt (-01) consisted of giving the scope, context and the goal of the task at hand, as well as the specific requested output and format, and the training dataset. After a first answer from the LLM, we sent the second prompt (-02) along with the testing data. The LLM then presented its direct predictions of the ckd_diagnosis in a csv and GitHub format. On our side, we gathered the predictions of both models and plugged the results in the existing table calculating and displaying the F1 score, the balanced accuracy, the precision, and the recall of each model. 

## Overall Comparison
<img width="1207" height="378" alt="image" src="https://github.com/user-attachments/assets/1f8bdbeb-3ec0-4e0a-8dc3-cae4bee301d6" />
Above is a screenshot of the cell output of the comparison table.

## Comparing the Models
### Comparison using F1 Score
ChatGPT and DeepSeek seem to outperform both traditional ML model families on held-out F1, and the Random Forest remains the strongest trained ML model. There are also important differences in how the models classify CKD-positive (1) and CKD-negative (0) observations.
- ChatGPT achieved the highest F1 score at 0.8614.
- Random Forest baseline achieved 0.8583, only 0.0031 below ChatGPT.
- DeepSeek achieved 0.8472, slightly below Random Forest.
- Logistic Regression improved considerably through preparation, but remained behind the other approaches.
The difference between ChatGPT and Random Forest is only 0.31 percentage points, since this is a small difference, ChatGPT is not definitively superior.

### Comparison using Precision, Recall and & Specificity
**Precision:**
- ChatGPT achieved the highest precision (0.8460).
  - Among observations predicted as CKD-positive, approximately 84.6% were actually CKD-positive.

**Recall:**
- Random Forest baseline achieved the highest recall (0.9081).
  - It identified approximately 90.8% of actual CKD-positive observations.

**Specificity:**
- ChatGPT achieved the highest specificity (0.5229).
  - It correctly identified approximately 52.3% of actual CKD-negative observations.
Random Forest has higher recall, but ChatGPT has a better balance between identifying positive and negative cases.

### Comparison using Balanced Accuracy
Balanced accuracy averages sensitivity (recall) and specificity.
ChatGPT achieved 0.7002, compared with:
- DeepSeek: 0.6827
- Random Forest baseline: 0.6436
- Logistic Regression final: 0.5526
This reinforces the observation that ChatGPT performed relatively well across both classes, rather than achieving its F1 score solely by identifying positive cases.

## Observations and Analysis
The evaluation results demonstrate differences in performance between the traditional machine learning models and the direct LLM predictions. 
Logistic Regression benefited consistently from the cumulative data preparation stages, with its test F1 score increasing from 0.6482 at baseline to 0.7005 after feature selection. In contrast, Random Forest achieved its strongest test F1 score at baseline (0.8583), with subsequent preparation stages producing slight decreases in performance. This demonstrates that additional data preparation does not necessarily improve every model family.
When comparing the trained models with the direct LLM predictions, ChatGPT achieved the highest test F1 score of 0.8614, followed closely by Random Forest baseline at 0.8583. DeepSeek achieved an F1 score of 0.8472. Although ChatGPT achieved the highest F1 score, the difference between it and Random Forest was relatively small. However, their other evaluation metrics revealed different classification behaviours. Random Forest achieved higher recall (0.9081), whereas ChatGPT achieved higher precision (0.8460) and specificity (0.5229). ChatGPT also achieved higher balanced accuracy (0.7002) than Random Forest (0.6436).

These findings suggest that the models differ in their ability to identify CKD-positive and CKD-negative observations. While Random Forest was more effective at identifying actual positive cases, ChatGPT demonstrated a better balance between the two classes according to balanced accuracy and achieved a similar overall F1 score. DeepSeek also achieved a relatively similar F1 score while exhibiting noticeably different precision, recall and specificity.
Overall, the results demonstrate that direct LLM predictions can achieve competitive performance compared with trained machine learning models on this dataset. However, these results should be interpreted within the scope of the particular dataset, test split, prompting procedure and evaluation methodology used in this experiment.
