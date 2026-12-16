# Data Discovery Review — "0. Setup & Data Loading & Discovery"

## Scope note

I only reviewed cells in the "0. Setup & Data Loading & Discovery" section that have outputs (cells with execution_count populated: the drive mount, hello pd and np, os.listdir, CSV file listing, the loading/preview cell, the df2 trimming cell, and the duplicate-check cell). I did not evaluate the un-executed cells in "1. Data Integration" onward. Within those executed cells, here is what is missing or wrong for a complete discovery step, and what I'd add.

### 1. Critical: the "discovery" section doesn't actually discover much
The executed cells only give you: shapes, column names, head(), and duplicate counts. That is not enough to make integration decisions. The notebook then jumps (in un-executed cells) to renaming/concatenation, but the discovery step never established the facts that justify those decisions. Minimum additions before you leave this section:

#### 1a. Missingness per column, per dataset (with dtype)
You never printed isna().sum() or isna().mean() for df1, df2, df3 in the discovery section. The df1 preview already shows NaN in Age, Height_cm, Weight_kg, Blood_Glucose, Medication_Adherence; df3 shows NaN in Alcohol. You need the full picture per dataset, because missingness patterns differ by source and will drive your imputation strategy later. Add:
```
for name, df in [("df1", df1), ("df2", df2), ("df3", df3)]:
    miss = pd.DataFrame({
        "dtype": df.dtypes,
        "n_missing": df.isna().sum(),
        "pct_missing": (df.isna().mean()*100).round(2),
        "n_unique": df.nunique(dropna=True),
    }).sort_values("pct_missing", ascending=False)
    print(f"\n=== {name} ===")
    display(miss)
```
#### 1b. Dtypes and unique-value counts (categorical vs numeric)
You print `df[col].dtype` only later (un-executed cell). In discovery you should already flag which columns are object vs numeric, because df2 is clearly all strings with range-encoded values ("1.019 - 1.021", "≥ 227.944", "< 12") — that fact is visible in the head() output but is never stated or quantified. Add `<df.dtypes.value_counts()` and, for object columns, nunique() and a few sample values. This is the evidence that justifies the midpoint-conversion step later.

#### 1c. df2 trimming verification

You trim df2.iloc[2:] and print the new shape (200, 29). But you never verify that:
- row 0 and 1 were indeed the metadata/unit rows (they are, per the preview: "discrete" / "meta"),
- no other rows in df2 are metadata/header rows (e.g., a second header, a "class" string in affected),
- the class column now contains only real labels.
Add a quick check: `df2["class"].value_counts(dropna=False)` and ``df2["age"].value_counts(dropna=False).head()`.

#### 1d. df3 structure — it's longitudinal, not cross-sectional

df3 has Patient_ID, Visit_Month, Visit_Date, Data_Type. The preview shows P00002 appearing twice (rows 1 and 2, visits at month 0 and 36). Your duplicate check (df.duplicated().sum() == 0) passes because the rows differ, but Patient_ID is not unique — this is a repeated-measures panel. The discovery section never reports:

- df3["Patient_ID"].nunique() vs len(df3) (how many patients vs visits),
- df3["Data_Type"].value_counts() (Train/Test/Val split already baked in?),
- df3["Visit_Month"].describe() (visit spacing),
- whether the target CKD_Flag_Early varies within a patient across visits.
This is essential before any concat/leakage discussion. Add it.

#### 1g. Column-name/semantics mapping is asserted, not evidenced

The executed cells list columns but never show that sc in df2 is creatinine in the same units as Serum_Creatinine in df1/df3. You only assert unit assumptions in a later markdown cell ("The likely units being used are…"). In discovery you should print describe() (or value ranges for object columns) side-by-side for the candidate shared attributes:
```
shared = {
    "age": ("Age","age","Age"),
    "creatinine": ("Serum_Creatinine","sc","Serum_Creatinine"),
    "hemoglobin": ("Hemoglobin","hemo","Hemoglobin"),
    "sodium": ("Sodium","sod","Sodium"),
    "potassium": ("Potassium","pot","Potassium"),
    "egfr": ("eGFR","grf","eGFR"),
}
for key, (c1,c2,c3) in shared.items():
    print(f"\n--- {key} ---")
    print("df1:", df1[c1].describe().to_dict() if df1[c1].dtype!='O' else df1[c1].value_counts().head().to_dict())
    print("df2:", df2[c2].value_counts().head().to_dict())  # object/ranges
    print("df3:", df3[c3].describe().to_dict() if df3[c3].dtype!='O' else df3[c3].value_counts().head().to_dict())
