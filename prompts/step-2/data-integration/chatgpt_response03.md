# **Comparative Evaluation – DeepSeek vs. ChatGPT**

## **Stage 1: Data Integration – Chronic Kidney Disease Prediction**

This evaluation compares the recommendations, implementations and actual Google Colab execution results of both LLMs. The comparison focuses on data integrity, attribute compatibility, information preservation, methodological validity and suitability for the intended CKD classification task.

- **LLM 1:** DeepSeek (exact model version to be documented).
- **LLM 2:** OpenAI ChatGPT (GPT-6.2).

Both implementations successfully executed and produced an integrated dataset. However, successful execution does not necessarily establish that the integration is methodologically correct.

DeepSeek's approach has the advantage of retaining a broader selection of potentially useful clinical attributes and producing a simpler schema. ChatGPT's approach provides stronger validation, better separation of incompatible measurements and more explicit preservation of numerical uncertainty. Nevertheless, neither implementation fully resolves the incompatibility between the three prediction targets.

# **1. Comparison of actual execution results**

| Evaluation criterion                        | DeepSeek                     | ChatGPT                      |
| ------------------------------------------- | ---------------------------- | ---------------------------- |
| Original CSV rows                           | 70,394                       | 70,394                       |
| Valid observation records                   | 70,392                       | 70,392                       |
| Integrated rows                             | 70,394                       | 70,392                       |
| Metadata rows incorrectly retained          | 2                            | 0                            |
| Valid observation retention                 | 100%                         | 100%                         |
| Integrated columns                          | 22                           | 45                           |
| Clinical predictor concepts represented     | 15                           | 9                            |
| Separate prediction targets                 | 3                            | 3                            |
| Unique observation IDs generated            | No                           | 70,392                       |
| Numerical interval strings retained         | Yes, for selected attributes | Yes, for selected attributes |
| Explicit numerical interval boundaries      | No                           | Yes                          |
| Artificial midpoint measurements introduced | 0                            | 0                            |
| D2 eGFR information retained                | No                           | Yes                          |
| Blood pressure representations separated    | No, not consistently         | Yes                          |
| Row-count assertion                         | Passed                       | Passed                       |
| Formal validation checks passed             | 1 assertion                  | 12 checks                    |
| Classification F1-score                     | Not measured                 | Not measured                 |

ChatGPT's measured results are confirmed by the previous Colab execution report.&#x20;

Pasted text(2).txt

An important distinction is that DeepSeek also performed descriptive validation through missing-value reports, range checks, target distributions and duplicate detection. However, these were primarily diagnostic outputs rather than assertions that guaranteed data preservation.

The number of columns and validation checks alone should not determine which approach is better. Their relevance and correctness are more important.

# **2. Integration strategy and record preservation**

## **2.1. Vertical concatenation**

**DeepSeek's recommendation:** Construct a standardized DataFrame for each dataset and concatenate them vertically using `pd.concat()`.

**ChatGPT's recommendation:** Rename corresponding attributes, construct a standardized schema, preserve source-specific identifiers and concatenate the datasets vertically.

Both approaches correctly recognize that the datasets cannot reliably be joined using patient identifiers because there is no established relationship between patients across sources.

| Criterion                           | DeepSeek               | ChatGPT                |
| ----------------------------------- | ---------------------- | ---------------------- |
| Integration method                  | Vertical concatenation | Vertical concatenation |
| Source identification               | Preserved              | Preserved              |
| Original patient identifiers        | Preserved              | Preserved              |
| Source-specific patient identifiers | Not generated          | Generated              |
| Unique observation identifiers      | Not generated          | Generated              |
| Visit month                         | Preserved              | Preserved              |
| Visit date                          | Excluded               | Preserved              |
| Original dataset partition          | Excluded               | Preserved              |

DeepSeek's implementation is easier to read and maintain because each source is explicitly mapped into a standardized DataFrame. ChatGPT's implementation is more elaborate but provides stronger provenance and traceability.

**Decision: Retain both approaches' vertical concatenation strategy.** Combine DeepSeek's readable per-source mapping with ChatGPT's source-specific patient and observation identifiers.

## **2.2. Incorrect retention of metadata rows**

This is a confirmed implementation error in DeepSeek's approach.

DeepSeek integrated rows

# **70,394**

Includes 2 metadata rows

ChatGPT integrated rows

# **70,392**

Valid observations only

The first two rows of D2 contain metadata rather than clinical observations:

- The first row contains the word `discrete` across all columns.
- The second row contains metadata indicators such as `class` and `meta`.

DeepSeek retained these rows because its implementation did not inspect their contents before integration.

Its row-count assertion nevertheless passed:

```
assert len(unified) == len(bang_core) + len(v2_core) + len(risk_core)
```

This assertion verifies that concatenation did not lose or gain rows. It does not verify that the original rows represent valid observations.

ChatGPT explicitly identified and removed the two metadata rows before integration.

### **Recommended modification**

Remove the metadata rows after verifying their contents, rather than automatically removing the first two rows of every dataset.

```
assert v2.iloc[0].eq("discrete").all()assert v2.iloc[1]["affected"] == "class"assert v2.iloc[1]["age"] == "meta"v2 = v2.iloc[2:].reset_index(drop=True)
```

### **How to measure the effect**

| Metric                                   | DeepSeek actual | Expected after correction |
| ---------------------------------------- | --------------- | ------------------------- |
| Total integrated rows                    | 70,394          | 70,392                    |
| Valid D2 observations                    | 200             | 200                       |
| Invalid metadata observations            | 2               | 0                         |
| D2 observations without diagnosis labels | 2               | 0                         |
| Valid observation retention              | 100%            | 100%                      |

The correction removes invalid observations without sacrificing patient information.

