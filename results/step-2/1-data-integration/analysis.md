# Data Integration - LLM Evaluation and Final Implementation

## Objective

The purpose of this stage is to integrate three Chronic Kidney Disease (CKD) datasets into a consistent, traceable dataset for binary classification. We want to keep valid observations, harmonize comparable attributes and targets, and prepare the data for the next pipeline stages.

| ID  | Original Dataset               | Raw CSV Dimensions |
| --- | ------------------------------ | ------------------ |
| D1  | UCI_Chronic_Kidney_Disease.csv | 400 × 25           |
| D2  | BD-KDD Dataset.csv             | 988 × 26           |
| D3  | Chronic_Kidney_Dsease_data.csv | 1,659 × 54         |

| LLM      | Model Identification (as recorded in project template) |
| -------- | ------------------------------------------------------ |
| DeepSeek | DeepSeek-V3 (deepseek-chat)                            |
| ChatGPT  | OpenAI GPT-6.2                                         |

## LLM Recommendations

We used ann already working integration as a starting point for a validation and refinement. Both LLMs received the same initial prompt which requests an assessment of attribute compatibility, measurement and target harmonization, duplicate detection, and potential data leakage.

The workflow consisted of three interactions:

1. Asking for independent recommendations and revised integration code.
2. Executing each proposed implementation, returning the measured results to the corresponding LLM, and requesting an analysis and corrections.
3. Giving each LLM with the other's proposed code and requesting a comparison of their methods.

See the accompanying prompts and responses.

Both LLMs supported vertical concatenation, the same six common numerical attributes, conversion of Kaggle's BUN to blood urea, binary target mapping, and preservation of source information.

ChatGPT proposed more extensive validation, including exact and rounded duplicate screening, conflicting-label checks, measurement-quality flags and separation of predictors from metadata.

DeepSeek proposed clearer target assumptions, missing-value analysis by source and target, distribution comparisons and source-aware evaluation. One of its responses also recommended distance-based duplicate screening and a modeling-readiness warning. Those were suggested refinements, not results of the executed initial DeepSeek implementation.

## Validation

We compared the proposed implementations and recorded Colab outputs with the original CSV files.

- **Attribute compatibility:** All six selected attributes were successfully harmonized. However, differences in their distributions, especially serum creatinine and blood urea, showed that exact same column names don't establish equivalent populations or measurement methods.
- **Targets:** Both implementations kept the original class counts.
- **Duplicates:** Both LLM's implementations found no exact profile matches. However, both noted that this does not rule out shared patients, especially among incomplete records.
- **Missing values and measurement quality:** Missing predictor values originated from UCI and were preserved. DeepSeek's results showed that missingness differs by target class. ChatGPT also flagged several unusual UCI measurements for review, but their presence does not confirm recording errors.
- **Source differences:** Kaggle contributes the most records and has approximately 92% positive labels. Both LLMs identified class imbalance and source-related bias as limitations. The data alone doesn't establish that Kaggle is synthetic or that BD-KDD represents a particular disease stage.

## Our Judgment and Modifications

After comparing both approaches, we selected the recommendations that support reliable integration while keeping the implementation simple.

1. **Integration method and attributes**

   We retained vertical concatenation and the six shared numerical attributes: age, serum creatinine, blood urea, sodium, potassium and hemoglobin. Other attributes were excluded because their definitions or availability differ across sources. Joining records by unrelated patient identifiers would create matches that we can't justify.

2. **Measurement harmonization**

   We retained blood urea as the common representation and multiplied Kaggle's BUN values by 2.14. This preserves the original UCI and BD-KDD measurements under the working unit assumptions. The final code exports the applied column mappings and conversion.

3. **Target harmonization**

   We kept strict binary encoding and documented the BD-KDD assumption through the label_scope column. We decided to preserve all three datasets for the academic experiment without claiming that their diagnostic criteria are identical.

4. **Duplicate detection**

   We adopted ChatGPT’s exact and rounded pairwise screening of complete profiles. Our final code stops for review if rounded cross-source matches are found and marks repeated or conflicting exact signatures as ineligible. We rejected DeepSeek’s distance method because its threshold is heuristic and mean-filling can distort similarity. No matching profile is proof of patient identity.

5. **Missing values and unusual measurements**

   We kept source measurements and missingness during integration. Although both LLMs highlighted unusual values, we did not add unvalidated exclusion thresholds or modify measurements. The screening findings inform the preparation stage, where cleaning decisions and their effects can be evaluated.

6. **Traceability and leakage prevention**

   We kept source labels, normalized original targets, label scope and unique source-specific row identifiers. We also checks existing source IDs for uniqueness when available and use an explicit predictor list rather than exporting a separate modeling-only CSV. Metadata and outcomes are excluded from predictors.

7. **Source-aware evaluation**

   Following both LLMs’ concerns about imbalance, the final code stratifies fixed train/test partitions and cross-validation folds by source and target. We did not adopt DeepSeek’s 20-percentage-point readiness gate because it lacks experimerntal support. Stratification keeps representation and allows source-specific evaluation but cannot establish generalization to unseen sources.

## Measure Effects

Results from the recorded LLM runs and the final script rerun:

| Check                       | DeepSeek                      | ChatGPT | Final run |
| --------------------------- | ----------------------------- | ------- | --------- |
| Observations retained       | 3047                          | 3047    | 3047      |
| Common numerical predictors | 6                             | 6       | 6         |
| Missing predictor values    | 272                           | 272     | 272       |
| Exact matching profiles     | 0                             | 0       | 0         |
| Rounded matching profiles   | Not evaluated in recorded run | 0       | 0         |
| Rows excluded               | 0                             | 0       | 0         |

The final export contains 3047 observations and 13 columns, including eligibility and traceability metadata. All 272 missing predictor values were preserved, and the harmonized predictor values matched the source measurements after the specified conversion. The positive and negative class counts remained unchanged.

These changes improve validation coverage, traceability and control over potential duplicate-related leakage without losing observations.

## Conclusion

Using both LLMs helped identify complementary validation methods and limitations. The final implementation keeps the shared integration strategy, strengthens overlap and eligibility checks, and includes source-aware evaluation while rejecting unsupported automatic corrections and complexity. The dataset is really suitable for our classification objective, but its label compatibility, provenance, and source imbalance remain limitations.