```
Without this, the unit-compatibility claim (mg/dL vs mmol/L for creatinine; g/dL vs g/L for hemoglobin) is unverified. Note: UCI CKD sc is in mg/dL, hemo in g/dL, sod/pot in mEq/L — matching your assumption — but you should show the numbers, not assume.

### 2. Correctness issues in the executed cells
#### 2a. Dataset numbering vs. the prompt's alphabetical-order warning

The prompt says Colab lists files alphabetically. Your os.listdir output confirms: ckd-dataset-v2.csv, chronic_kidney_disease_risk_prediction_dataset.csv, Bangladesh_CKD_Dataset.csv. But you then assign df1 = chronic_kidney... (50k), df2 = ckd-dataset-v2 (202→200), df3 = Bangladesh (20,192). That is not alphabetical order — it's a manual reassignment. That's fine and actually correct (you want the 50k as df1), but the notebook should state explicitly that df1/df2/df3 are manually bound to filenames, not to os.listdir order, so a reader doesn't assume the alphabetical warning applies. The later un-executed cell's comment does this; move that comment up into the executed loading cell.

#### 2b. df2 header-row trimming should be validated, not assumed

The markdown says "Dataset 2 only begins at row 2 so we must eliminate 0-1." The preview supports this (row 0 = "discrete" headers, row 1 = "meta"/NaN). But a robust discovery step would detect this programmatically rather than hard-coding iloc[2:]:
```
meta_mask = df2.apply(lambda r: r.astype(str).str.contains("discrete|meta", case=False).any(), axis=1)
print("Metadata-like rows:", meta_mask.sum(), "at indices", df2.index[meta_mask].tolist())
```
Hard-coding 2: is brittle if the file is regenerated. Minor, but worth noting.

#### 2c. Duplicate check is too narrow
df.duplicated().sum() on df3 returns 0, but df3 is longitudinal — the meaningful duplicate check is duplicate (Patient_ID, Visit_Month) pairs, and duplicate Patient_ID counts. Add:
```
print("df3 unique patients:", df3["Patient_ID"].nunique(), "of", len(df3), "visits")
print("df3 duplicate (Patient_ID, Visit_Month):", df3.duplicated(subset=["Patient_ID","Visit_Month"]).sum())
```

# Data Discovery Review — "0. Setup & Data Loading & Discovery"

## Scope note

I only reviewed cells **in the "0. Setup & Data Loading & Discovery" section that have outputs** (cells with `execution_count` populated: the drive mount, `hello pd and np`, `os.listdir`, CSV file listing, the loading/preview cell, the df2 trimming cell, and the duplicate-check cell). I did **not** evaluate the un-executed cells in "1. Data Integration" onward. Within those executed cells, here is what is missing or wrong for a complete discovery step, and what I'd add.

---

## 1. Critical: the "discovery" section doesn't actually discover much

The executed cells only give you: shapes, column names, `head()`, and duplicate counts. That is not enough to make integration decisions. The notebook then jumps (in un-executed cells) to renaming/concatenation, but the discovery step never established the facts that justify those decisions. **Minimum additions before you leave this section:**

### 1a. Missingness per column, per dataset (with dtype)
You never printed `isna().sum()` or `isna().mean()` for `df1`, `df2`, `df3` in the discovery section. The `df1` preview already shows `NaN` in `Age`, `Height_cm`, `Weight_kg`, `Blood_Glucose`, `Medication_Adherence`; `df3` shows `NaN` in `Alcohol`. You need the full picture per dataset, because missingness patterns differ by source and will drive your imputation strategy later. Add:

```python
for name, df in [("df1", df1), ("df2", df2), ("df3", df3)]:
    miss = pd.DataFrame({
        "dtype": df.dtypes,
        "n_missing": df.isna().sum(),
        "pct_missing": (df.isna().mean()*100).round(2),
        "n_unique": df.nunique(dropna=True),
    }).sort_values("pct_missing", ascending=False)
    print(f"\n=== {name} ===")
    display(miss)
