# Exploratory Data Analysis (EDA) Report: Smoking and Health Analysis

**Domain:** Healthcare Analytics  
**Dataset:** `Smoking_Health_Analysis.csv` (10,000 patient records, 15 original features; 23 features in cleaned dataset)  
**Observation Period:** `2021-01-01` to `2026-09-30`  
**Scope Note:** This analysis is exploratory and descriptive. It identifies statistical patterns and group differences in the cohort and does **not** establish medical diagnoses or causal relationships.

---

## 1. Cohort Overview & Core KPIs (Objective 1)

| KPI | Value | % of Cohort |
|---|---:|---:|
| **Total Patients** | 10,000 | 100.00% |
| **Current Smokers** | 3,015 | 30.15% |
| **Patients with Recorded Organ Category** | 7,227 | 72.27% |
| **Patients with Recorded Health Condition** | 5,772 | 57.72% |

---

## 2. Demographic & Clinical Baseline

- **Age:** Ranges from **18 to 85 years** (mean **51.25**, median **51.0**, SD **19.53**).
  - `18–29`: 1,774 patients (17.74%)
  - `30–44`: 2,213 patients (22.13%)
  - `45–59`: 2,279 patients (22.79%)
  - `60+`: 3,734 patients (37.34%)
- **Gender:** Male **5,042** (50.42%), Female **4,769** (47.69%), Other **189** (1.89%).
- **Region:** North **2,400** (24.00%), West **2,274** (22.74%), South **1,971** (19.71%), East **1,746** (17.46%), Central **1,609** (16.09%).
- **Clinical Indicators (Overall Cohort Means):**
  - Total Cholesterol: **196.89 mg/dL** (SD 32.75, median 197.0, range 90–329)
  - Systolic BP: **123.20 mmHg** (SD 15.61, median 123.0, range 85–186)
  - Diastolic BP: **77.43 mmHg** (SD 10.11, median 77.0, range 50–124)
  - BMI: **26.53** (SD 4.82, median 26.5, range 13.3–45.8)
  - Resting Heart Rate: **74.95 bpm** (SD 11.05, median 75.0, range 40–118)

---

## 3. Smoking Patterns & Health Indicators (Objective 3)

### 3.1 Smoking Status Distribution & Daily Consumption
| Smoking Status | Patients | % Share | Avg Cigs/Day | Avg Years Smoking | Avg Cholesterol (mg/dL) | Avg Systolic BP (mmHg) | Avg Resting HR (bpm) | Condition Rate % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Never Smoked** | 4,263 | 42.63% | 0.00 | 0.00 | 194.40 | 122.00 | 74.02 | 58.41% |
| **Current Smoker** | 3,015 | 30.15% | 17.11 | 17.67 | **202.50** | **126.02** | **76.97** | 57.45% |
| **Former Smoker** | 2,722 | 27.22% | 0.00 | 16.18 | 194.60 | 121.94 | 74.16 | 56.94% |

- **Key Observation:** Current smokers exhibit elevated average **Total Cholesterol (+8.1 mg/dL)**, **Systolic BP (+4.0 mmHg)**, and **Resting Heart Rate (+2.95 bpm)** compared to Never Smoked patients. Notably, Former Smokers show biomarker averages nearly identical to Never Smoked patients.
- Among Current Smokers (n = 3,015), daily consumption averages **17.11 cigarettes/day** (median 15.0, IQR 9.0–23.0, max 45), with an average **14.88 pack-years** (median 9.45, max 117.0).

### 3.2 Organ-wise Health Condition Distribution
| Diagnosed Organ | With Condition | No Diagnosed Condition | Total Patients | Condition Rate % |
|---|---:|---:|---:|---:|
| **Lungs** | 1,956 | 836 | 2,792 | **70.06%** |
| **Heart** | 1,218 | 979 | 2,197 | 55.44% |
| **Liver** | 769 | 462 | 1,231 | 62.47% |
| **Kidneys** | 592 | 415 | 1,007 | 58.79% |
| **No Recorded Organ Condition** | 1,237 | 1,536 | 2,773 | 44.61% |
| **Total** | **5,772** | **4,228** | **10,000** | **57.72%** |

