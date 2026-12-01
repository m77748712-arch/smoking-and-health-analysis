# Smoking and Health Analysis Dashboard

**Author:** Sapphire IQ Intern (`m77748712-arch`) | **Tool Used:** LibreOffice Calc 7.3.7.2 (Ubuntu 22.04)  
**Domain:** Healthcare Analytics | **Repository:** `smoking-and-health-analysis`

---

## 1. Project Overview & Problem Statement

This project presents an exploratory **Smoking and Health Analysis** for Sapphire IQ's healthcare analytics management team. Using patient-level clinical and lifestyle records (`n = 10,000`), the dashboard monitors core patient KPIs, evaluates smoking habits and exposure levels, compares health conditions across major organs, and examines key physiological indicators (total cholesterol, systolic/diastolic blood pressure, BMI, and resting heart rate) across age groups, gender, and regions.

> **Disclaimer:** This report is designed for educational and exploratory analysis only. It does **not** establish medical diagnoses or prove causal relationships between smoking and specific health conditions.

---

## 2. Dataset Description

- **Original Dataset:** [`data/Smoking_Health_Analysis.csv`](data/Smoking_Health_Analysis.csv) (unedited copy)
- **Cleaned Dataset:** [`data/Smoking_Health_Analysis_Cleaned.csv`](data/Smoking_Health_Analysis_Cleaned.csv)
- **Dimensions:** **10,000** patient records × **15** original columns (**23** columns after derived fields and validation flags)
- **Date Range (`Diagnosis_Date`):** `2021-01-01` to `2026-09-30`
- **Key Features:** `Patient_ID`, `Age` (18–85), `Gender` (Male/Female/Other), `Region` (North/West/South/East/Central), `Smoking_Status` (Never Smoked/Current Smoker/Former Smoker), `Cigarettes_Per_Day`, `Years_Smoking`, `Diagnosed_Organ`, `Health_Condition`, `Total_Cholesterol_mg_dL`, `Systolic_BP_mmHg`, `Diastolic_BP_mmHg`, `BMI`, `Resting_Heart_Rate_bpm`.

---

## 3. Data Cleaning & Preparation Methodology

All data quality checks were executed reproducibly in [`analysis/data_cleaning_and_eda.py`](analysis/data_cleaning_and_eda.py) and implemented with live formulas in the `Cleaned_Data` sheet of the LibreOffice Calc workbook:

- **Missing Values & Duplicates:** Verified **0** missing/null values across all 15 columns, **0** exact duplicate rows, and **0** duplicate `Patient_ID` values.
- **Data Types & Dates:** Validated all numeric ranges and parsed all 10,000 `Diagnosis_Date` entries with **0** parse failures.
- **Categorical Standardization & Logical Consistency:** Trimmed whitespace across text columns; confirmed `Never Smoked` patients all have `Cigarettes_Per_Day = 0` and `Years_Smoking = 0`, `Former Smoker` patients have `Cigarettes_Per_Day = 0` and `Years_Smoking > 0`, and `Current Smoker` patients have `Cigarettes_Per_Day > 0` and `Age - Years_Smoking >= 16`.
- **Blood Pressure Anomaly Detection:** Identified **49 records (0.49%)** where `Systolic_BP_mmHg <= Diastolic_BP_mmHg`. Rather than deleting or altering raw clinical values, these records were preserved to maintain 100% cohort reconciliation (`10,000` patients) and flagged in `BP_Validity_Flag`.
- **Derived Fields Created (Calc Formulas):**
  - `Age_Group`: `18-29`, `30-44`, `45-59`, `60+`
  - `BP_Risk_Category`: `High` (`Systolic >= 130` or `Diastolic >= 80`), `Elevated` (`Systolic 120–129` and `Diastolic < 80`), `Lower Range` (`Systolic < 120` and `Diastolic < 80`)
  - `Estimated_Smoking_Exposure`: `No Exposure`, `Past Exposure`, `Light (1-9/day)`, `Moderate (10-19/day)`, `Heavy (20+/day)`
  - `Pack_Years`: `(Cigarettes_Per_Day / 20) * Years_Smoking` for Current Smokers (`0` otherwise)
  - `Has_Organ_Category` & `Has_Health_Condition`: Binary indicators (`Yes`/`No`)

---

## 4. KPI Definitions

All KPI cards on the `Dashboard` sheet are dynamically linked via `COUNTIFS` and `AVERAGEIFS` formulas referencing the `Cleaned_Data` sheet and the interactive filter cells (`D4`, `F4`, `H4`):

- **Total Patients** = `=COUNTIFS(Region, Filter_Region, Gender, Filter_Gender, Age_Group, Filter_Age)` → **10,000** (unfiltered)
- **Current Smokers** = `=COUNTIFS(..., Smoking_Status, "Current Smoker")` → **3,015** (**30.15%**)
- **Recorded Organ Category** = `=COUNTIFS(..., Has_Organ_Category, "Yes")` → **7,227** (**72.27%**)
- **Recorded Health Condition** = `=COUNTIFS(..., Has_Health_Condition, "Yes")` → **5,772** (**57.72%**)
- **Avg Total Cholesterol** = `=AVERAGEIFS(Total_Cholesterol_mg_dL, ...)` → **196.9 mg/dL**
- **High BP Risk Patients** = `=COUNTIFS(..., BP_Risk_Category, "High")` → **6,049** (**60.49%**)