```

### 1b. Dtypes and unique-value counts (categorical vs numeric)
You print `df[col].dtype` only later (un-executed cell). In discovery you should already flag which columns are object vs numeric, because `df2` is clearly **all strings with range-encoded values** (`"1.019 - 1.021"`, `"≥ 227.944"`, `"< 12"`) — that fact is visible in the `head()` output but is never stated or quantified. Add `df.dtypes.value_counts()` and, for object columns, `nunique()` and a few sample values. This is the evidence that justifies the midpoint-conversion step later.

### 1c. Target-column audit — this is the most important missing piece
The prompt says the positive class is `ckd_diagnosis` and `ckd`. But your executed cells never show **class balance** for any of the three targets:
- `df1["CKD_Risk"]` (values `High`/`Moderate`/… — a 3-class ordinal, not binary)
- `df2["class"]` (`ckd` / `notckd`?)
- `df3["CKD_Flag_Early"]` (0/1)

You need `value_counts(dropna=False)` and `value_counts(normalize=True)` for each target **in the discovery section**. This matters for two reasons: (i) `df1`'s target is **not binary** (`High`/`Moderate`/…), so the "positive class = ckd" framing does not map cleanly onto it — you must decide and document how `CKD_Risk` is binarized (e.g., `High` → positive) or whether `df1` is excluded from the labeled pool; (ii) `df2` after trimming to 200 rows — you should confirm the class distribution survived the `iloc[2:]` trim (the two dropped rows were metadata rows, so likely fine, but you never verified).

### 1d. `df2` trimming verification
You trim `df2.iloc[2:]` and print the new shape (200, 29). But you never verify that:
- row 0 and 1 were indeed the metadata/unit rows (they are, per the preview: `"discrete"` / `"meta"`),
- **no other rows in `df2` are metadata/header rows** (e.g., a second header, a `"class"` string in `affected`),
- the `class` column now contains only real labels.

Add a quick check: `df2["class"].value_counts(dropna=False)` and `df2["age"].value_counts(dropna=False).head()`. Also confirm `df2.shape[0] == 200` matches the known UCI CKD dataset (400 rows originally; 200 after removing the 2 header rows would be wrong — UCI CKD has 400 records, so **200 is suspicious**). ⚠️ **This is a red flag**: the standard UCI CKD dataset has 400 instances. Your file has 202 rows, 2 of which are metadata → 200. Either this is a subsampled/alternate version, or rows were lost. You should state explicitly in the notebook which version this is and whether 200 is expected. **This is missing information I cannot resolve from the outputs provided.**

### 1e. `df3` structure — it's longitudinal, not cross-sectional
`df3` has `Patient_ID`, `Visit_Month`, `Visit_Date`, `Data_Type`. The preview shows `P00002` appearing **twice** (rows 1 and 2, visits at month 0 and 36). Your duplicate check (`df.duplicated().sum() == 0`) passes because the rows differ, but **`Patient_ID` is not unique** — this is a repeated-measures panel. The discovery section never reports:
- `df3["Patient_ID"].nunique()` vs `len(df3)` (how many patients vs visits),
- `df3["Data_Type"].value_counts()` (Train/Test/Val split already baked in?),
- `df3["Visit_Month"].describe()` (visit spacing),
- whether the target `CKD_Flag_Early` varies within a patient across visits.

This is essential before any concat/leakage discussion. Add it.

### 1f. `df1` target leakage / label-definition check
`df1` has `CKD_Risk_Score` (0–100), `AI_Health_Recommendation`, `Doctor_Consultation_Needed`, and `CKD_Risk` (High/Moderate). `CKD_Risk_Score` and `CKD_Risk` are almost certainly derived from each other (and from the features). In discovery you should at least report the cross-tab of `CKD_Risk` vs `CKD_Risk_Score` bins and note that these are **not independent features** — otherwise a model will trivially learn the label. This is a discovery-stage observation, not modeling.

### 1g. Column-name/semantics mapping is asserted, not evidenced
The executed cells list columns but never show that `sc` in `df2` is creatinine in the same units as `Serum_Creatinine` in `df1`/`df3`. You only *assert* unit assumptions in a later markdown cell ("The likely units being used are…"). In discovery you should print `describe()` (or value ranges for object columns) side-by-side for the candidate shared attributes:

```python
shared = {
    "age": ("Age","age","Age"),
    "creatinine": ("Serum_Creatinine","sc","Serum_Creatinine"),
    "hemoglobin": ("Hemoglobin","hemo","Hemoglobin"),
    "sodium": ("Sodium","sod","Sodium"),
    "potassium": ("Potassium","pot","Potassium"),
    "egfr": ("eGFR","grf","eGFR"),
}
for key, (c1,c2,c3) in shared.items():
    print(f"\n--- {key} ---")
    print("df1:", df1[c1].describe().to_dict() if df1[c1].dtype!='O' else df1[c1].value_counts().head().to_dict())
    print("df2:", df2[c2].value_counts().head().to_dict())  # object/ranges
    print("df3:", df3[c3].describe().to_dict() if df3[c3].dtype!='O' else df3[c3].value_counts().head().to_dict())