**Decision: Reject DeepSeek's original metadata handling and retain ChatGPT's verified metadata removal.**

# **3. Attribute selection and compatibility**

This is one of the most important differences between the two approaches.

DeepSeek prioritizes a broader union of potentially related clinical attributes, while ChatGPT prioritizes clinical concepts that have candidate mappings across all three datasets.

## **3.1. Comparison of retained clinical concepts**

| Clinical concept           | DeepSeek           | ChatGPT  | Compatibility assessment                 |
| -------------------------- | ------------------ | -------- | ---------------------------------------- |
| Age                        | Retained           | Retained | Different representations                |
| Diastolic blood pressure   | Retained           | Retained | D2 categorical, D1/D3 numerical          |
| Serum creatinine           | Retained           | Retained | Units and intervals require verification |
| Hemoglobin                 | Retained           | Retained | Different representations                |
| Sodium                     | Retained           | Retained | Different representations                |
| Potassium                  | Retained           | Retained | Unusual D2 boundaries                    |
| eGFR                       | Partially retained | Retained | D2 definition requires verification      |
| Diabetes                   | Retained           | Retained | Binary coding requires verification      |
| Hypertension               | Retained           | Retained | Binary coding requires verification      |
| Sex/gender                 | Retained           | Excluded | D1 and D3 only                           |
| Systolic blood pressure    | Retained           | Excluded | D1 and D3 only                           |
| BUN/blood urea             | Retained           | Excluded | Potentially different quantities         |
| RBC count                  | Retained           | Excluded | D2 and D3 only                           |
| Cardiovascular disease/CAD | Retained           | Excluded | Different clinical definitions           |
| Pedal edema/swelling       | Retained           | Excluded | Different clinical definitions           |

DeepSeek represents 15 candidate clinical concepts, with blood pressure duplicated across `bp` and `diastolic_bp`. ChatGPT represents nine concepts using multiple columns to preserve their original measurement formats.

Neither number should be interpreted as the number of independently usable model features.

## **3.2. DeepSeek's strength: broader attribute coverage**

DeepSeek correctly recognizes that attributes do not necessarily need to appear in all three datasets to be worth preserving.

For example:

- Systolic blood pressure is available in D1 and D3.
- Sex or gender information is available in D1 and D3.
- RBC count is available in D2 and D3.

Restricting integration to attributes shared across all three sources can unnecessarily discard potentially predictive information.

This is a weakness of ChatGPT's original recommendation. The common-core strategy is conservative, but it may be overly restrictive when the final classification task will use only one dataset or a subset of the sources.

For example, if D2 is ultimately selected for binary CKD diagnosis classification, excluding its original albumin, specific gravity, blood glucose and other source-specific attributes during integration could unnecessarily restrict later feature selection.

**Integration should preserve potentially useful information. Feature selection should determine later whether that information improves classification.**

## **3.3. DeepSeek's weakness: merging attributes without establishing semantic equivalence**

Several mappings in DeepSeek's implementation are questionable.

### **BUN versus blood urea**

DeepSeek combines:

```
"bun": bang["BUN"]"bun": v2["bu"]"bun": risk["Blood_Urea"]
```

Blood urea nitrogen (BUN) and total blood urea are related measurements, but they are not necessarily expressed using the same numerical scale.

If total urea and BUN are both expressed in mg/dL, their approximate relationship is:

\\[ \text{BUN}=\frac{\text{Urea}}{2.14} \\]

This conversion should not be applied unless the original measurement definitions and units are confirmed.

DeepSeek's range validation reported:

```
bun: min=4.674 max=90.000 out_of_range=0
```

However, plausible numerical ranges do not establish measurement equivalence.

**Decision:** Preserve BUN and blood urea separately until their definitions and units are verified. ChatGPT's decision not to merge these attributes was more conservative and better supported by the available evidence.

### **Coronary artery disease versus cardiovascular disease**

DeepSeek maps:

```
"cad": bang["Cardiovascular_Disease"]"cad": v2["cad"]"cad": risk["Heart_Disease"]
```

These terms do not necessarily represent the same clinical condition.

Conceptual clinical relationship; not a verified definition of the source dataset columns.

Coronary artery disease is a specific condition within a broader category of cardiovascular diseases.

A patient with cardiovascular disease does not necessarily have coronary artery disease. Mapping all three variables into `cad` could therefore create incorrect clinical labels.

**Decision:** Reject the direct mapping. Preserve the three attributes independently unless the source documentation establishes equivalent definitions.

### **Pedal edema versus swelling**

DeepSeek maps:

```
"pedal_edema": bang["Swelling"]"pedal_edema": v2["pe"]
```

Swelling may refer to different anatomical locations or clinical manifestations. Pedal edema specifically refers to edema involving the feet.

Without a data dictionary, these attributes cannot safely be assumed equivalent.

**Decision:** Preserve them separately until compatibility is verified.

### **Sex versus gender**

DeepSeek maps both source attributes into a common `sex` column and retains only male and female categories.

```
.map({"male": "M", "female": "F"})
```

However, D1 contains an `Other` gender category, as demonstrated in the original dataset preview.&#x20;

Pasted text(2).txt

DeepSeek's mapping converts this category into a missing value.

The resulting dataset contains 16,887 missing values in `sex`. Of these, 202 are structurally missing because D2 does not contain the attribute. The remaining 16,685 require investigation against the original categories and missing-value counts.

The output alone does not establish exactly how many of those values were originally missing versus introduced by the mapping.

**Decision:** Modify DeepSeek's mapping to preserve all original categories. Do not assume that sex and gender are equivalent without documentation.

### **eGFR versus&#x20;**`grf`

DeepSeek assigns:

```
"egfr": np.nan
```

for every D2 observation, despite the existence of the `grf` column.

