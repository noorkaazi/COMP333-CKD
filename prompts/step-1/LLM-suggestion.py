from pathlib import Path
import numpy as np
import pandas as pd

DATA_DIR = Path("/content")

FILES = {
    "UCI": "UCI_Chronic_Kidney_Disease(2).csv",
    "BD-KDD": "BD-KDD Dataset(1).csv",
    "Kaggle CKD": "Chronic_Kidney_Dsease_data(1).csv",
}

# Common attribute mapping for UCI and BD-KDD
COMMON = {
    "age": "age",
    "sc": "serum_creatinine",
    "bu": "bun_mg_dl",
    "sod": "sodium",
    "pot": "potassium",
    "hemo": "hemoglobin",
}

# Attribute mapping for Kaggle
KAGGLE = {
    "age": "age",
    "serumcreatinine": "serum_creatinine",
    "bunlevels": "bun_mg_dl",
    "serumelectrolytessodium": "sodium",
    "serumelectrolytespotassium": "potassium",
    "hemoglobinlevels": "hemoglobin",
}

FEATURES = list(COMMON.values())

ID_COL = {
    "UCI": None,
    "BD-KDD": "sl. no.",
    "Kaggle CKD": "patientid"
}

MISSING = {"", "?", "na", "n/a", "nan", "null", "none"}

frames = []
raw_counts = {}

# 1. Load and harmonize each dataset
for source, filename in FILES.items():

    raw = pd.read_csv(
        DATA_DIR / filename,
        dtype="string",
        keep_default_na=False
    )

    raw.columns = raw.columns.str.strip().str.lower()
    assert raw.columns.is_unique

    print(source, raw.shape)
    print("Raw duplicate rows:", raw.duplicated().sum())

    raw_counts[source] = len(raw)

    clean = raw.apply(lambda s: s.str.strip().str.lower())
    clean = clean.mask(clean.isin(MISSING))

    mapping = KAGGLE if source == "Kaggle CKD" else COMMON

    part = clean[list(mapping)].rename(columns=mapping).copy()

    # Convert attributes to numerical values
    for f in FEATURES:
        part[f] = pd.to_numeric(
            part[f], errors="raise"
        ).astype(float)

    # Convert blood urea to BUN for UCI and BD-KDD
    if source != "Kaggle CKD":
        part["bun_mg_dl"] *= 0.467

    # 2. Harmonize target variables
    target_col = "diagnosis" if source == "Kaggle CKD" else "class"

    codes = (
        {"ckd": 1, "notckd": 0}
        if source == "UCI"
        else {"0": 0, "1": 1}
    )

    labels = clean[target_col].map(codes)

    assert labels.notna().all() and set(labels) == {0, 1}

    part["target"] = labels.astype(int)
    part["original_target"] = raw[target_col]
    part["data_source"] = source

    # Document the BD-KDD assumption
    part["label_scope"] = (
        "kidney disease assumed to be CKD"
        if source == "BD-KDD"
        else "CKD diagnosis"
    )

    # Preserve record identifiers
    id_col = ID_COL[source]

    ids = (
        clean[id_col] if id_col
        else pd.Series(
            range(1, len(part) + 1),
            index=part.index
        ).astype(str)
    )

    assert ids.notna().all() and ids.is_unique

    part["record_id"] = source + ":" + ids.astype(str)

    frames.append(part)

# 3. Combine the three datasets
integrated = pd.concat(frames, ignore_index=True)

# 4. Basic validation
assert integrated.groupby("data_source").size().to_dict() == raw_counts
assert integrated["record_id"].is_unique
assert not np.isinf(integrated[FEATURES].to_numpy()).any()

# Identify identical predictor profiles
candidates = integrated[
    integrated.duplicated(FEATURES, keep=False)
]

print("Exact predictor-profile candidate rows:", len(candidates))

if len(candidates):
    print("Review candidate matches before splitting.")

print("\nTarget distribution:")
print(pd.crosstab(
    integrated["data_source"],
    integrated["target"]
))

print("\nMissing values:")
print(integrated.groupby("data_source")[FEATURES].agg(
    lambda s: s.isna().sum()
))

print("\nIntegrated shape:", integrated.shape)

# 5. Save the integrated dataset and duplicate candidates
integrated.to_csv(
    DATA_DIR / "ckd_integrated_v1.csv",
    index=False
)

candidates.to_csv(
    DATA_DIR / "duplicate_candidates_v1.csv",
    index=False
)
