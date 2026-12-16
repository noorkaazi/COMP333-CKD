Data Integration - LLM Evaluation and Final Implementation

## Objective

The purpose of this stage is to integrate three chronic kidney disease (CKD) datasets into a consistent and traceable representation while preserving their original attributes, measurement formats, labels, and source information. The scope is structural integration.

| ID  | Original Dataset                                   | Raw CSV Dimensions |
| --- | -------------------------------------------------- | ------------------ |
| D1  | chronic_kidney_disease_risk_prediction_dataset.csv | 50 000 x 40        |
| D2  | ckd-dataset-v2.csv                                 | 202 x 29           |
| D3  | Bangladesh_CKD_Dataset.csv                         | 20 192 x 43        |

| LLM      | Model Identification        |
| -------- | --------------------------- |
| Deepseek | DeepSeek-V3 (deepseek-chat) |
| ChatGPT  | OpenAI GPT-6.2              |

## LLM Recommendations

The following analysis uses the responses and Colab logs to improve the design choices for the data integration phase.

The initial prompt asked each LLM to independently analyze the three datasets, identify attributes, assess their compatibility (meanings, measurement units, types, and encodings), evaluate target compatibility, and recommend an integration method with runnable Google Colab code. We explicitly restricted the work to the integration phase and requested to not create false results.

The workflow had three interactions:

1. Obtaining a proposed integration strategy and implementation
2. Running each implementation against the original datasets, returning its measured output to the corresponding LLM, asking it to interpret its results, and identifying errors and recommended corrections.
3. Giving each LLM the other's implementation and execution results and asking it to compare both approaches, identifying limitations and suggesting improvements.

Please refer to the accompanying prompts and responses available in the repository.

Both LLMs recommended standardizing the dataset structures (schema harmonization) followed by vertical concatenation rather than joining the datasets on patient IDs. Indeed, both recognized that CKD risk, CKD diagnosis, and an early CKD flag are diff targets and retained them separately.

DeepSeek proposed a 22-column dataset with broader clinical coverage. It created one dataframe per source, standardized binary (yes/no) values, retained source identity, carried over clinical concepts, and performed a row-count assertion that involved missing data tracking, ensuring vitals fell within realistic human ranges, and catching duplicate patient records from Bangladesh. Initially, the model guessed a lot of column names, though the recorded version had already fixed some of those errors.

ChatGPT proposed a more conservative schema. It has 45 columns representing 9 candidate clinical concepts. It kept source specific identifiers, original measurement strings, numeric boundaries, representation types, and separate targets. It verified and removed two D2 metadata rows and separate numerical and categorical blood pressure from D2's binary representation. Its approach preserved intervals without assigning artificial midpoints.

## Validation

We inspected the original column names, dimensions, distributions, and values, ran both implementations in Colab, and compared their outputs to the source files. We considered the correctness of the data and not simply whether the code executed successfully.

- Metadata

DeepSeek's row-count validation succeeded even though it kept two metadata rows in D2. Consequently, D2 held merely 200 valid observations rather than 202.

- Blood pressure

D2 included 92 zeros and 108 ones. Since these represent categories instead of measured pressures, DeepSeek flagged all 200 as out-of-range, whereas ChatGPT maintained their separation.

- Numerical intervals

Six attributes in D2 featured 733 bounded intervals, 466 open-ended ones, and a single unrecognized grf entry. DeepSeek kept some interval strings but left them out of numerical range assessments, while ChatGPT explicitly retained both their boundaries and types.

- Gender

D1 had 16,685 Other values. DeepSeek's mapping of male/female would transform these into missing data, whereas ChatGPT removed the entire field.

| Dataset | Target         | Distribution                                         |
| ------- | -------------- | ---------------------------------------------------- |
| D1      | CKD risk       | High: 38 823<br><br>Moderate: 10 862<br><br>Low: 315 |
| D2      | CKD diagnosis  | CKD: 128<br><br>No CKD: 72                           |
| D3      | Early CKD flag | 0: 12 727<br><br>1: 7 465                            |

## Our Judgment and Modifications

After inspecting the source data, reviewing both LLM outputs, and evaluating their critiques, we combined ChatGPT's stronger data integrity checks with DeepSeek's greater attribute coverage, patient-month duplicate check, and range validation.

1. Integration method

Both LLMs proposed vertical concatenation. It was retained. As the files have no established shared patient keys, joining on IDs could generate incorrect matches. This discrepancy was flagged during Phase I. We decided to keep source specific patient IDs and unique observation IDs.

2. D2 metadata

DeepSeek retained a broader union whereas ChatGPT restricted the core. We decided to preserve every original attribute in separate source archives and have a harmonized representation of candidate (common and optional) attributes. We left the feature selection to the next stage, but the extra columns are not necessarily usable predictors.

3. Numerical intervals

Deepseek kepts mixed values but coerced them temporarily for exact value range checks. Chatgpt stored raw strings, bounds, and types. We decided to keep the raw interval and explicit boundaries and types. We chose not to invent midpoints, especially for open categories. In this case, Flag did not recognise representations and shared boundary ambiguity instead of silently changing them.