- **Lungs** is both the largest organ category (2,792 patients) and has the highest diagnosed condition rate (**70.06%**), driven by COPD (717), Reduced Lung Function (689), and Asthma (550).
- In `No Recorded Organ Condition`, the 1,237 diagnosed conditions are systemic/metabolic conditions: Hypertension (494), High Cholesterol (476), and Type 2 Diabetes (267).

### 3.3 Blood Pressure Risk Categories & Cholesterol
Using clinical thresholds (`High`: Systolic >= 130 or Diastolic >= 80; `Elevated`: Systolic 120–129 and Diastolic < 80; `Lower Range`: Systolic < 120 and Diastolic < 80):

| BP Risk Category | Patients | % Share | Avg Cholesterol (mg/dL) |
|---|---:|---:|---:|
| **Lower Range** | 2,500 | 25.00% | 195.35 |
| **Elevated** | 1,451 | 14.51% | 195.73 |
| **High** | 6,049 | 60.49% | 197.81 |

- **60.49%** of the cohort falls into the **High** BP risk category, and mean Total Cholesterol rises modestly from **195.35 mg/dL** (Lower Range) to **197.81 mg/dL** (High).

---

## 4. Patient Demographics & Smoking Exposure Patterns (Objective 4)

### 4.1 Current Smokers Across Age Groups
| Age Group | Total Patients | Current Smokers | Current Smoker % |
|---|---:|---:|---:|
| **18–29** | 1,774 | 508 | 28.64% |
| **30–44** | 2,213 | 668 | 30.19% |
| **45–59** | 2,279 | 715 | **31.37%** |
| **60+** | 3,734 | 1,124 | 30.10% |

- Current smoking prevalence is consistent across adult age groups (28.64%–31.37%), peaking slightly in the **45–59** group (31.37%), while the **60+** group represents the largest absolute count of current smokers (**1,124**).

### 4.2 Recorded Health Conditions Across Estimated Smoking Exposure
| Estimated Smoking Exposure | Total Patients | With Condition | Condition Rate % |
|---|---:|---:|---:|
| **No Exposure** (Never Smoked) | 4,263 | 2,490 | 58.41% |
| **Past Exposure** (Former Smoker) | 2,722 | 1,550 | 56.94% |
| **Light (1–9 cigs/day)** | 841 | 494 | 58.74% |
| **Moderate (10–19 cigs/day)** | 1,135 | 654 | 57.62% |
| **Heavy (20+ cigs/day)** | 1,039 | 584 | 56.21% |

- Across exposure tiers, recorded health condition prevalence remains tightly clustered between **56.21% and 58.74%**, indicating that in this cross-sectional dataset, categorical condition presence is distributed broadly across all exposure groups rather than concentrated solely in heavy smokers.

### 4.3 Regional & Gender Observations
- **Region:** Central has the highest current smoking rate (**32.19%**), while North has the highest recorded health condition rate (**59.75%**) and highest average cholesterol (**198.17 mg/dL**).
- **Gender:** Male (30.23% current smokers, 57.30% condition rate) and Female (30.30% current smokers, 58.08% condition rate) show nearly identical smoking and condition rates.

### 4.4 Numeric Correlations (Pearson *r*)
- `Age` vs `Years_Smoking`: **r = 0.341** (moderate positive)
- `Cigarettes_Per_Day` vs `Years_Smoking`: **r = 0.305** (moderate positive)
- `Age` vs `Systolic_BP_mmHg`: **r = 0.230** (weak-to-moderate positive)
- `Age` vs `Total_Cholesterol_mg_dL`: **r = 0.118** (weak positive)
- `Cigarettes_Per_Day` vs `Total_Cholesterol_mg_dL`: **r = 0.097**; vs `Resting_Heart_Rate_bpm`: **r = 0.095**; vs `Systolic_BP_mmHg`: **r = 0.086**