ChatGPT preserves `grf` as a candidate mapping to eGFR, including its intervals and the unrecognized value `p`.

DeepSeek's approach avoids incorrectly treating an unverified attribute as eGFR, which is a reasonable conservative concern. However, it discards potentially useful information entirely.

ChatGPT's approach preserves the information, but the standardized name `egfr` could imply that clinical equivalence has already been established.

**Decision:** Improve both approaches by preserving D2's original `grf` information while marking its equivalence to eGFR as unverified.

## **3.4. Recommended attribute compatibility framework**

Neither original implementation formally distinguishes between different levels of semantic compatibility.

A stronger integration procedure would maintain a mapping registry.

| Attribute mapping         | Compatibility status        | Recommended action                          |
| ------------------------- | --------------------------- | ------------------------------------------- |
| Diabetes / dm             | Candidate equivalent        | Standardize after coding verification       |
| Hypertension / htn        | Candidate equivalent        | Standardize after coding verification       |
| Age                       | Representation mismatch     | Preserve exact values and intervals         |
| Hemoglobin / hemo         | Representation mismatch     | Preserve exact values and intervals         |
| Diastolic BP              | Representation mismatch     | Separate numerical and categorical values   |
| BUN / blood urea          | Unit or definition mismatch | Keep separate pending verification          |
| CAD / heart disease / CVD | Semantic mismatch           | Keep separate                               |
| Pedal edema / swelling    | Semantic mismatch           | Keep separate                               |
| Sex / gender              | Unverified equivalence      | Preserve original attributes and categories |
| eGFR / grf                | Unverified equivalence      | Preserve with compatibility flag            |
| Systolic BP               | Partially shared            | Retain as optional attribute                |
| RBC count                 | Partially shared            | Retain with representation information      |

### **How to measure the effect**

The modified integration should report the number of original attributes retained, the number of verified mappings, the number of unresolved mappings, the number of categories lost during recoding and the number of potentially incompatible attributes merged.

These metrics have not yet been calculated for a combined implementation.

# **4. Numerical intervals and measurement representations**

## **4.1. Comparison of the two approaches**

Both LLMs avoid explicitly replacing numerical intervals with midpoint measurements during integration.

However, they preserve the intervals differently.

DeepSeek places exact numerical values and interval strings into the same column:

```
"serum_creatinine": v2["sc"]
```

ChatGPT creates separate columns for exact measurements, original representations, lower boundaries, upper boundaries and representation types.

**Original source measurements**

| Source | Hemoglobin    |
| ------ | ------------- |
| D1     | 14.1          |
| D2     | `11.3 - 12.6` |
| D2     | `≥ 16.5`      |
| D3     | 13.42         |

**DeepSeek representation**

| Source | Hemoglobin    |
| ------ | ------------- |
| D1     | 14.1          |
| D2     | `11.3 - 12.6` |
| D2     | `≥ 16.5`      |
| D3     | 13.42         |

Exact measurements and interval strings coexist in one column.

**ChatGPT representation**

| Source | Exact | Lower | Upper | Type     |
| ------ | ----- | ----- | ----- | -------- |
| D1     | 14.1  | 14.1  | 14.1  | Exact    |
| D2     | —     | 11.3  | 12.6  | Interval |
| D2     | —     | 16.5  | —     | At least |
| D3     | 13.42 | 13.42 | 13.42 | Exact    |

The original interval strings are also retained in separate raw columns.

### **DeepSeek's strengths**

DeepSeek's representation is compact and preserves the original strings for the numerical attributes it retains. It does not invent numerical measurements or assume that an interval midpoint represents the patient's actual measurement.

This makes it reasonable as a raw intermediate representation.

### **DeepSeek's weaknesses**

Mixing numerical measurements and interval strings creates heterogeneous columns that cannot directly be used as numerical model inputs.

More importantly, its validation procedure does not adequately account for these mixed representations.

### **ChatGPT's strengths**

ChatGPT explicitly distinguishes exact measurements from interval measurements and preserves the available boundaries without introducing artificial precision.

Its actual execution retained:

- 733 bounded intervals.
- 466 open-ended intervals.
- One unrecognized measurement representation.
- Zero artificial midpoint measurements.

### **ChatGPT's weaknesses**

The representation substantially increases the number of columns and introduces null values in fields where exact measurements or interval boundaries are unavailable.

Furthermore, storing exact values in both the lower and upper boundary columns creates redundant information. These columns should not automatically be treated as independent predictors.

The schema is more appropriate for information preservation than direct model training.

## **4.2. Critical problem with DeepSeek's numerical range validation**

DeepSeek uses the following operation:

```
s = pd.to_numeric(unified[col], errors="coerce")
```

This converts strings that cannot be interpreted as exact numerical values into `NaN`.

For example:

| Original value | After numerical coercion |
| -------------- | ------------------------ |
| `14.1`         | 14.1                     |
| `11.3 - 12.6`  | NaN                      |
| `≥ 16.5`       | NaN                      |
| `< 3.65`       | NaN                      |
| `≥ 42.59`      | NaN                      |
| `discrete`     | NaN                      |

The subsequent range validation ignores these missing values.

```
n_out = ((s < lo) | (s > hi)).sum()
```

Consequently, an attribute can report zero out-of-range values even though many original observations were not evaluated.

### **Actual example: potassium**

DeepSeek reported:

```
potassium: min=2.736 max=6.500 out_of_range=0
```

However, D2 contains the following original potassium representations:

| Interval        | Observations |
| --------------- | ------------ |
| `< 7.31`        | 197          |
| `7.31 - 11.72`  | 1            |
| `38.18 - 42.59` | 1            |
| `≥ 42.59`       | 1            |

