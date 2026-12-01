# Key Findings and Data-Driven Recommendations

**Project:** Smoking and Health Analysis  
**Dataset:** 10,000 Patient Records (`2021-01-01` to `2026-09-30`)  
**Disclaimer:** Findings reflect statistical patterns observed in this exploratory dataset and do **not** constitute medical diagnoses or establish causal proof.

---

## 1. Key Findings

1. **High Prevalence of Recorded Health Conditions & Organ Involvement:**
   - Out of **10,000** patients, **5,772 (57.72%)** have a recorded health condition and **7,227 (72.27%)** have a recorded organ category.
   - **Lungs** is the most frequently recorded organ (**2,792 patients**, 27.92%) and has the highest diagnosed condition rate at **70.06%** (1,956 of 2,792), led by COPD (717), Reduced Lung Function (689), and Asthma (550).

2. **Current Smokers Exhibit Elevated Cardiovascular Biomarkers:**
   - Current smokers (**3,015 patients**, 30.15% of cohort, averaging **17.11 cigarettes/day** and **17.67 years smoking**) show higher average **Total Cholesterol (202.50 mg/dL)** than both Former Smokers (**194.60 mg/dL**) and Never Smoked patients (**194.40 mg/dL**) — an **+8.10 mg/dL** difference.
   - Current smokers also record higher mean **Systolic BP (126.02 mmHg vs 122.00 mmHg)** and higher **Resting Heart Rate (76.97 bpm vs 74.02 bpm)** than Never Smoked patients.
   - Notably, **Former Smokers (2,722 patients, 27.22%)** have biomarker averages nearly indistinguishable from Never Smoked patients.

3. **Widespread Elevated & High Blood Pressure Risk:**
   - **6,049 patients (60.49%)** fall into the **High BP Risk Category** (Systolic >= 130 mmHg or Diastolic >= 80 mmHg), **1,451 (14.51%)** are **Elevated**, and **2,500 (25.00%)** are in the **Lower Range**.
   - Mean Total Cholesterol rises modestly across BP risk tiers: **195.35 mg/dL** (Lower Range) → **195.73 mg/dL** (Elevated) → **197.81 mg/dL** (High).

4. **Consistent Smoking Prevalence Across Adult Age Groups:**
   - Current smoking rates remain steady across all age brackets: **28.64%** (18–29), **30.19%** (30–44), **31.37%** (45–59), and **30.10%** (60+).
   - Because the **60+** group is the largest demographic segment (**3,734 patients**, 37.34%), it also contains the largest absolute number of current smokers (**1,124**).

5. **Categorical Condition Rates vs. Biomarker Sensitivity Across Exposure Tiers:**
   - Overall recorded health condition prevalence is similar across smoking exposure tiers (**56.21%–58.74%**) and across smoking status (**56.94%–58.41%**).
   - Regional variation shows **Central** with the highest current smoking rate (**32.19%**) and **North** with the highest recorded condition rate (**59.75%**) and mean cholesterol (**198.17 mg/dL**).

---

## 2. Data-Driven Recommendations

1. **Prioritize Smoking Cessation & Lipid/BP Monitoring for Current Smokers:**
   - *Supporting Finding:* Current smokers average **202.50 mg/dL** cholesterol (above the 200 mg/dL borderline threshold) and **126.02 mmHg** systolic BP, whereas Former Smokers average **194.60 mg/dL** and **121.94 mmHg**.
   - *Action:* Target cessation outreach toward the **3,015 current smokers**—especially the **1,124 smokers aged 60+** and **715 aged 45–59**—paired with routine lipid and blood pressure screening.

2. **Strengthen Respiratory Screening & Follow-Up Programs:**
   - *Supporting Finding:* **Lungs** account for the largest organ-specific caseload (**2,792 patients**) and the highest condition rate (**70.06%**), with COPD (717) and Reduced Lung Function (689) as the top two conditions overall.
   - *Action:* Focus preventive respiratory assessments (spirometry/pulmonary checkups) on lung-flagged cohorts across all regions.

3. **Implement Integrated Blood Pressure & Cholesterol Risk Management:**
   - *Supporting Finding:* **60.49%** of patients are in the **High BP Risk** category, and **494** patients have a primary Hypertension diagnosis.
   - *Action:* Deploy combined hypertension and cholesterol management pathways, prioritizing the **North** region (highest condition rate at **59.75%** and highest mean cholesterol at **198.17 mg/dL**) and **Central** region (highest smoking rate at **32.19%**).

4. **Enforce EHR Blood Pressure Entry Validation:**
   - *Supporting Finding:* Data quality auditing identified **49 records (0.49%)** where `Systolic_BP_mmHg <= Diastolic_BP_mmHg`, which is clinically implausible.
   - *Action:* Add automated range and `Systolic > Diastolic` validation rules at clinical data entry to prevent recording errors.

---

## 3. Limitations of the Analysis

- **Cross-Sectional & Non-Causal:** Each row represents a single snapshot per patient (`Patient_ID`); temporal progression and causal effects of smoking on disease onset cannot be established.
- **Unmeasured Confounders:** Lifestyle factors (diet, physical activity, alcohol intake, medication use, socioeconomic status, and genetics) are not included in the dataset.
- **Former Smoker Intensity Missing:** `Cigarettes_Per_Day` is recorded as `0` for Former Smokers (reflecting current consumption), so historical pack-years could only be computed for Current Smokers.
- **BP Data Quality Anomalies:** 49 records had `Systolic_BP_mmHg <= Diastolic_BP_mmHg`; they were flagged in `BP_Validity_Flag` and retained to preserve 100% cohort reconciliation (`n = 10,000`).
