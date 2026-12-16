import argparse
import itertools
import re
from pathlib import Path

import numpy as np
import pandas as pd

FILES = {
    "D1": "chronic_kidney_disease_risk_prediction_dataset.csv",
    "D2": "ckd-dataset-v2.csv",
    "D3": "Bangladesh_CKD_Dataset.csv",
}

MEASUREMENTS = {
    "age": {"D1": "Age", "D2": "age", "D3": "Age"},
    "serum_creatinine": {"D1": "Serum_Creatinine", "D2": "sc", "D3": "Serum_Creatinine"},
    "hemoglobin": {"D1": "Hemoglobin", "D2": "hemo", "D3": "Hemoglobin"},
    "sodium": {"D1": "Sodium", "D2": "sod", "D3": "Sodium"},
    "potassium": {"D1": "Potassium", "D2": "pot", "D3": "Potassium"},
    "egfr": {"D1": "eGFR", "D3": "eGFR"},
    "d2_grf": {"D2": "grf"},
    "diastolic_bp": {"D1": "Blood_Pressure_Diastolic", "D3": "Diastolic_BP"},
    "systolic_bp": {"D1": "Blood_Pressure_Systolic", "D3": "Systolic_BP"},
    # Optional attributes preserved without asserting equivalent definitions.
    "d1_blood_urea": {"D1": "Blood_Urea"},
    "d2_bu": {"D2": "bu"},
    "d3_bun": {"D3": "BUN"},
    "d1_albumin": {"D1": "Albumin"},
    "d2_albumin_category": {"D2": "al"},
    "d2_rbc_count": {"D2": "rbcc"},
    "d3_rbc_count": {"D3": "RBC_Count"},
}
BINARY = {
    "diabetes": {"D1": "Diabetes", "D2": "dm", "D3": "Diabetes"},
    "hypertension": {"D1": "Hypertension", "D2": "htn", "D3": "Hypertension"},
    "diastolic_bp_category": {"D2": "bp (Diastolic)"},
    "d1_heart_disease": {"D1": "Heart_Disease"},
    "d2_cad": {"D2": "cad"},
    "d3_cardiovascular_disease": {"D3": "Cardiovascular_Disease"},
    "d2_pedal_edema": {"D2": "pe"},
    "d3_swelling": {"D3": "Swelling"},
}
CATEGORICAL = {
    "d1_gender": {"D1": "Gender"},
    "d3_sex": {"D3": "Sex"},
}
TARGETS = {
    "D1": ("CKD_Risk", "ckd_risk_category", "risk_ordinal", {"Low", "Moderate", "High"}),
    "D2": ("class", "ckd_diagnosis", "diagnosis_binary", {"ckd", "notckd"}),
    "D3": ("CKD_Flag_Early", "ckd_early_flag", "early_flag_binary", {"0", "1"}),
}
OPEN_TYPES = {"less_than", "at_most", "greater_than", "at_least"}
SCREENING_RANGES = {
    "age": (0, 120), "diastolic_bp": (30, 150), "systolic_bp": (60, 250),
    "serum_creatinine": (0.1, 20), "sodium": (100, 180),
    "potassium": (1.5, 8), "hemoglobin": (3, 20),
}
NUM = r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?"
MISSING_TOKENS = {"", "?", "na", "n/a", "nan", "null"}


def present_raw(series):
    """Keep original nonmissing text, including formatting and whitespace."""
    s = series.astype("string")
    return s.mask(s.str.strip().str.lower().isin(MISSING_TOKENS))


def parse_measurement(value):
    """Return exact value, lower bound, upper bound, representation.

    An interval, even '2 - 2', remains an interval. Open bounds stay null.
    Raw strings live in the corresponding *_raw column.
    """
    if pd.isna(value):
        return None, None, None, "missing"
    t = str(value).strip().replace("−", "-").replace("–", "-").replace("—", "-")
    m = re.fullmatch(NUM, t)
    if m:
        x = float(t)
        if np.isfinite(x):
            return x, x, x, "exact"
    m = re.fullmatch(rf"({NUM})\s*-\s*({NUM})", t)
    if m:
        lo, hi = map(float, m.groups())
        if np.isfinite([lo, hi]).all() and lo <= hi:
            return None, lo, hi, "interval"
        return None, None, None, "unrecognized"
    m = re.fullmatch(rf"(<=|>=|≤|≥|<|>)\s*({NUM})", t)
    if m:
        op, n = m.groups()
        x = float(n)
        if np.isfinite(x):
            rep = {"<": "less_than", "<=": "at_most", "≤": "at_most",
                   ">": "greater_than", ">=": "at_least", "≥": "at_least"}[op]
            return (None, None, x, rep) if op in {"<", "<=", "≤"} else (None, x, None, rep)
    return None, None, None, "unrecognized"