All 200 valid D2 potassium observations are represented as intervals. None is an exact numerical measurement.

Therefore, DeepSeek's reported minimum, maximum and out-of-range count do not evaluate these D2 observations.

This does not mean that DeepSeek deleted those values from the integrated dataset. The numerical conversion was performed on a temporary Series for validation. Nevertheless, the validation output gives an incomplete impression of the data's physiological consistency.

### **Recommended modification**

Retain ChatGPT's interval representation, but incorporate DeepSeek's range-validation concept in an interval-aware manner.

The validation should distinguish:

- Exact measurements within the expected range.
- Exact measurements outside the expected range.
- Intervals entirely within the expected range.
- Intervals partially overlapping the expected range.
- Intervals entirely outside the expected range.
- Missing or unrecognized representations.

Physiological ranges should be used as investigation flags rather than automatic exclusion rules.

For example, using DeepSeek's proposed potassium range of 1.5–8:

| D2 interval     | Count | Range assessment                                |
| --------------- | ----- | ----------------------------------------------- |
| `< 7.31`        | 197   | Overlaps expected range; lower boundary unknown |
| `7.31 - 11.72`  | 1     | Partially overlaps expected range               |
| `38.18 - 42.59` | 1     | Entirely outside expected range                 |
| `≥ 42.59`       | 1     | Entirely outside expected range                 |

These assessments are derived from the reported intervals, not from a newly executed validation procedure.

They also remain conditional on the assumption that the potassium units are compatible.

### **How to measure the effect**

| Metric                                                      | DeepSeek actual | Proposed validation                             |
| ----------------------------------------------------------- | --------------- | ----------------------------------------------- |
| D2 potassium observations retained                          | 200             | Preserve 200                                    |
| D2 potassium intervals evaluated by exact-value range check | 0               | Evaluate all 200 as intervals                   |
| Reported potassium out-of-range values                      | 0               | Report exact and interval violations separately |
| Artificial numerical values introduced                      | 0               | Maintain 0                                      |

**Decision:** Retain DeepSeek's compact raw-data preservation concept and physiological range checks, but use ChatGPT's explicit interval representation for reliable validation.

# **5. Blood pressure compatibility**

DeepSeek creates both `bp` and `diastolic_bp`.

For D1 and D3, both columns contain the same numerical diastolic blood pressure measurement.

For D2, `bp` contains binary categories 0 and 1.

| Dataset | `bp`            | `diastolic_bp`       |
| ------- | --------------- | -------------------- |
| D1      | Numerical       | Same numerical value |
| D2      | Binary category | Missing              |
| D3      | Numerical       | Same numerical value |

This introduces two methodological problems:

First, `bp` combines incompatible representations. Second, the numerical blood pressure measurement is duplicated for D1 and D3.

DeepSeek's actual validation detected the incompatibility:

```
bp: min=0.000 max=128.283 out_of_range=200
```

The 200 out-of-range observations correspond to the 200 valid D2 blood pressure categories.

This is a useful finding from DeepSeek's implementation. Its range check successfully exposed a problem that would otherwise be easy to overlook.

However, the implementation did not correct the problem.

ChatGPT instead separates the representations:

| Dataset | `diastolic_bp` | `diastolic_bp_category` |
| ------- | -------------- | ----------------------- |
| D1      | Numerical      | Missing                 |
| D2      | Missing        | 0 or 1                  |
| D3      | Numerical      | Missing                 |

### **Recommended decision**

Retain ChatGPT's separation of numerical and categorical blood pressure representations, together with DeepSeek's range-validation mechanism.

Additionally, retain systolic blood pressure as an optional attribute because it is available in D1 and D3.

### **How to measure the effect**

| Metric                                                  | DeepSeek actual | Expected after modification |
| ------------------------------------------------------- | --------------- | --------------------------- |
| D2 categories incorrectly stored alongside numerical BP | 200             | 0                           |
| D2 BP categories preserved                              | 200             | 200                         |
| Duplicate numerical BP columns                          | 2               | 1                           |
| Numerical diastolic BP observations retained            | 70,192          | 70,192                      |

The expected reduction in incompatible numerical entries represents a correction to the integration schema, not an improvement in patients' physiological measurements.

# **6. Missing-value comparison**

At first glance, DeepSeek's implementation appears to introduce fewer missing values in the common numerical attributes.

However, the two approaches use different measurement representations.

### **Reported missing values in numerical columns**

DeepSeek

ChatGPT

Serum creatinine

3,483

3,682

eGFR

3,451

3,449

Hemoglobin

1,781

1,980

Age

1,099

1,299

Sodium

1

200

Potassium

1

200

Actual reported null counts. DeepSeek's columns contain interval strings, while ChatGPT's numerical columns contain exact measurements only.

| Attribute        | DeepSeek missing | ChatGPT missing | Explanation                                               |
| ---------------- | ---------------- | --------------- | --------------------------------------------------------- |
| Age              | 1,099            | 1,299           | ChatGPT separates 200 interval measurements               |
| Serum creatinine | 3,483            | 3,682           | Intervals and metadata differences                        |
| Hemoglobin       | 1,781            | 1,980           | Intervals and metadata differences                        |
| Sodium           | 1                | 200             | ChatGPT separates interval measurements                   |
| Potassium        | 1                | 200             | ChatGPT separates interval measurements                   |
| eGFR             | 3,451            | 3,449           | Both lack exact D2 values; ChatGPT preserves D2 intervals |
| Diabetes         | 2                | 0               | DeepSeek retained metadata rows                           |
| Hypertension     | 2                | 0               | DeepSeek retained metadata rows                           |

## **6.1. DeepSeek's missing-value counts underestimate unavailable numerical information**

DeepSeek's age column contains:

- Exact numerical ages from D1 and D3.
- Interval strings from D2.
- Metadata strings from D2.

Because interval strings are not null values, `isna()` does not count them as missing.

However, the intervals cannot directly be used as exact numerical ages.

The reported 1,099 missing values are therefore correct as a count of null cells, but they are not a complete measure of numerical feature availability.

ChatGPT's implementation reports 1,299 missing exact ages while preserving the 200 original D2 interval representations separately.

Neither implementation should be evaluated exclusively using the number of null cells.

## **6.2. DeepSeek's binary conversion can silently introduce missing values**

DeepSeek's binary conversion function contains:

```
return s.astype(str).str.strip().str.lower().map(    {"yes": 1, "no": 0, "true": 1, "false": 0,     "1": 1, "0": 0, "ckd": 1, "notckd": 0,     "male": 1, "female": 0})
```

Any category not present in the mapping becomes `NaN` without producing an error.

Additionally, numerical columns are returned without verifying that they contain only valid binary categories.

The two missing diabetes and hypertension values in DeepSeek's actual output are explained by the retained metadata rows. There is no evidence of additional lost valid diabetes or hypertension categories in this execution.

Nevertheless, the function is vulnerable to silent conversion errors in other datasets.

ChatGPT's implementation explicitly checks for unexpected categories before conversion.

A stronger implementation would use attribute-specific mapping dictionaries rather than one generic dictionary that combines disease status, Boolean values and sex categories.

## **6.3. Recommended missing-value reporting**

Both approaches should report missingness using the following categories.

| Missingness category          | Example                  | Recommended handling          |
| ----------------------------- | ------------------------ | ----------------------------- |
| Original missing measurement  | Missing D1 age           | Address during data cleaning  |
| Structural missingness        | D2 does not provide sex  | Preserve as unavailable       |
| Unavailable exact measurement | D2 age interval          | Preserve interval             |
| Unknown interval boundary     | `≥ 74`                   | Preserve known lower boundary |
| Unrecognized representation   | D2 eGFR `p`              | Flag for investigation        |
| Mapping-induced missingness   | `Other` mapped to NaN    | Prevent category loss         |
| Missing target due to source  | D1 lacks diagnosis label | Do not impute                 |

**Decision:** Retain ChatGPT's representation-aware missingness analysis and modify DeepSeek's descriptive missing-value reporting to distinguish these categories.

# **7. Target variable compatibility**

This is the most important methodological issue for the intended classification task.

Both LLMs correctly preserve the three prediction targets independently.

| Dataset | Original target   | Actual distribution                      |
| ------- | ----------------- | ---------------------------------------- |
| D1      | CKD risk category | High: 38,823; Moderate: 10,862; Low: 315 |
| D2      | CKD diagnosis     | CKD: 128; Not CKD: 72                    |
| D3      | Early CKD flag    | Flag 0: 12,727; Flag 1: 7,465            |

Both implementations preserve these valid target distributions.

DeepSeek converts the D2 diagnosis into binary values:

```
{"ckd": 1, "notckd": 0}
```

ChatGPT retains the original diagnosis strings.

Both representations are reasonable because the mapping is reversible and does not change the underlying classes.

DeepSeek's binary representation is more convenient for binary classification. ChatGPT's original representation provides greater transparency during integration.

### **Recommended decision**

Preserve the original target and, where necessary, generate an explicitly documented numerical encoding during data preparation.

Do not merge the three targets without evidence that they represent the same prediction objective.

## **7.1. Contribution of each dataset to classification**

### **Available labeled observations by prediction objective**

**D1 – CKD risk**

50,000

71.03% of valid integrated observations

**D3 – Early CKD flag**

20,192

28.69% of valid integrated observations

**D2 – CKD diagnosis**

200

0.28% of valid integrated observations

The integrated dataset contains 70,392 valid observations, but only 200 observations explicitly contain CKD versus non-CKD diagnosis labels.

This distinction affects the interpretation of the integration results.

| Intended classification task  | D1                            | D2                            | D3                            |
| ----------------------------- | ----------------------------- | ----------------------------- | ----------------------------- |
| CKD risk classification       | Direct contribution           | Not established               | Not established               |
| CKD diagnosis classification  | Not established               | Direct contribution           | Not established               |
| Early CKD flag classification | Not established               | Not established               | Direct contribution           |
| Unified CKD classification    | Requires target harmonization | Requires target harmonization | Requires target harmonization |

If the project specifically requires binary CKD diagnosis classification, the direct contribution of the three datasets is currently:

- D1: 0 explicitly labeled diagnosis observations.
- D2: 200 explicitly labeled diagnosis observations.
- D3: 0 explicitly labeled diagnosis observations.

D1 and D3 may still provide useful information for auxiliary tasks, external validation or other learning strategies, but their suitability for those purposes has not been established.

**Neither DeepSeek nor ChatGPT has demonstrated that integrating all three datasets increases the number of usable observations for the same supervised classification task.**

## **7.2. Potential improvement neither approach fully considered**

The prediction objective should be established before deciding on the final integrated modeling dataset.

Three possible strategies are available.

| Strategy                                       | Advantage                             | Limitation                                          |
| ---------------------------------------------- | ------------------------------------- | --------------------------------------------------- |
| Use D2 for CKD diagnosis                       | Explicit binary diagnosis labels      | Only 200 observations                               |
| Use D3 for early CKD flag prediction           | 20,192 labeled observations           | Different prediction objective and repeated visits  |
| Harmonize targets using verified documentation | Potentially enables combined learning | Requires evidence of compatible outcome definitions |

A more advanced multi-task learning approach could also preserve separate outcomes while learning from multiple datasets. However, that would introduce additional modeling complexity and would require separate validation.

It is not necessary to implement such a method during Stage 1.

