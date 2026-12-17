# Data Discovery Recommendations (Scope-Limited)

## 1. Dataset Inventory & Provenance Documentation
- Record source, acquisition date, and license for each of the three datasets.
- Note that UCI (400×25) and BD-KDD (988×26) share a compatible clinical feature schema (24 common features + class), while Kaggle CKD (1659×54) is a distinct feature system — document this as a schema-divergence finding, not a merge candidate.
- Flag patientid and doctorincharge in Kaggle as non-informative / leakage-risk identifiers during discovery (do not use as features).
- Flag sl. no. in BD-KDD as a row index — drop before any analysis.

## 2. Target Column Audit
- UCI: class contains string labels (ckd / notckd) → map to binary with ckd = positive (1).
- BD-KDD: class already encoded 0/1 → verify which value corresponds to kidney disease (class balance 481 vs 507 suggests near-balanced; confirm mapping).
- Kaggle: diagnosis is 0/1 → confirm which value = CKD; observed distribution (~1524 positive / ~135 negative) indicates severe class imbalance (~91.9% positive).
- Standardize the target name to ckd_diagnosis across all working copies, with ckd as the positive class label.

## 3. Class Distribution & Imbalance Assessment
- Compute and report positive-class prevalence per dataset:
    - UCI: ~62.5% ckd (mild imbalance)
    - BD-KDD: ~51.3% kidney disease (near-balanced)
    - Kaggle: ~91.9% CKD (severe imbalance)
- Document that Kaggle requires imbalance-aware evaluation (recall, F1, ROC-AUC) and resampling (SMOTE/oversampling) — but only note this as a discovery finding; do not implement yet.
- Check for duplicate rows and duplicate patientid values in Kaggle.

## 4. Feature Schema Alignment & Overlap Analysis
- Build a column-by-column mapping table for UCI ↔ BD-KDD:
- Confirm 24 shared features match in name and semantics.
- Note naming differences to resolve later: UCI wc/rc vs BD-KDD wbcc/rbcc (verify exact column names in your copies).
- For Kaggle, identify partial semantic overlaps only (e.g., serumcreatinine ≈ sc, bunlevels ≈ bu, hemoglobinlevels ≈ hemo, systolicbp/diastolicbp ≈ bp) — document that these are not name- or scale-identical and cannot be concatenated without harmonization.
- Explicitly conclude: UCI + BD-KDD are merge-compatible; Kaggle is not directly mergeable with them.

## 5. Data Types & Value Domains
For each dataset, list per-column dtype and observed value ranges:
- Numerical: age, bp, bgr, bu, sc, sod, pot, hemo, pcv, wbcc, rbcc (UCI/BD-KDD); Kaggle continuous features (bmi, gfr, acr, cholesterol panel, etc.).
- Categorical/binary: rbc, pc, pcc, ba, htn, dm, cad, appet, pe, ane (UCI/BD-KDD); Kaggle categoricals (gender, ethnicity, smoking, dietquality, etc.).
- Ordinal: sg, al, su (UCI/BD-KDD) — note ordinal encoding implications.
- Check for inconsistent category spellings (e.g., ckd/CKD, yes/no/1/0) and mixed-type columns.

## 6. Missingness Profile
- Compute missing count and percentage per column for each dataset.
- Identify columns with high missingness (>30–50%) as discovery flags — do not impute yet.
- Check whether missingness is informative (e.g., missing sc correlated with class) — note as a hypothesis.
- Document that UCI and BD-KDD both contain missing values; Kaggle's missingness pattern must be profiled separately.

## 7. Outlier & Range Sanity Checks
- Flag physiologically implausible values (e.g., age < 0 or > 120, bp = 0, hemo out of range, gfr negative) as data-quality findings.
- Report min/max/quantiles per numerical column to establish expected domains.
- Note any zero-variance or near-constant columns (candidates for removal — discovery only).

## 8. Correlation & Redundancy Screening
- Compute correlation matrices within each dataset (numerical features) to flag highly correlated pairs (e.g., pcv vs hemo, sc vs bu) as redundancy candidates.
- For Kaggle, check the cholesterol panel and electrolyte panel for collinearity.
- Note potential target leakage candidates in Kaggle (e.g., gfr, acr, proteininurine are diagnostic-adjacent) — flag for later scrutiny, do not drop yet.

## 9. Distribution Shift / Comparability Notes
- Compare feature distributions between UCI and BD-KDD for shared columns (mean/std/quantiles) to assess whether they are drawn from similar populations — informs whether merging is statistically sound.
- Document that Kaggle's feature set (lifestyle, socioeconomic, medication, environmental) represents a different data-generating process; any cross-dataset use would be transfer, not pooling.

## 10. Discovery Deliverables Checklist
- Dataset summary table (shape, target, class balance, missing %, dtype counts).
- Column mapping table (UCI ↔ BD-KDD; Kaggle overlap notes).
- Missingness heatmap/table.
- Value-range / outlier report.
- Correlation heatmaps per dataset.
- Explicit "mergeable vs non-mergeable" conclusion with justification.
- List of columns flagged for later action (drop, encode, impute, leakage-review) — flagged only, not acted on.