4. Diastolic BP

Although DeepSeek blended D2 categories with actual blood pressure readings, ChatGPT maintained their separation. We will preserve the distinction between continuous blood pressure and D2 category fields to prevent converting valid categorical zeros into missing values.

5. BUN, albumin, cardiac disease, swelling, eGFR

DeepSeek assumed similar medical labels across datasets meant the exact same thing, while ChatGPT excluded uncertain variables or treated grf as a possible eGFR. To avoid unverified unit conversions or false assumptions, we decided to keep D1 blood urea, D2 bu, D3 BUN, D1/D2 albumin, heart disease/CAD/CVD, swelling/pedal edema, and D2 grf separate, while tentatively treating D1/D3 eGFR as a shared concept until we verify its documentation.

6. Sex and gender

DeepSeek’s M/F mapping dropped the "Other" category, and ChatGPT removed both fields completely. We decided to keep the original D1 gender and D3 sex fields separate so we preserve every recorded category without assuming the two terms mean the same thing.

7. Binary predictors

Although both models standardized categories, DeepSeek’s loose mapping risked quietly turning valid values into missing data. Instead, we decided to use strict, reversible 0/1 standardization that keeps the original codes and flags an error if unexpected categories appear.

8. Missingness and range checks

DeepSeek’s range checks ignored interval values, while ChatGPT accounted for exact numbers missing due to intervals. We decided to separate true missing data, fields that don't apply to a dataset, available intervals, and unrecognized entries—using interval-aware checks that flag questionable values without deleting them, along with dataset-by-dataset summaries to spot mismatches.

9. Targets

Both models kept target labels separate, so we decided to continue to keep risk ordinal, diagnosis binary, and early flag binary distinct while adding a target-type field and reversible D2 diagnosis encoding. We will also exclude target-derived risk scores, IDs, source flags, and outcome columns from our default predictors.

10. Longitudinal data

Combining DeepSeek’s duplicate patient-month checks with ChatGPT’s focus on keeping visit details, we will keep D3 visit dates, months, original split labels, and patient IDs. We will also report repeated visits and use grouped splitting during modeling so we don't accidentally guess a test set from Train labels.

11. Reproducibility

Building on ChatGPT’s stronger checks and exports, we decided to go forward with adding clear schema and mapping guides, raw archives for all datasets, task-specific data views, before-and-after metrics, and round-trip verification of the final exported CSV.

## Measure Effects

| Check                                                    | DeepSeek | ChatGPT                         | Final run | Effect                                     |
| -------------------------------------------------------- | -------- | ------------------------------- | --------- | ------------------------------------------ |
| Integrated rows                                          | 70 394   | 70 392                          | 70 392    | Removed exactly 2 invalid rows             |
| Integrated rows                                          | 70 394   | 70 392                          | 70 392    | Removed 2 metadata rows                    |
| Valid observations retained                              | 70 392   | 70 392                          | 70 392    | No valid data loss                         |
| Integrated columns                                       | 22       | 45                              | 112       | More information preserved                 |
| D2 categories in numerical BP                            | 200      | 0                               | 0         | Correct seperation                         |
| D2 BP categories in dedicated field                      | 0        | 200                             | 200       | All 200 categories are preserved correctly |
| Missing diabetes values                                  | 2        | 0                               | 0         | Metadata missingness removed               |
| Missing hypertension values                              | 2        | 0                               | 0         | Metadata missingness removed               |
| D2 grf preserved                                         | 0        | 200                             | 200       | Restored 200 raw entries                   |
| D2 bounded / open-ended intervals explicitly represented | 0 / 0    | 733 / 466                       | 733 / 466 | Bounds preserved                           |
| D2 potassium entries assessed by interval checks         | 0        | 0                               | 200       | Complete interval screening                |
| D1 gender values lost by M/F mapping                     | 16 685   | Not applicable (field excluded) | 0         | Prevented loss of 16 685 original values   |
| Unique observation IDs                                   | None     | 70 392                          | 70 392    | Full traceability                          |

| ID    | Input rows | Valid rows retained | Share of integrated observations | Retention |
| ----- | ---------- | ------------------- | -------------------------------- | --------- |
| D1    | 50 000     | 50 000              | 71%                              | 100%      |
| D2    | 202        | 202                 | 0.3%                             | 100%      |
| D3    | 20 192     | 20 192              | 28.7%                            | 100%      |
| Total | 70 394     | 70 392              | 100%                             | 100%      |

The final execution introduced no new missing raw measurement values. For example, D1 had

originally 1099 missing age and 1780 missing hemoglobin values, while D2 had 200 intervals for each attribute.

## Conclusion

Using both LLMs improved data integrity, information preservation, and validation. The final implementation combined their complementary strengths while rejecting unsupported assumptions. All 70392 valid observations were retained, but only 200 have explicit CKD diagnosis labels. Classification improvement can be assessed during modeling.

It is important to note that the DeepSeek version used is a free one which did not support multiple files submissions, hence why it mentioned lacking access to D1 and D2.