### **How to measure the effect**

Any proposed target harmonization should be evaluated using documented target definitions, the number of legitimately harmonized labels, the number of unresolved labels, class distributions and eventual classification performance under comparable evaluation conditions.

A larger number of labeled observations is not an improvement if those labels are clinically incorrect.

# **8. Patient identifiers and longitudinal observations**

DeepSeek includes a useful validation check that ChatGPT's original implementation did not explicitly perform:

```
dups = b.duplicated(    subset=["patient_id", "visit_month"]).sum()
```

The actual result was:

```
Bangladesh duplicate (patient_id, visit_month) rows: 0
```

This confirms that no duplicate patient-month combinations were detected.

This is a genuine strength of DeepSeek's implementation and should be retained.

However, the absence of duplicate patient-month combinations does not establish that all longitudinal relationships are internally consistent.

ChatGPT preserves more longitudinal information:

| Information                   | DeepSeek | ChatGPT        |
| ----------------------------- | -------- | -------------- |
| Patient ID                    | Yes      | Yes            |
| Visit month                   | Yes      | Yes            |
| Visit date                    | No       | Yes            |
| Original data partition       | No       | Yes            |
| Unique observation ID         | No       | Yes            |
| Patient-month duplicate check | Yes      | Not explicitly |
| Source-prefixed patient ID    | No       | Yes            |

The Bangladesh dataset contains 20,192 observations and 9,592 distinct patients. Therefore, observations from the same patient may be correlated.

During subsequent model evaluation, a random observation-level split could place observations from the same patient into both training and testing sets.

This could artificially inflate performance estimates.

### **Recommended modification**

Combine DeepSeek's patient-month duplicate check with ChatGPT's provenance preservation.

Additional checks should investigate chronological ordering, consistency between visit dates and visit months, duplicate patient-date combinations, unexpected changes in patient characteristics and preservation of patient-level grouping.

### **How to measure the effect**

| Metric                                            | Actual result      |
| ------------------------------------------------- | ------------------ |
| Bangladesh observations                           | 20,192             |
| Distinct Bangladesh patients                      | 9,592              |
| Duplicate patient-month combinations              | 0                  |
| Average observations per patient                  | Approximately 2.11 |
| Patient overlap between training and testing sets | Not evaluated      |
| Longitudinal consistency violations               | Not evaluated      |

The average observations per patient is calculated from the reported observation and patient counts.

# **9. Validation methodology comparison**

DeepSeek and ChatGPT emphasize different types of validation.

| Validation procedure                  | DeepSeek                      | ChatGPT               |
| ------------------------------------- | ----------------------------- | --------------------- |
| Original dataset dimensions           | Yes                           | Yes                   |
| Column inspection                     | Yes                           | Yes                   |
| Data-type inspection                  | Yes                           | Yes                   |
| Metadata row detection                | No                            | Yes                   |
| Source contribution counts            | Yes                           | Yes                   |
| Missing-value analysis                | Yes                           | Yes                   |
| Target distributions                  | Yes                           | Yes                   |
| Physiological range checks            | Yes, incomplete for intervals | Not explicitly        |
| Duplicate patient-month check         | Yes                           | Not explicitly        |
| Original numerical value preservation | Not asserted                  | Asserted              |
| Original binary value preservation    | Not asserted                  | Asserted              |
| Original target preservation          | Descriptive                   | Asserted              |
| Interval boundary preservation        | Not evaluated                 | Asserted structurally |
| Unexpected category detection         | No                            | Yes                   |
| Unique observation ID validation      | No                            | Yes                   |
| Longitudinal metadata preservation    | Partial                       | Asserted              |

ChatGPT's validation is stronger for checking whether the integration preserves original information.

DeepSeek's validation introduces useful domain-oriented checks, particularly physiological ranges and patient-visit duplication.

However, both approaches have limitations.

ChatGPT's original 12 checks did not independently verify every parsed interval boundary against its original string, every D2 blood pressure category row by row, or every original D1 risk score. Additional checks were subsequently proposed but have not yet been executed.

ChatGPT also produced a pandas concatenation compatibility warning. The warning did not prevent successful integration, but explicitly defining data types before concatenation would improve reproducibility.

DeepSeek's range checks should report how many values were actually evaluated and how many could not be interpreted numerically.

**Decision:** Combine both validation strategies rather than selecting only one.

# **10. Potential improvements beyond both original approaches**

## **10.1. Use two integrated data layers**

Neither original approach fully separates information preservation from the construction of a modeling dataset.

I recommend a two-layer architecture.

The first layer would preserve original information and document unresolved compatibility issues.

The second layer would contain only the observations and predictors appropriate for the selected classification task.

This resolves a fundamental trade-off between the two approaches: DeepSeek's broader attribute coverage and ChatGPT's conservative harmonization.

## **10.2. Preserve source-specific attributes**

Both implementations exclude attributes that may later prove useful.

For example, neither retains all of the following D2 attributes in its integrated schema:

| Attribute | Clinical information  |
| --------- | --------------------- |
| `sg`      | Specific gravity      |
| `al`      | Albumin               |
| `bgr`     | Blood glucose         |
| `su`      | Sugar                 |
| `pcv`     | Packed cell volume    |
| `ane`     | Anemia                |
| `stage`   | CKD stage information |

These attributes should be preserved in the source archive or an extended integration layer.

Preservation does not mean that all attributes should be used for classification. For example, `stage` and `affected` could contain target-related information and require leakage investigation before use as predictors.

The original source files should remain unchanged.

## **10.3. Investigate target construction and data leakage**

Neither integration establishes how the target variables were originally generated.

Potential concerns include:

| Attribute                     | Potential leakage concern                             |
| ----------------------------- | ----------------------------------------------------- |
| CKD risk score                | May determine CKD risk category                       |
| eGFR                          | May be used to construct CKD flags or diagnoses       |
| CKD stage                     | May directly reveal diagnosis status                  |
| AI health recommendation      | May be generated from risk classification             |
| Doctor consultation indicator | May depend on the risk category                       |
| Data source                   | Identifies the dataset and indirectly its target type |
| Measurement representation    | Interval formatting may identify D2                   |
| Patient ID                    | May enable patient memorization                       |

These are potential risks rather than confirmed leakage findings.

The source documentation should establish which predictors are available at the intended prediction time and whether any are directly used to generate the target.

## **10.4. Validate the exported dataset**

Both approaches primarily validate the in-memory DataFrame.

ChatGPT exports the integrated dataset as a CSV, but CSV files do not preserve pandas data types or categorical metadata automatically.

A stronger procedure would reload the exported dataset and verify that observation counts, numerical measurements, interval strings, identifiers and target distributions remain unchanged.

A schema manifest or a typed storage format such as Parquet could also improve reproducibility.

The effect can be measured by comparing the exported and reloaded datasets using row-level equality checks and data-type validation.

# **11. Final recommendations: retain, modify or reject**

| Integration decision                         | Recommendation | Preferred contribution  |
| -------------------------------------------- | -------------- | ----------------------- |
| Vertical concatenation                       | Retain         | Both                    |
| Explicit per-source mapping                  | Retain         | DeepSeek                |
| Metadata row removal                         | Retain         | ChatGPT                 |
| Broader optional attribute coverage          | Retain         | DeepSeek                |
| Restricting all integration to nine concepts | Modify         | ChatGPT                 |
| Direct BUN/blood urea mapping                | Reject         | DeepSeek                |
| Direct CAD/CVD/heart disease mapping         | Reject         | DeepSeek                |
| Direct edema/swelling mapping                | Reject         | DeepSeek                |
| Sex/gender category conversion               | Modify         | DeepSeek                |
| Exclusion of D2 `grf`                        | Reject         | DeepSeek                |
| Treating `grf` as confirmed eGFR             | Modify         | ChatGPT                 |
| Preservation of interval strings             | Retain         | Both                    |
| Explicit interval boundaries                 | Retain         | ChatGPT                 |
| Mixed numerical and categorical BP           | Reject         | DeepSeek                |
| Separate BP representations                  | Retain         | ChatGPT                 |
| Physiological range validation               | Modify         | DeepSeek                |
| Separate prediction targets                  | Retain         | Both                    |
| Binary diagnosis encoding                    | Retain         | DeepSeek                |
| Strict binary category validation            | Retain         | ChatGPT                 |
| Patient-month duplicate validation           | Retain         | DeepSeek                |
| Source-specific identifiers                  | Retain         | ChatGPT                 |
| Longitudinal metadata preservation           | Retain         | ChatGPT                 |
| Original value preservation assertions       | Retain         | ChatGPT                 |
| Representation-aware missingness             | Retain         | ChatGPT                 |
| Explicit data types before concatenation     | Add            | Subsequent improvement  |
| Two-layer integration architecture           | Add            | Combined recommendation |

# **12. How to measure the effects of the combined approach**

For your assignment, it is important to distinguish actual execution results from proposed improvements.

The following table provides a validation plan for the final implementation.

| Evaluation metric                                          | DeepSeek actual  | ChatGPT actual                        | Proposed combined objective |
| ---------------------------------------------------------- | ---------------- | ------------------------------------- | --------------------------- |
| Valid observations retained                                | 70,392           | 70,392                                | 70,392                      |
| Invalid metadata rows                                      | 2                | 0                                     | 0                           |
| Observation retention                                      | 100%             | 100%                                  | 100%                        |
| Incompatible BP categories in numerical column             | 200              | 0                                     | 0                           |
| Missing diabetes values                                    | 2                | 0                                     | 0                           |
| Missing hypertension values                                | 2                | 0                                     | 0                           |
| Artificial midpoint measurements                           | 0                | 0                                     | 0                           |
| D2 `grf` entries preserved                                 | 0                | 200                                   | 200, marked unverified      |
| Explicitly parsed bounded intervals across six concepts    | 0                | 733                                   | Preserve at least 733       |
| Explicitly parsed open-ended intervals across six concepts | 0                | 466                                   | Preserve at least 466       |
| Duplicate patient-month combinations                       | 0                | Not evaluated                         | Verify                      |
| Mapping-induced category loss                              | Not quantified   | Not applicable to excluded sex/gender | Quantify and prevent        |
| Optional clinical attributes retained                      | Broader coverage | Limited coverage                      | Increase safely             |
| Classification F1-score                                    | Not measured     | Not measured                          | Evaluate later              |

The proposed combined objectives are not actual execution results.

## **12.1. Measuring improvement relative to the classification baseline**

The structural improvements should first be validated independently of model performance.

Afterward, the project's required classification baseline should be used to evaluate whether the revised integration improves prediction.

For a fair comparison, the experiments should use the same target definition, evaluation population, training/testing split, model configuration, random seeds, evaluation metrics and patient-level grouping where applicable.

The improvement can then be calculated as:

\\[ \Delta F_1 = F\_{1,\text{modified integration}} - F\_{1,\text{baseline}} \\]

For example, the following table can be completed after running the experiments.

| Experiment                 | F1-score | Change from baseline |
| -------------------------- | -------- | -------------------- |
| Original baseline          | Pending  | —                    |
| DeepSeek integration       | Pending  | Pending              |
| ChatGPT integration        | Pending  | Pending              |
| Final combined integration | Pending  | Pending              |

If the implementations use different prediction targets or evaluation populations, their F1-scores cannot be directly interpreted as evidence that one integration method is superior.