```

Without this, the unit-compatibility claim (mg/dL vs mmol/L for creatinine; g/dL vs g/L for hemoglobin) is unverified. **Note:** UCI CKD `sc` is in **mg/dL**, `hemo` in **g/dL**, `sod`/`pot` in **mEq/L** — matching your assumption — but you should show the numbers, not assume.

---

## 2. Correctness issues in the executed cells

### 2a. `assert` on target column names is too weak / partly wrong
```python
assert "CKD_Risk" in df1.columns
assert "class" in df2.columns
assert "CKD_Flag_Early" in df3.columns
```
This is fine as a load-sanity check, but the prompt says the positive class is `ckd` and `ckd_diagnosis`. `df2`'s target is `class` at load time (renamed later). Fine — but you should also assert `df1["CKD_Risk"].dtype` and its unique set, since it's categorical, not binary. Add: `assert set(df1["CKD_Risk"].dropna().unique()) <= {"Low","Moderate","High"}` (or whatever the actual set is — you never printed it).

### 2b. Dataset numbering vs. the prompt's alphabetical-order warning
The prompt says Colab lists files alphabetically. Your `os.listdir` output confirms: `ckd-dataset-v2.csv`, `chronic_kidney_disease_risk_prediction_dataset.csv`, `Bangladesh_CKD_Dataset.csv`. But you then assign `df1 = chronic_kidney...` (50k), `df2 = ckd-dataset-v2` (202→200), `df3 = Bangladesh` (20,192). That is **not alphabetical order** — it's a manual reassignment. That's fine and actually correct (you want the 50k as df1), but the notebook should **state explicitly** that `df1/df2/df3` are manually bound to filenames, not to `os.listdir` order, so a reader doesn't assume the alphabetical warning applies. The later un-executed cell's comment does this; move that comment up into the executed loading cell.

### 2c. `df2` header-row trimming should be validated, not assumed
The markdown says "Dataset 2 only begins at row 2 so we must eliminate 0-1." The preview supports this (row 0 = `"discrete"` headers, row 1 = `"meta"`/`NaN`). But a robust discovery step would **detect** this programmatically rather than hard-coding `iloc[2:]`:

```python
meta_mask = df2.apply(lambda r: r.astype(str).str.contains("discrete|meta", case=False).any(), axis=1)
print("Metadata-like rows:", meta_mask.sum(), "at indices", df2.index[meta_mask].tolist())
```

Hard-coding `2:` is brittle if the file is regenerated. Minor, but worth noting.

### 2d. Duplicate check is too narrow
`df.duplicated().sum()` on `df3` returns 0, but `df3` is longitudinal — the meaningful duplicate check is **duplicate `(Patient_ID, Visit_Month)`** pairs, and duplicate `Patient_ID` counts. Add:

```python
print("df3 unique patients:", df3["Patient_ID"].nunique(), "of", len(df3), "visits")
print("df3 duplicate (Patient_ID, Visit_Month):", df3.duplicated(subset=["Patient_ID","Visit_Month"]).sum())
```

---

## 3. What I would add to the discovery section (concrete, ordered)

1. **Per-dataset missingness table** (dtype, n_missing, pct, n_unique) — §1a.
2. **Per-dataset dtype summary + object-column value samples** — §1b.
3. **Target audit**: `value_counts(dropna=False)` + normalized for `df1["CKD_Risk"]`, `df2["class"]`, `df3["CKD_Flag_Early"]`; explicitly note `df1` target is **3-class ordinal**, not binary — §1c.
4. **`df2` post-trim validation**: class distribution, residual metadata rows, and an explicit statement that 200 rows is the expected size of *this* file (flag the UCI-400 discrepancy) — §1d, §2c.
5. **`df3` longitudinal audit**: unique patients, visits per patient, `Data_Type` split, within-patient target variation — §1e.
6. **Shared-attribute range comparison** (`describe()` / value_counts side-by-side) to evidence unit compatibility before the integration section — §1g.
7. **`df1` leakage note**: cross-tab `CKD_Risk` vs binned `CKD_Risk_Score`, and flag `AI_Health_Recommendation` / `Doctor_Consultation_Needed` as label-derived — §1f.
8. **Explicit df1/df2/df3 ↔ filename binding comment** in the executed loading cell — §2b.

---

## Bottom line
The executed discovery cells are **thin but not wrong**, with a framing gap (`df1`'s target is 3-class, not binary, yet the prompt frames a single positive class). The biggest omission is that **no missingness, dtype, class-balance, longitudinal-structure, or unit-comparison evidence is produced in the discovery section** — all of that is either absent or deferred to un-executed cells. Add §3 items 1–8 above and flag the `df2` row-count question before proceeding to integration.

