# Project Documentation: Smoking and Health Analysis

## 1. Project Architecture & Deliverables

```
smoking-and-health-analysis/
├── README.md
├── data/
│   ├── Smoking_Health_Analysis.csv          # Original raw dataset (unedited)
│   └── Smoking_Health_Analysis_Cleaned.csv  # Cleaned dataset with derived fields & flags
├── dashboard/
│   └── Smoking_Health_Analysis_Dashboard.ods # Interactive LibreOffice Calc workbook
├── screenshots/
│   ├── dashboard.png                        # Full-page dashboard screenshot
│   └── dashboard.pdf                        # Single-page landscape PDF export
├── reports/
│   ├── EDA_Report.md                        # Detailed statistical & exploratory report
│   ├── Key_Findings_and_Recommendations.md  # Insights, recommendations & limitations
│   └── Project_Documentation.md             # Technical documentation & methodology
└── analysis/
    ├── data_cleaning_and_eda.py             # Reproducible cleaning & EDA pipeline
    ├── build_dashboard.py                   # Workbook generator script
    └── eda_summary.json                     # Machine-verified summary metrics
```

---

## 2. Data Cleaning & Validation Methodology

Executed via `analysis/data_cleaning_and_eda.py` on `data/Smoking_Health_Analysis.csv` (10,000 rows × 15 columns):

1. **Missing Value Check:** Verified 0 missing/null/empty/`NA`-like values across all 15 columns.
2. **Duplicate Detection:** Verified 0 exact duplicate rows and 0 duplicate `Patient_ID` values (`PT00001`–`PT10000`).
3. **Data Type & Date Validation:** Confirmed numeric types (`Age`, `Cigarettes_Per_Day`, `Years_Smoking`, `Total_Cholesterol_mg_dL`, `Systolic_BP_mmHg`, `Diastolic_BP_mmHg`, `BMI`, `Resting_Heart_Rate_bpm`) and parsed all 10,000 `Diagnosis_Date` values (`2021-01-01` to `2026-09-30`) with 0 failures.
4. **Categorical Standardization:** Trimmed whitespace across all string columns and verified consistent categories (`Gender`, `Region`, `Smoking_Status`, `Diagnosed_Organ`, `Health_Condition`).
5. **Logical Consistency Checks:**
   - Verified `Never Smoked` patients all have `Cigarettes_Per_Day = 0` and `Years_Smoking = 0` (0 violations).
   - Verified `Former Smoker` patients all have `Cigarettes_Per_Day = 0` and `Years_Smoking > 0` (0 violations).
   - Verified `Current Smoker` patients all have `Cigarettes_Per_Day > 0` and `Years_Smoking > 0`, and `Age - Years_Smoking >= 16` (0 violations).
   - Detected **49 records (0.49%)** where `Systolic_BP_mmHg <= Diastolic_BP_mmHg`. Rather than silently deleting or altering raw clinical values, these rows were preserved to maintain exact cohort reconciliation (`n = 10,000`) and flagged in `BP_Validity_Flag`.
6. **Outlier Detection (1.5 × IQR):** Evaluated all numeric variables; extreme clinical values (e.g., cholesterol up to 329 mg/dL, BMI up to 45.8) were retained as valid cohort variability.

---

## 3. Derived Fields & Formulas (LibreOffice Calc)

Implemented as live formulas in `Cleaned_Data` (columns `Q:W`):

- **`Age_Group` (`Q`):** `=IF(B2<=29,"18-29",IF(B2<=44,"30-44",IF(B2<=59,"45-59","60+")))`
- **`BP_Risk_Category` (`R`):** `=IF(OR(L2>=130,M2>=80),"High",IF(L2>=120,"Elevated","Lower Range"))`
- **`Estimated_Smoking_Exposure` (`S`):** `=IF(F2="Never Smoked","No Exposure",IF(F2="Former Smoker","Past Exposure",IF(G2<10,"Light (1-9/day)",IF(G2<20,"Moderate (10-19/day)","Heavy (20+/day)"))))`
- **`Pack_Years` (`T`):** `=IF(F2="Current Smoker",ROUND((G2/20)*H2,2),0)`
- **`Has_Organ_Category` (`U`):** `=IF(I2<>"No Recorded Organ Condition","Yes","No")`
- **`Has_Health_Condition` (`V`):** `=IF(J2<>"No Diagnosed Condition","Yes","No")`
- **`BP_Validity_Flag` (`W`):** `=IF(L2<=M2,"Anomalous (Systolic <= Diastolic)","Valid")`

---

## 4. LibreOffice Calc Dashboard Design

- **Sheets:** `Dashboard`, `Pivot_Summaries`, `Cleaned_Data`, `Original_Data`, `Data_Dictionary`.
- **Interactive Filters:** Data Validation dropdowns in `Dashboard!D4` (Region), `F4` (Gender), and `H4` (Age Group) dynamically update all 6 KPI cards using `COUNTIFS` / `AVERAGEIFS`.
- **Visualizations:**
  - *Dashboard:* 6 KPI cards, Pie chart (Smoking Status), Column chart (Avg Cholesterol by Smoking Status), Stacked Bar chart (Organ-wise Health Conditions), Clustered Column chart (Total vs Current Smokers by Age Group), Column chart (Avg Cholesterol by BP Risk), Stacked Column chart (Health Conditions by Smoking Exposure).
  - *Pivot_Summaries:* Formula-driven summary tables plus Age Distribution Histogram and Total Cholesterol Distribution Histogram.