# **13. Did using two LLMs improve the result?**

**Yes, at the level of identifying integration problems and developing a more comprehensive methodology. Classification performance improvement has not yet been demonstrated.**

The comparison revealed complementary strengths that would have been less apparent when using either LLM independently.

**DeepSeek's contributions**

Broader clinical attribute coverage

Readable per-source mapping

Physiological range validation

Patient-month duplicate detection

Convenient binary diagnosis encoding

**ChatGPT's contributions**

Verified metadata removal

Explicit interval preservation

Separation of incompatible measurements

Stronger data integrity assertions

Provenance and longitudinal metadata

The comparison also revealed weaknesses in ChatGPT's initial recommendations, particularly the restrictive common-attribute selection and the absence of explicit physiological range and patient-month duplicate checks.

Therefore, using both LLMs helped identify improvements beyond either original implementation.

The appropriate next step is to implement the combined recommendations and measure their effects, rather than simply selecting one LLM's entire implementation.

# **14. Concise comparative evaluation for your project report**

## Comparative Evaluation of DeepSeek and ChatGPT – Data Integration

### Recommendations and implementation comparison

Both DeepSeek and ChatGPT recommended vertically concatenating the three CKD datasets after standardizing corresponding attributes. Both approaches preserved the original prediction targets separately because CKD risk, CKD diagnosis and early CKD flags were not established as equivalent outcomes.

DeepSeek proposed a broader integration schema containing 22 columns, including additional clinical attributes such as systolic blood pressure, sex, BUN, RBC count and cardiovascular conditions. ChatGPT proposed a more conservative schema containing 45 columns representing nine common clinical concepts, numerical interval boundaries, original measurement representations, patient identifiers and source-specific metadata.

### Validation and measured results

Both implementations were executed in Google Colab. DeepSeek produced 70,394 rows, whereas ChatGPT produced 70,392 rows. The difference was explained by two metadata rows in Dataset 2 that DeepSeek incorrectly retained. Both approaches preserved all 70,392 valid observations.

DeepSeek's row-count assertion passed, and its duplicate patient-month validation identified no duplicate combinations in the Bangladesh dataset. However, its physiological range validation identified 200 incompatible blood pressure values because categorical blood pressure measurements were combined with numerical measurements.

DeepSeek's numerical range checks also excluded interval strings through numerical coercion. Consequently, the reported absence of out-of-range potassium measurements did not account for the original Dataset 2 potassium intervals.

ChatGPT successfully passed all 12 implemented validation checks. Its implementation preserved 733 bounded intervals, 466 open-ended intervals and one unrecognized representation without introducing artificial midpoint measurements. It also separated categorical and numerical blood pressure measurements and retained Dataset 2's original `grf` information.

### Critical assessment

DeepSeek's broader attribute coverage was useful because potentially relevant clinical attributes should not necessarily be excluded simply because they are unavailable in one dataset. However, some proposed mappings were not sufficiently justified. In particular, blood urea and BUN, coronary artery disease and broader cardiovascular disease, and swelling and pedal edema were treated as equivalent without verifying their definitions.

ChatGPT's implementation avoided these unsupported mappings and provided stronger information-preservation guarantees. Nevertheless, its restriction to nine common clinical concepts could unnecessarily exclude useful source-specific attributes. Its original validation also lacked explicit physiological range checks and patient-month duplicate detection.

Neither implementation established that the three prediction targets could be combined into a single classification objective. Although the integrated dataset contained 70,392 valid observations, only 200 explicitly contained CKD versus non-CKD diagnosis labels.

### Recommended modifications and justification

The recommended final implementation combines DeepSeek's readable per-source mapping, broader optional attribute coverage and duplicate detection with ChatGPT's metadata removal, interval preservation, strict category validation, source-specific identifiers and data integrity checks.

Potentially incompatible attributes should remain separate until their definitions and measurement units are verified. Physiological range validation should account for both exact measurements and numerical intervals. Missing-value reporting should distinguish original missing measurements, structural missingness, unavailable exact values and unrecognized representations.

A two-layer integration structure is recommended to preserve the original clinical information while allowing a task-specific modeling dataset to be constructed after the prediction objective has been established.

### Effect of using two LLMs

Using two LLMs helped identify complementary strengths and methodological weaknesses in both implementations. DeepSeek contributed broader attribute coverage and useful domain-oriented validation, while ChatGPT contributed stronger information preservation and compatibility handling.

The actual execution results established improvements in structural integration quality, including the removal of two invalid metadata rows, separation of 200 incompatible blood pressure categories and preservation of 1,199 numerical intervals across the six common discretized attributes.

However, the proposed combined implementation has not yet been executed. No improvement in classification performance or F1-score can currently be claimed. These effects must be evaluated during subsequent experiments using a consistent prediction target and evaluation methodology.

## **Final conclusion**

I recommend using ChatGPT's original implementation as the structural foundation, while incorporating DeepSeek's useful additional attributes, readable mapping structure, duplicate detection and improved physiological range validation.

This recommendation is based on the observed integration errors and preservation results, not on a preference for either LLM.

The most important priorities for the final implementation are:

1. Preserve all 70,392 valid observations without retaining metadata rows.
2. Retain optional clinical attributes without merging clinically incompatible concepts.
3. Preserve numerical intervals without introducing unsupported exact measurements.
4. Distinguish structural missingness from genuinely missing clinical information.
5. Establish a valid classification target before constructing the modeling dataset.
6. Validate the combined implementation and subsequently measure its effect on F1-score.

**Remaining limitations:** DeepSeek's exact model version, source measurement units, target definitions and dataset origins remain unverified. The proposed combined implementation has not been executed, and neither LLM has yet demonstrated an improvement in classification performance.