---

## 5. Dashboard Preview

![Smoking and Health Analysis Dashboard](screenshots/dashboard.png)

- **Interactive Workbook:** [`dashboard/Smoking_Health_Analysis_Dashboard.ods`](dashboard/Smoking_Health_Analysis_Dashboard.ods)
- **PDF Export:** [`screenshots/dashboard.pdf`](screenshots/dashboard.pdf)

---

## 6. Key Findings

1. **Lungs Lead Organ-Specific Caseload & Condition Prevalence:** Out of **10,000** patients, **5,772 (57.72%)** have a recorded health condition and **7,227 (72.27%)** have a recorded organ category. **Lungs** is the largest organ group (**2,792 patients**) with the highest condition rate at **70.06%** (1,956 diagnosed: COPD 717, Reduced Lung Function 689, Asthma 550).
2. **Current Smokers Show Elevated Cardiovascular Biomarkers:** Current smokers (**3,015 patients**, averaging **17.11 cigarettes/day** and **17.67 years smoking**) record higher average **Total Cholesterol (202.50 mg/dL)** than Former Smokers (**194.60 mg/dL**) and Never Smoked patients (**194.40 mg/dL**), alongside higher **Systolic BP (126.02 vs 122.00 mmHg)** and **Resting Heart Rate (76.97 vs 74.02 bpm)**.
3. **Widespread High Blood Pressure Risk:** **6,049 patients (60.49%)** fall into the **High BP Risk** category, **1,451 (14.51%)** are **Elevated**, and **2,500 (25.00%)** are in the **Lower Range**. Mean cholesterol increases modestly from **195.35 mg/dL** (Lower Range) to **197.81 mg/dL** (High).
4. **Consistent Smoking Rates Across Adult Age Brackets:** Current smoking prevalence ranges narrowly from **28.64%** (`18–29`) to **31.37%** (`45–59`), while the **`60+`** group holds the largest absolute count of current smokers (**1,124** out of 3,734).
5. **Exposure Tiers & Regional Patterns:** Recorded health condition rates remain tightly clustered (**56.21%–58.74%**) across smoking exposure levels. Regionally, **Central** has the highest smoking rate (**32.19%**), while **North** has the highest recorded condition rate (**59.75%**) and highest mean cholesterol (**198.17 mg/dL**).

---

## 7. Data-Driven Recommendations

1. **Target Smoking Cessation & Lipid/BP Screening at Current Smokers:** Focus cessation support on the **3,015 current smokers**—particularly the **1,124 aged 60+** and **715 aged 45–59**—paired with cholesterol and blood pressure monitoring, as Former Smokers show biomarker averages (`194.60 mg/dL` cholesterol, `121.94 mmHg` systolic BP) comparable to Never Smoked patients.
2. **Expand Preventive Respiratory Screening:** Prioritize pulmonary function follow-ups for lung-category patients (**2,792** patients, **70.06%** condition rate) to support early management of COPD and Reduced Lung Function.
3. **Integrate Hypertension & Cholesterol Management:** Address the **60.49%** High BP Risk cohort through combined cardiovascular risk programs, prioritizing **North** (59.75% condition rate) and **Central** (32.19% smoking rate).
4. **Add Clinical Data-Entry Validation for Blood Pressure:** Implement `Systolic > Diastolic` validation checks in intake forms to eliminate recording anomalies like the **49 flagged records (0.49%)**.

---

## 8. How to Use the Dashboard

1. Open [`dashboard/Smoking_Health_Analysis_Dashboard.ods`](dashboard/Smoking_Health_Analysis_Dashboard.ods) in **LibreOffice Calc**.
2. On the **`Dashboard`** sheet, use the dropdown selectors in cells **`D4` (Region)**, **`F4` (Gender)**, and **`H4` (Age Group)** (choose `"All"` or a specific value) to dynamically update all 6 KPI cards.
3. Explore **`Pivot_Summaries`** for formula-driven summary tables, regional breakdowns, and Age/Cholesterol histograms.
4. Use AutoFilters on **`Cleaned_Data`** to inspect individual patient records or review **`Data_Dictionary`** for exact field definitions.

---

## 9. Limitations

- **Cross-Sectional & Non-Causal:** Single-snapshot patient records cannot establish temporal causality.
- **Unmeasured Confounders:** Diet, physical activity, medication, alcohol use, and genetics are not captured.
- **Former Smoker Intensity:** `Cigarettes_Per_Day` is recorded as `0` for Former Smokers, limiting pack-year calculation to Current Smokers.
- **BP Anomalies:** 49 records with `Systolic_BP_mmHg <= Diastolic_BP_mmHg` are flagged rather than removed to preserve full cohort counts.

---

## 10. Technologies Used & Repository Structure

- **Spreadsheet & Dashboard:** LibreOffice Calc 7.3.7.2 (`.ods`)
- **Data Cleaning & EDA:** Python 3 (`pandas`, `numpy`, `openpyxl`) on Ubuntu 22.04
- **Detailed Reports:**
  - [`reports/EDA_Report.md`](reports/EDA_Report.md)
  - [`reports/Key_Findings_and_Recommendations.md`](reports/Key_Findings_and_Recommendations.md)
  - [`reports/Project_Documentation.md`](reports/Project_Documentation.md)