def binary(series, label):
    s = present_raw(series).str.strip().str.lower()
    mapping = {"0": 0, "1": 1, "0.0": 0, "1.0": 1,
               "no": 0, "yes": 1, "false": 0, "true": 1}
    unknown = sorted(set(s.dropna()) - set(mapping))
    if unknown:
        raise ValueError(f"{label}: unexpected binary codes {unknown}")
    return s.map(mapping).astype("Int64")


def same_values(a, b):
    pd.testing.assert_series_equal(a.reset_index(drop=True), b.reset_index(drop=True),
                                   check_names=False, check_dtype=False)


def range_status(row, lo, hi):
    rep, lower, upper = row
    if rep in {"missing", "unrecognized", "structural"}:
        return rep
    lower = -np.inf if pd.isna(lower) else lower
    upper = np.inf if pd.isna(upper) else upper
    if (upper < lo or lower > hi or
            (upper == lo and rep == "less_than") or
            (lower == hi and rep == "greater_than")):
        return "outside"
    if lower >= lo and upper <= hi:
        return "within"
    return "overlaps_or_unknown_bound"


def main(data_dir, output_dir):
    data_dir, out = Path(data_dir), Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    raw = {s: pd.read_csv(data_dir / filename, dtype="string", keep_default_na=False)
           for s, filename in FILES.items()}
    original_counts = {s: len(df) for s, df in raw.items()}
    d2 = raw["D2"]
    assert d2.iloc[0].eq("discrete").all(), "Unexpected D2 first metadata row"
    assert d2.iloc[1]["affected"] == "class" and d2.iloc[1]["age"] == "meta"
    assert d2.iloc[1]["class"] == "", "Unexpected D2 second metadata row"
    d2.iloc[:2].to_csv(out / "d2_metadata_rows.csv", index=False)
    source = {**raw, "D2": d2.iloc[2:].reset_index(drop=True)}
    valid_counts = {s: len(df) for s, df in source.items()}
    raw_columns = {s: len(df.columns) for s, df in source.items()}

    mapping_rows, frames, tests, availability = [], [], [], []
    def passed(name):
        tests.append({"check": name, "result": "PASS"})

    for family, mapping in [("measurement", MEASUREMENTS), ("binary", BINARY),
                            ("categorical", CATEGORICAL)]:
        for name, columns in mapping.items():
            for s, original in columns.items():
                assert original in source[s], f"{s}: missing column {original}"
                mapping_rows.append({"integrated_attribute": name, "source": s,
                                     "original_attribute": original, "representation": family,
                                     "status": ("candidate_shared_verify_units_and_definitions"
                                                if len(columns) > 1 else "source_specific")})
    passed("All mapped source columns exist")

    for s, df in source.items():
        n = len(df)
        offset = 2 if s == "D2" else 0
        record_ids = pd.Series([f"{s}:R{i+1}" for i in range(n)], dtype="string")
        original_id = present_raw(df["Patient_ID"]) if "Patient_ID" in df else pd.Series(pd.NA, index=df.index, dtype="string")
        fields = {
            "record_id": record_ids,
            "data_source": pd.Series(s, index=df.index, dtype="string"),
            "source_csv_data_row": pd.Series(np.arange(n) + offset + 1, dtype="Int64"),
            "original_patient_id": original_id,
            "patient_id": (s + ":" + original_id).astype("string"),
            "visit_month": df["Visit_Month"].astype("Int64") if s == "D3" else pd.Series(pd.NA, index=df.index, dtype="Int64"),
            "visit_date": present_raw(df["Visit_Date"]) if s == "D3" else pd.Series(pd.NA, index=df.index, dtype="string"),
            "original_data_type": present_raw(df["Data_Type"]) if s == "D3" else pd.Series(pd.NA, index=df.index, dtype="string"),
        }

        archive = df.copy()
        archive.insert(0, "record_id", record_ids)
        archive.to_csv(out / f"{s}_source_observations.csv", index=False)
        restored = pd.read_csv(out / f"{s}_source_observations.csv", dtype="string", keep_default_na=False)
        pd.testing.assert_frame_equal(archive, restored)
        passed(f"{s}: all {raw_columns[s]} original attributes round-trip")

        for name, columns in MEASUREMENTS.items():
            if s not in columns:
                vals = pd.Series(pd.NA, index=df.index, dtype="string")
                parsed = [(None, None, None, "structural")] * n
            else:
                vals = present_raw(df[columns[s]])
                parsed = [parse_measurement(x) for x in vals]
            p = pd.DataFrame(parsed, columns=["value", "lower", "upper", "rep"], index=df.index)
            for suffix, col in [("", "value"), ("_lower", "lower"), ("_upper", "upper")]:
                fields[name + suffix] = p[col].astype("Float64")
            fields[name + "_raw"] = vals
            fields[name + "_representation"] = p["rep"].astype("string")
            rep = p["rep"]
            exact = rep.eq("exact")
            bounded = rep.eq("interval")
            lower_open = rep.isin(["less_than", "at_most"])
            upper_open = rep.isin(["greater_than", "at_least"])
            assert p.loc[~exact, "value"].isna().all()
            assert (p.loc[bounded, "lower"] <= p.loc[bounded, "upper"]).all()
            assert p.loc[lower_open, "lower"].isna().all() and p.loc[lower_open, "upper"].notna().all()
            assert p.loc[upper_open, "upper"].isna().all() and p.loc[upper_open, "lower"].notna().all()
            if exact.any():
                expected = pd.to_numeric(vals.loc[exact], errors="raise").astype(float)
                np.testing.assert_allclose(p.loc[exact, "value"].astype(float), expected, rtol=1e-14)
                np.testing.assert_allclose(p.loc[exact, "lower"].astype(float), expected, rtol=1e-14)
                np.testing.assert_allclose(p.loc[exact, "upper"].astype(float), expected, rtol=1e-14)
            if s in columns:
                same_values(vals, present_raw(df[columns[s]]))
                assert int(vals.isna().sum()) == int(rep.eq("missing").sum())
            availability.append({"source": s, "attribute": name, "original_missing": int(rep.eq("missing").sum()),
                                 "structural": int(rep.eq("structural").sum()),
                                 "exact": int(exact.sum()), "bounded": int(bounded.sum()),
                                 "open_ended": int(rep.isin(OPEN_TYPES).sum()),
                                 "unrecognized": int(rep.eq("unrecognized").sum()),
                                 "new_raw_missing": int((vals.isna() & rep.ne("missing") & rep.ne("structural")).sum())})
        for name, columns in BINARY.items():
            if s in columns:
                vals = present_raw(df[columns[s]])
                fields[name] = binary(df[columns[s]], f"{s}/{name}")
                assert int(fields[name].isna().sum()) == int(vals.isna().sum())
            else:
                vals = pd.Series(pd.NA, index=df.index, dtype="string")
                fields[name] = pd.Series(pd.NA, index=df.index, dtype="Int64")
            fields[name + "_raw"] = vals
        for name, columns in CATEGORICAL.items():
            fields[name] = present_raw(df[columns[s]]) if s in columns else pd.Series(pd.NA, index=df.index, dtype="string")

        target_col, target_name, target_type, allowed = TARGETS[s]
        labels = present_raw(df[target_col]).str.strip()
        assert labels.notna().all() and set(labels.unique()) <= allowed, f"{s}: unexpected targets"
        fields["target_type"] = pd.Series(target_type, index=df.index, dtype="string")
        for _, name, _, _ in TARGETS.values():
            fields[name] = (labels if name == target_name else pd.Series(pd.NA, index=df.index, dtype="string"))
        fields["ckd_early_flag"] = fields["ckd_early_flag"].astype("Int64")
        fields["ckd_diagnosis_binary"] = fields["ckd_diagnosis"].map({"ckd": 1, "notckd": 0}).astype("Int64")
        fields["ckd_risk_score"] = pd.to_numeric(present_raw(df["CKD_Risk_Score"]), errors="raise").astype("Float64") if s == "D1" else pd.Series(pd.NA, index=df.index, dtype="Float64")
        frames.append(pd.DataFrame(fields))
        passed(f"{s}: strict binary mapping and representation checks")

    integrated = pd.concat(frames, ignore_index=True)
    assert len(integrated) == sum(valid_counts.values())
    assert integrated["record_id"].is_unique
    assert integrated.groupby("data_source").size().to_dict() == valid_counts
    passed("Valid observation/source counts and unique record IDs")
    target_names = [x[1] for x in TARGETS.values()]
    assert integrated[target_names].notna().sum(axis=1).eq(1).all()
    for s, df in source.items():
        part = integrated.loc[integrated.data_source.eq(s)].reset_index(drop=True)
        orig, name, kind, _ = TARGETS[s]
        same_values(part[name].astype("string"), present_raw(df[orig]).str.strip())
        assert part.target_type.eq(kind).all()
        same_values(part.record_id, pd.Series([f"{s}:R{i+1}" for i in range(len(df))], dtype="string"))
        for attribute, cols in MEASUREMENTS.items():
            if s in cols:
                same_values(part[attribute+"_raw"], present_raw(df[cols[s]]))
        for attribute, cols in {**BINARY, **CATEGORICAL}.items():
            if s in cols:
                col = attribute + "_raw" if attribute in BINARY else attribute
                same_values(part[col], present_raw(df[cols[s]]))
        if "Patient_ID" in df:
            same_values(part.original_patient_id, present_raw(df["Patient_ID"]))
        if s == "D3":
            same_values(part.visit_month, df.Visit_Month.astype("Int64"))
            same_values(part.visit_date, present_raw(df.Visit_Date))
            same_values(part.original_data_type, present_raw(df.Data_Type))
        part.to_csv(out / f"{s}_task_view.csv", index=False)
    passed("All mapped raw fields, source order, labels and longitudinal metadata preserved")
    d2_view = integrated[integrated.data_source.eq("D2")]
    assert d2_view.diastolic_bp.isna().all()
    assert d2_view.diastolic_bp_category.notna().all()
    assert integrated.loc[~integrated.data_source.eq("D2"), "diastolic_bp_category"].isna().all()
    assert integrated.loc[integrated.data_source.eq("D2"), "egfr"].isna().all()
    assert integrated.loc[~integrated.data_source.eq("D2"), "d2_grf"].isna().all()
    passed("Incompatible BP and unverified grf/eGFR remain separate")
    availability = pd.DataFrame(availability)
    assert availability.new_raw_missing.eq(0).all()
    assert (availability[["original_missing", "structural", "exact", "bounded", "open_ended", "unrecognized"]].sum(axis=1)
            == availability.source.map(valid_counts)).all()
    passed("Missingness categories exhaustive; zero new raw missing values")

    range_rows, distribution, overlap = [], [], []
    for s in FILES:
        part = integrated[integrated.data_source.eq(s)]
        for name, (lo, hi) in SCREENING_RANGES.items():
            if s not in MEASUREMENTS[name]:
                continue
            types = part[name+"_representation"]
            status = [range_status(row, lo, hi) for row in
                      part[[name+"_representation", name+"_lower", name+"_upper"]].itertuples(index=False, name=None)]
            counts = pd.crosstab(types.to_numpy(), status)
            for rep in counts.index:
                for status_name in counts.columns:
                    if counts.loc[rep, status_name]:
                        range_rows.append({"source": s, "attribute": name, "representation": rep,
                                           "range_status": status_name, "count": int(counts.loc[rep, status_name]),
                                           "screen_low": lo, "screen_high": hi})
            exact = part[name].dropna()
            if len(exact):
                distribution.append({"source": s, "attribute": name, "n_exact": len(exact),
                                     "min": exact.min(), "median": exact.median(), "max": exact.max()})
        for name, cols in MEASUREMENTS.items():
            if s != "D2" or s not in cols:
                continue
            interval_part = part[part[name+"_representation"].isin({"interval", *OPEN_TYPES})]
            intervals = interval_part[[name+"_lower", name+"_upper", name+"_representation"]].drop_duplicates()
            pairs = list(intervals.itertuples(index=False, name=None))
            strict, touching = 0, 0
            for (l1, u1, r1), (l2, u2, r2) in itertools.combinations(pairs, 2):
                low = max(-np.inf if pd.isna(l1) else l1, -np.inf if pd.isna(l2) else l2)
                high = min(np.inf if pd.isna(u1) else u1, np.inf if pd.isna(u2) else u2)
                if low < high:
                    strict += 1
                elif low == high and np.isfinite(low):
                    touching += 1
            overlap.append({"source": s, "attribute": name, "distinct_interval_types": len(pairs),
                            "strict_overlap_pairs": strict, "touching_boundary_pairs": touching})

    source_stats, target_stats = [], []
    for s, df in source.items():
        part = integrated[integrated.data_source.eq(s)]
        source_stats.append({"source": s, "input_rows": original_counts[s],
                             "metadata_removed": original_counts[s]-len(df), "valid_rows": len(df),
                             "integrated_rows": len(part), "retention_pct": 100*len(part)/len(df),
                             "original_attributes_preserved": raw_columns[s],
                             "unique_patient_ids": part.patient_id.nunique() if s != "D2" else pd.NA,
                             "duplicate_original_rows": int(df.duplicated().sum()),
                             "duplicate_patient_month": int(part.duplicated(["patient_id","visit_month"]).sum()) if s=="D3" else pd.NA})
        _, target, kind, _ = TARGETS[s]
        for label, count in part[target].value_counts().items():
            target_stats.append({"source": s, "target": target, "target_type": kind, "class": label,
                                 "count": int(count), "percentage": 100*count/len(part)})
    source_stats = pd.DataFrame(source_stats)
    target_stats = pd.DataFrame(target_stats)
    longitudinal = integrated[integrated.data_source.eq("D3")]
    partition_counts = longitudinal.original_data_type.value_counts(dropna=False)
    partition_summary = partition_counts.rename_axis("original_partition").reset_index(name="observations")
    patient_partition_overlap = int((longitudinal.groupby("patient_id").original_data_type.nunique() > 1).sum())
    partition_summary["patient_ids_in_multiple_partitions"] = patient_partition_overlap
    ranges = pd.DataFrame(range_rows)
    overlaps = pd.DataFrame(overlap)
    schema = []
    for col in integrated.columns:
        role = "candidate_predictor_verify_definition_units_and_representation"
        if col in target_names or col == "ckd_diagnosis_binary":
            role = "target_only"
        elif col == "ckd_risk_score":
            role = "do_not_use_as_predictor_target_derived_risk"
        elif col in {"record_id", "data_source", "source_csv_data_row", "original_patient_id",
                     "patient_id", "visit_date", "visit_month", "original_data_type", "target_type"}:
            role = "metadata_not_default_predictor"
        elif col.endswith(("_raw", "_representation", "_lower", "_upper")):
            role = "representation_metadata_not_independent_predictor"
        schema.append({"column": col, "dtype": str(integrated[col].dtype), "role": role})
    schema = pd.DataFrame(schema)

    integrated.to_csv(out / "ckd_integrated_final.csv", index=False)
    reloaded = pd.read_csv(out / "ckd_integrated_final.csv",
                           dtype=dict(zip(schema.column, schema.dtype)),
                           keep_default_na=False, na_values=[""], float_precision="round_trip")
    pd.testing.assert_frame_equal(integrated, reloaded, check_exact=False, rtol=1e-13, atol=0)
    passed("Exported harmonized CSV round-trip preserves schema and values")

    common6 = ["age", "serum_creatinine", "hemoglobin", "sodium", "potassium", "d2_grf"]
    d2_common = availability[(availability.source=="D2") & availability.attribute.isin(common6)]
    potassium_d2 = ranges[(ranges.source=="D2") & (ranges.attribute=="potassium")]
    d1_raw_gender = present_raw(source["D1"]["Gender"])
    previous_gender_loss = (d1_raw_gender.notna() & d1_raw_gender.str.lower().map({"male":"M","female":"F"}).isna()).sum()
    before_after = [
        ("Integrated rows", 70394, 70392, len(integrated)),
        ("Valid observations retained", 70392, 70392, len(integrated)),
        ("Invalid metadata rows retained", 2, 0, len(integrated)-sum(valid_counts.values())),
        ("Integrated columns (not independent predictors)", 22, 45, integrated.shape[1]),
        ("D2 categories in numeric BP field", 200, 0, d2_view.diastolic_bp.notna().sum()),
        ("D2 BP categories preserved separately", 0, 200, d2_view.diastolic_bp_category.notna().sum()),
        ("Missing diabetes values", 2, 0, integrated.diabetes.isna().sum()),
        ("Missing hypertension values", 2, 0, integrated.hypertension.isna().sum()),
        ("D2 grf raw values retained", 0, 200, d2_view.d2_grf_raw.notna().sum()),
        ("D2 six-concept bounded intervals explicitly parsed", 0, 733, d2_common.bounded.sum()),
        ("D2 six-concept open-ended intervals explicitly parsed", 0, 466, d2_common.open_ended.sum()),
        ("D2 six-concept unrecognized raw values flagged", 0, 1, d2_common.unrecognized.sum()),
        ("D2 potassium rows assessed by interval-aware screening", 0, 0, potassium_d2['count'].sum()),
        ("D1 nonmissing gender values lost through M/F mapping", previous_gender_loss, pd.NA,
         (d1_raw_gender.notna() & integrated.loc[integrated.data_source.eq("D1"), "d1_gender"].reset_index(drop=True).isna()).sum()),
        ("D3 duplicated patient-month rows", 0, pd.NA, source_stats.loc[source_stats.source.eq("D3"), "duplicate_patient_month"].iloc[0]),
        ("Unique source-assigned observation IDs", 0, 70392, integrated.record_id.nunique()),
        ("Explicit diagnosis-labeled observations", 200, 200, integrated.ckd_diagnosis.notna().sum()),
        ("Artificial midpoint values", 0, 0,
         sum(int((d2_view[name+"_representation"].isin({"interval", *OPEN_TYPES}) &
                  d2_view[name].notna()).sum()) for name in common6)),
    ]
    comparison = pd.DataFrame(before_after, columns=["metric","DeepSeek_original","ChatGPT_original","final_measured"])
    reports = {"source_summary": source_stats, "target_distributions": target_stats,
               "measurement_availability": availability, "range_screening": ranges,
               "interval_overlap_diagnostics": overlaps, "exact_distribution_summary": pd.DataFrame(distribution),
               "mapping_registry": pd.DataFrame(mapping_rows), "schema_manifest": schema,
               "d3_partition_summary": partition_summary,
               "validation_checks": pd.DataFrame(tests), "before_after_comparison": comparison}
    for name, table in reports.items():
        table.to_csv(out / f"{name}.csv", index=False)

    print("\nSOURCE SUMMARY\n", source_stats.to_string(index=False))
    print("\nTARGET DISTRIBUTIONS\n", target_stats.to_string(index=False))
    print("\nBEFORE/AFTER COMPARISON\n", comparison.to_string(index=False))
    print("\nD2 POTASSIUM SCREENING\n", potassium_d2.to_string(index=False))
    print("\nD3 ORIGINAL PARTITION\n", partition_summary.to_string(index=False))
    print("\nVALIDATION\n", pd.DataFrame(tests).to_string(index=False))
    print(f"\nFinal dataset: {integrated.shape}. Outputs: {out.resolve()}")
    print("No F1 measured in integration. Use only task-appropriate targets.")
    print("For D3 later splitting, honor original partition if valid and prevent patient overlap.")
    return integrated, reports


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir", default="/content" if Path("/content").exists() else ".")
    parser.add_argument("--output-dir", default="integration_output")
    args, _ = parser.parse_known_args()
    integrated, reports = main(args.data_dir, args.output_dir)
