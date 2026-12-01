"""Data Cleaning, Validation, and Exploratory Data Analysis (EDA)
for the Sapphire IQ Smoking and Health Analysis project.
"""

from pathlib import Path
import json
import numpy as np
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent.parent
RAW_CSV = PROJECT_DIR / "data" / "Smoking_Health_Analysis.csv"
CLEAN_CSV = PROJECT_DIR / "data" / "Smoking_Health_Analysis_Cleaned.csv"
EDA_SUMMARY_JSON = PROJECT_DIR / "analysis" / "eda_summary.json"


def assign_age_group(age: int) -> str:
    if age <= 29:
        return "18-29"
    if age <= 44:
        return "30-44"
    if age <= 59:
        return "45-59"
    return "60+"


def assign_bp_risk(systolic: int, diastolic: int) -> str:
    if systolic >= 130 or diastolic >= 80:
        return "High"
    if systolic >= 120:
        return "Elevated"
    return "Lower Range"


def assign_smoking_exposure(status: str, cigs_per_day: int) -> str:
    if status == "Never Smoked":
        return "No Exposure"
    if status == "Former Smoker":
        return "Past Exposure"
    if cigs_per_day < 10:
        return "Light (1-9/day)"
    if cigs_per_day < 20:
        return "Moderate (10-19/day)"
    return "Heavy (20+/day)"


def main() -> None:
    df = pd.read_csv(RAW_CSV)

    # 1. Standardize string columns (trim whitespace)
    for col in df.select_dtypes(include="object").columns:
        df[col] = df[col].astype(str).str.strip()

    # 2. Validate dates
    parsed_dates = pd.to_datetime(df["Diagnosis_Date"], format="%Y-%m-%d", errors="coerce")
    date_failures = int(parsed_dates.isna().sum())
    df["Diagnosis_Year"] = parsed_dates.dt.year

    # 3. Data quality checks
    missing_counts = df.isna().sum().to_dict()
    duplicate_rows = int(df.duplicated().sum())
    duplicate_ids = int(df["Patient_ID"].duplicated().sum())
    bp_anomalies = int((df["Systolic_BP_mmHg"] <= df["Diastolic_BP_mmHg"]).sum())

    # 4. Derived columns (Objective 2 & Objective 4)
    df["Age_Group"] = df["Age"].apply(assign_age_group)
    df["BP_Risk_Category"] = [
        assign_bp_risk(s, d) for s, d in zip(df["Systolic_BP_mmHg"], df["Diastolic_BP_mmHg"])
    ]
    df["Estimated_Smoking_Exposure"] = [
        assign_smoking_exposure(st, c)
        for st, c in zip(df["Smoking_Status"], df["Cigarettes_Per_Day"])
    ]
    df["Pack_Years"] = np.where(
        df["Smoking_Status"] == "Current Smoker",
        np.round((df["Cigarettes_Per_Day"] / 20.0) * df["Years_Smoking"], 2),
        0.0,
    )
    df["Has_Organ_Category"] = np.where(
        df["Diagnosed_Organ"] != "No Recorded Organ Condition", "Yes", "No"
    )
    df["Has_Health_Condition"] = np.where(
        df["Health_Condition"] != "No Diagnosed Condition", "Yes", "No"
    )
    df["BP_Validity_Flag"] = np.where(
        df["Systolic_BP_mmHg"] <= df["Diastolic_BP_mmHg"],
        "Anomalous (Systolic <= Diastolic)",
        "Valid",
    )

    # Save cleaned dataset
    df.to_csv(CLEAN_CSV, index=False)

    # 5. Compute verified EDA metrics
    num_cols = [
        "Age",
        "Cigarettes_Per_Day",
        "Years_Smoking",
        "Total_Cholesterol_mg_dL",
        "Systolic_BP_mmHg",
        "Diastolic_BP_mmHg",
        "BMI",
        "Resting_Heart_Rate_bpm",
    ]
    iqr_outliers = {}
    for col in num_cols:
        q1 = float(df[col].quantile(0.25))
        q3 = float(df[col].quantile(0.75))
        iqr = q3 - q1
        lo, hi = q1 - 1.5 * iqr, q3 + 1.5 * iqr
        cnt = int(((df[col] < lo) | (df[col] > hi)).sum())
        iqr_outliers[col] = {
            "q1": round(q1, 2),
            "q3": round(q3, 2),
            "iqr": round(iqr, 2),
            "lower_bound": round(lo, 2),
            "upper_bound": round(hi, 2),
            "outlier_count": cnt,
            "outlier_pct": round(cnt / len(df) * 100, 2),
        }

    summary = {
        "shape": {"rows": int(df.shape[0]), "columns": int(df.shape[1])},
        "date_range": {
            "min": str(parsed_dates.min().date()),
            "max": str(parsed_dates.max().date()),
            "parse_failures": date_failures,
        },
        "data_quality": {
            "missing_counts": {k: int(v) for k, v in missing_counts.items()},
            "duplicate_rows": duplicate_rows,
            "duplicate_patient_ids": duplicate_ids,
            "bp_anomalies_systolic_le_diastolic": bp_anomalies,
            "iqr_outliers": iqr_outliers,
        },
        "kpis": {
            "total_patients": int(len(df)),
            "current_smokers": int((df["Smoking_Status"] == "Current Smoker").sum()),
            "recorded_organ_category": int((df["Has_Organ_Category"] == "Yes").sum()),
            "recorded_health_condition": int((df["Has_Health_Condition"] == "Yes").sum()),
        },
    }

    with open(EDA_SUMMARY_JSON, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    print(f"Cleaned dataset saved to: {CLEAN_CSV} ({df.shape[0]} rows, {df.shape[1]} cols)")
    print(f"EDA summary saved to: {EDA_SUMMARY_JSON}")
    print("KPIs:", summary["kpis"])
    print("BP Anomalies (Systolic <= Diastolic):", bp_anomalies)


if __name__ == "__main__":
    main()
