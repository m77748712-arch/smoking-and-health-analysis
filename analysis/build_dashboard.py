"""Build the interactive LibreOffice Calc Dashboard workbook (.xlsx -> .ods)
for the Sapphire IQ Smoking and Health Analysis project.
"""

from pathlib import Path
import pandas as pd
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.chart import BarChart, PieChart, Reference
from openpyxl.chart.label import DataLabelList

PROJECT_DIR = Path(__file__).resolve().parent.parent
RAW_CSV = PROJECT_DIR / "data" / "Smoking_Health_Analysis.csv"
CLEAN_CSV = PROJECT_DIR / "data" / "Smoking_Health_Analysis_Cleaned.csv"
OUT_XLSX = PROJECT_DIR / "analysis" / "Smoking_Health_Analysis_Dashboard.xlsx"

# Color Palette (Sapphire IQ Healthcare Theme)
NAVY = "1B365D"
SAPPHIRE = "2B5B84"
TEAL = "008080"
LIGHT_BG = "F4F7FA"
CARD_BG = "FFFFFF"
ACCENT_BLUE = "E8F1F8"
ACCENT_TEAL = "E6F4F1"
ACCENT_AMBER = "FFF4E5"
ACCENT_RED = "FDECEA"
BORDER_GRAY = "D0D7DE"
TEXT_DARK = "1F2937"
TEXT_MUTED = "4B5563"

FONT_FAMILY = "Liberation Sans"

THIN_SIDE = Side(style="thin", color=BORDER_GRAY)
MED_NAVY = Side(style="medium", color=NAVY)
CARD_BORDER = Border(left=THIN_SIDE, right=THIN_SIDE, top=THIN_SIDE, bottom=THIN_SIDE)
HEADER_BORDER = Border(bottom=MED_NAVY)


def style_range(ws, min_col, min_row, max_col, max_row, font=None, fill=None, alignment=None, border=None, num_format=None):
    for row in ws.iter_rows(min_row=min_row, max_row=max_row, min_col=min_col, max_col=max_col):
        for cell in row:
            if font:
                cell.font = font
            if fill:
                cell.fill = fill
            if alignment:
                cell.alignment = alignment
            if border:
                cell.border = border
            if num_format:
                cell.number_format = num_format


def build_workbook() -> None:
    raw_df = pd.read_csv(RAW_CSV)
    clean_df = pd.read_csv(CLEAN_CSV)
    n_rows = len(clean_df)
    last_row = n_rows + 1  # 10001

    wb = openpyxl.Workbook()
    # Remove default sheet later or rename it to Dashboard
    ws_dash = wb.active
    ws_dash.title = "Dashboard"
    ws_piv = wb.create_sheet("Pivot_Summaries")
    ws_clean = wb.create_sheet("Cleaned_Data")
    ws_orig = wb.create_sheet("Original_Data")
    ws_dict = wb.create_sheet("Data_Dictionary")

    # =========================================================================
    # 1. ORIGINAL DATA SHEET (Preserved raw dataset)
    # =========================================================================
    ws_orig.views.sheetView[0].showGridLines = True
    ws_orig.append(list(raw_df.columns))
    for row in raw_df.itertuples(index=False, name=None):
        ws_orig.append(list(row))

    style_range(
        ws_orig, 1, 1, len(raw_df.columns), 1,
        font=Font(name=FONT_FAMILY, size=10, bold=True, color="FFFFFF"),
        fill=PatternFill("solid", fgColor=NAVY),
        alignment=Alignment(horizontal="center", vertical="center", wrap_text=True),
    )
    ws_orig.row_dimensions[1].height = 28
    ws_orig.freeze_panes = "A2"
    ws_orig.auto_filter.ref = f"A1:{get_column_letter(len(raw_df.columns))}{last_row}"
    for idx, col in enumerate(raw_df.columns, 1):
        ws_orig.column_dimensions[get_column_letter(idx)].width = max(len(col) + 4, 15)

    # =========================================================================
    # 2. CLEANED DATA SHEET (With live Calc formulas for derived columns!)
    # =========================================================================
    ws_clean.views.sheetView[0].showGridLines = True
    clean_headers = list(clean_df.columns)
    ws_clean.append(clean_headers)

    # Column indices in Cleaned_Data (1-based):
    # A:Patient_ID(1), B:Age(2), C:Gender(3), D:Region(4), E:Diagnosis_Date(5),
    # F:Smoking_Status(6), G:Cigarettes_Per_Day(7), H:Years_Smoking(8),
    # I:Diagnosed_Organ(9), J:Health_Condition(10), K:Total_Cholesterol_mg_dL(11),
    # L:Systolic_BP_mmHg(12), M:Diastolic_BP_mmHg(13), N:BMI(14), O:Resting_Heart_Rate_bpm(15),
    # P:Diagnosis_Year(16), Q:Age_Group(17), R:BP_Risk_Category(18),
    # S:Estimated_Smoking_Exposure(19), T:Pack_Years(20), U:Has_Organ_Category(21),
    # V:Has_Health_Condition(22), W:BP_Validity_Flag(23)

    for r_idx, row in enumerate(clean_df.itertuples(index=False, name=None), start=2):
        row_list = list(row[:16])  # A..P values
        # Live Calc/Excel formulas for derived columns Q..W
        row_list.append(f'=IF(B{r_idx}<=29,"18-29",IF(B{r_idx}<=44,"30-44",IF(B{r_idx}<=59,"45-59","60+")))')
        row_list.append(f'=IF(OR(L{r_idx}>=130,M{r_idx}>=80),"High",IF(L{r_idx}>=120,"Elevated","Lower Range"))')
        row_list.append(
            f'=IF(F{r_idx}="Never Smoked","No Exposure",'
            f'IF(F{r_idx}="Former Smoker","Past Exposure",'
            f'IF(G{r_idx}<10,"Light (1-9/day)",IF(G{r_idx}<20,"Moderate (10-19/day)","Heavy (20+/day)"))))'
        )
        row_list.append(f'=IF(F{r_idx}="Current Smoker",ROUND((G{r_idx}/20)*H{r_idx},2),0)')
        row_list.append(f'=IF(I{r_idx}<>"No Recorded Organ Condition","Yes","No")')
        row_list.append(f'=IF(J{r_idx}<>"No Diagnosed Condition","Yes","No")')
        row_list.append(f'=IF(L{r_idx}<=M{r_idx},"Anomalous (Systolic <= Diastolic)","Valid")')
        ws_clean.append(row_list)

    style_range(
        ws_clean, 1, 1, len(clean_headers), 1,
        font=Font(name=FONT_FAMILY, size=10, bold=True, color="FFFFFF"),
        fill=PatternFill("solid", fgColor=SAPPHIRE),
        alignment=Alignment(horizontal="center", vertical="center", wrap_text=True),
    )
    ws_clean.row_dimensions[1].height = 28
    ws_clean.freeze_panes = "A2"
    ws_clean.auto_filter.ref = f"A1:{get_column_letter(len(clean_headers))}{last_row}"
    for idx, col in enumerate(clean_headers, 1):
        ws_clean.column_dimensions[get_column_letter(idx)].width = max(len(col) + 4, 16)

    # =========================================================================
    # 3. PIVOT SUMMARIES SHEET (100% Formula-Driven Summary Tables + Histograms)
    # =========================================================================
    ws_piv.views.sheetView[0].showGridLines = True
    ws_piv["A1"] = "SMOKING & HEALTH ANALYSIS — FORMULA-DRIVEN SUMMARY & PIVOT TABLES"
    ws_piv["A1"].font = Font(name=FONT_FAMILY, size=14, bold=True, color=NAVY)
    ws_piv["A2"] = "All metrics are dynamically linked to Cleaned_Data via COUNTIFS / AVERAGEIFS / SUMIFS."
    ws_piv["A2"].font = Font(name=FONT_FAMILY, size=10, italic=True, color=TEXT_MUTED)

    cd = "Cleaned_Data"
    rng_ss = f"{cd}!$F$2:$F${last_row}"
    rng_cigs = f"{cd}!$G$2:$G${last_row}"
    rng_yrs = f"{cd}!$H$2:$H${last_row}"
    rng_org = f"{cd}!$I$2:$I${last_row}"
    rng_hc = f"{cd}!$J$2:$J${last_row}"
    rng_chol = f"{cd}!$K$2:$K${last_row}"
    rng_sbp = f"{cd}!$L$2:$L${last_row}"
    rng_dbp = f"{cd}!$M$2:$M${last_row}"
    rng_bmi = f"{cd}!$N$2:$N${last_row}"
    rng_rhr = f"{cd}!$O$2:$O${last_row}"
    rng_age = f"{cd}!$B$2:$B${last_row}"
    rng_gen = f"{cd}!$C$2:$C${last_row}"
    rng_reg = f"{cd}!$D$2:$D${last_row}"
    rng_agegrp = f"{cd}!$Q$2:$Q${last_row}"
    rng_bprisk = f"{cd}!$R$2:$R${last_row}"
    rng_exp = f"{cd}!$S$2:$S${last_row}"
    rng_hasorg = f"{cd}!$U$2:$U${last_row}"
    rng_hashc = f"{cd}!$V$2:$V${last_row}"

    def write_table_header(ws, row_idx, headers, start_col=1):
        for offset, h in enumerate(headers):
            c = ws.cell(row=row_idx, column=start_col + offset, value=h)
            c.font = Font(name=FONT_FAMILY, size=10, bold=True, color="FFFFFF")
            c.fill = PatternFill("solid", fgColor=NAVY)
            c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            c.border = CARD_BORDER
        ws.row_dimensions[row_idx].height = 24

    # --- Table 1: Smoking Status Summary (Rows 4..8) ---
    ws_piv["A4"] = "1. Smoking Status Distribution & Health Indicators (Objectives 3.1 & 3.3)"
    ws_piv["A4"].font = Font(name=FONT_FAMILY, size=11, bold=True, color=SAPPHIRE)
    t1_headers = [
        "Smoking Status", "Patients", "% Share", "Avg Cigs/Day",
        "Avg Years Smoking", "Avg Cholesterol (mg/dL)", "Avg Systolic BP",
        "Avg Resting HR", "With Condition", "Condition Rate %"
    ]
    write_table_header(ws_piv, 5, t1_headers)
    statuses = ["Never Smoked", "Current Smoker", "Former Smoker"]
    for i, st in enumerate(statuses, start=6):
        ws_piv.cell(i, 1, st)
        ws_piv.cell(i, 2, f'=COUNTIF({rng_ss}, A{i})')
        ws_piv.cell(i, 3, f'=B{i}/$B$9')
        ws_piv.cell(i, 4, f'=AVERAGEIF({rng_ss}, A{i}, {rng_cigs})')
        ws_piv.cell(i, 5, f'=AVERAGEIF({rng_ss}, A{i}, {rng_yrs})')
        ws_piv.cell(i, 6, f'=AVERAGEIF({rng_ss}, A{i}, {rng_chol})')
        ws_piv.cell(i, 7, f'=AVERAGEIF({rng_ss}, A{i}, {rng_sbp})')
        ws_piv.cell(i, 8, f'=AVERAGEIF({rng_ss}, A{i}, {rng_rhr})')
        ws_piv.cell(i, 9, f'=COUNTIFS({rng_ss}, A{i}, {rng_hashc}, "Yes")')
        ws_piv.cell(i, 10, f'=I{i}/B{i}')
    # Total row 9
    ws_piv.cell(9, 1, "Total / Overall")
    ws_piv.cell(9, 2, "=SUM(B6:B8)")
    ws_piv.cell(9, 3, "=SUM(C6:C8)")
    ws_piv.cell(9, 4, f"=AVERAGE({rng_cigs})")
    ws_piv.cell(9, 5, f"=AVERAGE({rng_yrs})")
    ws_piv.cell(9, 6, f"=AVERAGE({rng_chol})")
    ws_piv.cell(9, 7, f"=AVERAGE({rng_sbp})")
    ws_piv.cell(9, 8, f"=AVERAGE({rng_rhr})")
    ws_piv.cell(9, 9, "=SUM(I6:I8)")
    ws_piv.cell(9, 10, "=I9/B9")
    style_range(ws_piv, 1, 6, 10, 9, font=Font(name=FONT_FAMILY, size=10), border=CARD_BORDER)
    style_range(ws_piv, 1, 9, 10, 9, font=Font(name=FONT_FAMILY, size=10, bold=True), fill=PatternFill("solid", fgColor=ACCENT_BLUE), border=CARD_BORDER)
    for r in range(6, 10):
        ws_piv.cell(r, 2).number_format = "#,##0"
        ws_piv.cell(r, 3).number_format = "0.0%"
        ws_piv.cell(r, 4).number_format = "0.00"
        ws_piv.cell(r, 5).number_format = "0.0"
        ws_piv.cell(r, 6).number_format = "0.0"
        ws_piv.cell(r, 7).number_format = "0.0"
        ws_piv.cell(r, 8).number_format = "0.0"
        ws_piv.cell(r, 9).number_format = "#,##0"
        ws_piv.cell(r, 10).number_format = "0.0%"

    # --- Table 2: Organ-wise Health Condition Distribution (Rows 11..18) ---
    ws_piv["A11"] = "2. Organ-wise Health Condition Distribution (Objective 3.2)"
    ws_piv["A11"].font = Font(name=FONT_FAMILY, size=11, bold=True, color=SAPPHIRE)
    write_table_header(ws_piv, 12, ["Diagnosed Organ", "With Condition", "No Diagnosed Condition", "Total Patients", "Condition Rate %"])
    organs = ["Lungs", "Heart", "Liver", "Kidneys", "No Recorded Organ Condition"]
    for i, org in enumerate(organs, start=13):
        ws_piv.cell(i, 1, org)
        ws_piv.cell(i, 2, f'=COUNTIFS({rng_org}, A{i}, {rng_hashc}, "Yes")')
        ws_piv.cell(i, 3, f'=COUNTIFS({rng_org}, A{i}, {rng_hashc}, "No")')
        ws_piv.cell(i, 4, f'=B{i}+C{i}')
        ws_piv.cell(i, 5, f'=B{i}/D{i}')
    ws_piv.cell(18, 1, "Total")
    ws_piv.cell(18, 2, "=SUM(B13:B17)")
    ws_piv.cell(18, 3, "=SUM(C13:C17)")
    ws_piv.cell(18, 4, "=SUM(D13:D17)")
    ws_piv.cell(18, 5, "=B18/D18")
    style_range(ws_piv, 1, 13, 5, 18, font=Font(name=FONT_FAMILY, size=10), border=CARD_BORDER)
    style_range(ws_piv, 1, 18, 5, 18, font=Font(name=FONT_FAMILY, size=10, bold=True), fill=PatternFill("solid", fgColor=ACCENT_BLUE), border=CARD_BORDER)
    for r in range(13, 19):
        for c in (2, 3, 4):
            ws_piv.cell(r, c).number_format = "#,##0"
        ws_piv.cell(r, 5).number_format = "0.0%"

    # --- Table 3: BP Risk Category vs Cholesterol (Rows 20..25) ---
    ws_piv["A20"] = "3. Average Cholesterol Across BP Risk Categories (Objective 3.4)"
    ws_piv["A20"].font = Font(name=FONT_FAMILY, size=11, bold=True, color=SAPPHIRE)
    write_table_header(ws_piv, 21, ["BP Risk Category", "Patients", "% Share", "Avg Cholesterol (mg/dL)", "Avg Systolic BP", "Avg Diastolic BP"])
    bp_cats = ["Lower Range", "Elevated", "High"]
    for i, bpc in enumerate(bp_cats, start=22):
        ws_piv.cell(i, 1, bpc)
        ws_piv.cell(i, 2, f'=COUNTIF({rng_bprisk}, A{i})')
        ws_piv.cell(i, 3, f'=B{i}/$B$25')
        ws_piv.cell(i, 4, f'=AVERAGEIF({rng_bprisk}, A{i}, {rng_chol})')
        ws_piv.cell(i, 5, f'=AVERAGEIF({rng_bprisk}, A{i}, {rng_sbp})')
        ws_piv.cell(i, 6, f'=AVERAGEIF({rng_bprisk}, A{i}, {rng_dbp})')
    ws_piv.cell(25, 1, "Total / Overall")
    ws_piv.cell(25, 2, "=SUM(B22:B24)")
    ws_piv.cell(25, 3, "=SUM(C22:C24)")
    ws_piv.cell(25, 4, f"=AVERAGE({rng_chol})")
    ws_piv.cell(25, 5, f"=AVERAGE({rng_sbp})")
    ws_piv.cell(25, 6, f"=AVERAGE({rng_dbp})")
    style_range(ws_piv, 1, 22, 6, 25, font=Font(name=FONT_FAMILY, size=10), border=CARD_BORDER)
    style_range(ws_piv, 1, 25, 6, 25, font=Font(name=FONT_FAMILY, size=10, bold=True), fill=PatternFill("solid", fgColor=ACCENT_BLUE), border=CARD_BORDER)
    for r in range(22, 26):
        ws_piv.cell(r, 2).number_format = "#,##0"
        ws_piv.cell(r, 3).number_format = "0.0%"
        ws_piv.cell(r, 4).number_format = "0.0"
        ws_piv.cell(r, 5).number_format = "0.0"
        ws_piv.cell(r, 6).number_format = "0.0"

    # --- Table 4: Age Group vs Current Smokers (Rows 27..33) ---
    ws_piv["A27"] = "4. Current Smokers Across Age Groups (Objective 4.1)"
    ws_piv["A27"].font = Font(name=FONT_FAMILY, size=11, bold=True, color=SAPPHIRE)
    write_table_header(ws_piv, 28, ["Age Group", "Total Patients", "Current Smokers", "Current Smoker %", "With Condition", "Condition Rate %"])
    age_grps = ["18-29", "30-44", "45-59", "60+"]
    for i, ag in enumerate(age_grps, start=29):
        ws_piv.cell(i, 1, ag)
        ws_piv.cell(i, 2, f'=COUNTIF({rng_agegrp}, A{i})')
        ws_piv.cell(i, 3, f'=COUNTIFS({rng_agegrp}, A{i}, {rng_ss}, "Current Smoker")')
        ws_piv.cell(i, 4, f'=C{i}/B{i}')
        ws_piv.cell(i, 5, f'=COUNTIFS({rng_agegrp}, A{i}, {rng_hashc}, "Yes")')
        ws_piv.cell(i, 6, f'=E{i}/B{i}')
    ws_piv.cell(33, 1, "Total")
    ws_piv.cell(33, 2, "=SUM(B29:B32)")
    ws_piv.cell(33, 3, "=SUM(C29:C32)")
    ws_piv.cell(33, 4, "=C33/B33")
    ws_piv.cell(33, 5, "=SUM(E29:E32)")
    ws_piv.cell(33, 6, "=E33/B33")
    style_range(ws_piv, 1, 29, 6, 33, font=Font(name=FONT_FAMILY, size=10), border=CARD_BORDER)
    style_range(ws_piv, 1, 33, 6, 33, font=Font(name=FONT_FAMILY, size=10, bold=True), fill=PatternFill("solid", fgColor=ACCENT_BLUE), border=CARD_BORDER)
    for r in range(29, 34):
        ws_piv.cell(r, 2).number_format = "#,##0"
        ws_piv.cell(r, 3).number_format = "#,##0"
        ws_piv.cell(r, 4).number_format = "0.0%"
        ws_piv.cell(r, 5).number_format = "#,##0"
        ws_piv.cell(r, 6).number_format = "0.0%"

    # --- Table 5: Estimated Smoking Exposure vs Recorded Health Conditions (Rows 35..42) ---
    ws_piv["A35"] = "5. Recorded Health Conditions Across Estimated Smoking Exposure (Objective 4.2)"
    ws_piv["A35"].font = Font(name=FONT_FAMILY, size=11, bold=True, color=SAPPHIRE)
    write_table_header(ws_piv, 36, ["Smoking Exposure Level", "With Condition", "No Diagnosed Condition", "Total Patients", "Condition Rate %"])
    exp_lvls = ["No Exposure", "Past Exposure", "Light (1-9/day)", "Moderate (10-19/day)", "Heavy (20+/day)"]
    for i, el in enumerate(exp_lvls, start=37):
        ws_piv.cell(i, 1, el)
        ws_piv.cell(i, 2, f'=COUNTIFS({rng_exp}, A{i}, {rng_hashc}, "Yes")')
        ws_piv.cell(i, 3, f'=COUNTIFS({rng_exp}, A{i}, {rng_hashc}, "No")')
        ws_piv.cell(i, 4, f'=B{i}+C{i}')
        ws_piv.cell(i, 5, f'=B{i}/D{i}')
    ws_piv.cell(42, 1, "Total")
    ws_piv.cell(42, 2, "=SUM(B37:B41)")
    ws_piv.cell(42, 3, "=SUM(C37:C41)")
    ws_piv.cell(42, 4, "=SUM(D37:D41)")
    ws_piv.cell(42, 5, "=B42/D42")
    style_range(ws_piv, 1, 37, 5, 42, font=Font(name=FONT_FAMILY, size=10), border=CARD_BORDER)
    style_range(ws_piv, 1, 42, 5, 42, font=Font(name=FONT_FAMILY, size=10, bold=True), fill=PatternFill("solid", fgColor=ACCENT_BLUE), border=CARD_BORDER)
    for r in range(37, 43):
        for c in (2, 3, 4):
            ws_piv.cell(r, c).number_format = "#,##0"
        ws_piv.cell(r, 5).number_format = "0.0%"

    # --- Table 6: Gender & Region Breakdown (Rows 44..55) ---
    ws_piv["A44"] = "6. Region-wise & Gender-wise Patient Overview"
    ws_piv["A44"].font = Font(name=FONT_FAMILY, size=11, bold=True, color=SAPPHIRE)
    write_table_header(ws_piv, 45, ["Region", "Total Patients", "Current Smokers", "Smoker %", "Avg Cholesterol", "Condition Rate %"])
    regions = ["North", "West", "South", "East", "Central"]
    for i, reg in enumerate(regions, start=46):
        ws_piv.cell(i, 1, reg)
        ws_piv.cell(i, 2, f'=COUNTIF({rng_reg}, A{i})')
        ws_piv.cell(i, 3, f'=COUNTIFS({rng_reg}, A{i}, {rng_ss}, "Current Smoker")')
        ws_piv.cell(i, 4, f'=C{i}/B{i}')
        ws_piv.cell(i, 5, f'=AVERAGEIF({rng_reg}, A{i}, {rng_chol})')
        ws_piv.cell(i, 6, f'=COUNTIFS({rng_reg}, A{i}, {rng_hashc}, "Yes")/B{i}')
    style_range(ws_piv, 1, 46, 6, 50, font=Font(name=FONT_FAMILY, size=10), border=CARD_BORDER)
    for r in range(46, 51):
        ws_piv.cell(r, 2).number_format = "#,##0"
        ws_piv.cell(r, 3).number_format = "#,##0"
        ws_piv.cell(r, 4).number_format = "0.0%"
        ws_piv.cell(r, 5).number_format = "0.0"
        ws_piv.cell(r, 6).number_format = "0.0%"

    # --- Table 7: Cholesterol & Age Histogram Bins (Cols H..K, Rows 11..27) ---
    ws_piv["H11"] = "7. Age Distribution Histogram Bins"
    ws_piv["H11"].font = Font(name=FONT_FAMILY, size=11, bold=True, color=SAPPHIRE)
    write_table_header(ws_piv, 12, ["Age Bin", "Patients"], start_col=8)
    age_bins = [
        ("18-24", f'=COUNTIFS({rng_age},">=18",{rng_age},"<=24")'),
        ("25-34", f'=COUNTIFS({rng_age},">=25",{rng_age},"<=34")'),
        ("35-44", f'=COUNTIFS({rng_age},">=35",{rng_age},"<=44")'),
        ("45-54", f'=COUNTIFS({rng_age},">=45",{rng_age},"<=54")'),
        ("55-64", f'=COUNTIFS({rng_age},">=55",{rng_age},"<=64")'),
        ("65-74", f'=COUNTIFS({rng_age},">=65",{rng_age},"<=74")'),
        ("75-85", f'=COUNTIFS({rng_age},">=75",{rng_age},"<=85")'),
    ]
    for idx_b, (lbl, formula) in enumerate(age_bins, start=13):
        ws_piv.cell(idx_b, 8, lbl)
        ws_piv.cell(idx_b, 9, formula)
        ws_piv.cell(idx_b, 9).number_format = "#,##0"
    style_range(ws_piv, 8, 13, 9, 19, font=Font(name=FONT_FAMILY, size=10), border=CARD_BORDER)

    ws_piv["H21"] = "8. Total Cholesterol Histogram Bins"
    ws_piv["H21"].font = Font(name=FONT_FAMILY, size=11, bold=True, color=SAPPHIRE)
    write_table_header(ws_piv, 22, ["Cholesterol Bin (mg/dL)", "Patients"], start_col=8)
    chol_bins = [
        ("<150", f'=COUNTIF({rng_chol},"<150")'),
        ("150-179", f'=COUNTIFS({rng_chol},">=150",{rng_chol},"<=179")'),
        ("180-199", f'=COUNTIFS({rng_chol},">=180",{rng_chol},"<=199")'),
        ("200-219", f'=COUNTIFS({rng_chol},">=200",{rng_chol},"<=219")'),
        ("220-239", f'=COUNTIFS({rng_chol},">=220",{rng_chol},"<=239")'),
        ("240+", f'=COUNTIF({rng_chol},">=240")'),
    ]
    for idx_b, (lbl, formula) in enumerate(chol_bins, start=23):
        ws_piv.cell(idx_b, 8, lbl)
        ws_piv.cell(idx_b, 9, formula)
        ws_piv.cell(idx_b, 9).number_format = "#,##0"
    style_range(ws_piv, 8, 23, 9, 28, font=Font(name=FONT_FAMILY, size=10), border=CARD_BORDER)

    # Add Histogram Charts on Pivot_Summaries
    hist_age = BarChart()
    hist_age.type = "col"
    hist_age.title = "Age Distribution Histogram"
    hist_age.y_axis.title = "Patients"
    hist_age.x_axis.title = "Age Bin"
    hist_age.legend = None
    hist_age.gapWidth = 10
    hist_age.add_data(Reference(ws_piv, min_col=9, min_row=12, max_row=19), titles_from_data=True)
    hist_age.set_categories(Reference(ws_piv, min_col=8, min_row=13, max_row=19))
    hist_age.series[0].graphicalProperties.solidFill = SAPPHIRE
    hist_age.width = 14
    hist_age.height = 8
    ws_piv.add_chart(hist_age, "H30")

    hist_chol = BarChart()
    hist_chol.type = "col"
    hist_chol.title = "Total Cholesterol Distribution Histogram"
    hist_chol.y_axis.title = "Patients"
    hist_chol.x_axis.title = "Cholesterol (mg/dL)"
    hist_chol.legend = None
    hist_chol.gapWidth = 10
    hist_chol.add_data(Reference(ws_piv, min_col=9, min_row=22, max_row=28), titles_from_data=True)
    hist_chol.set_categories(Reference(ws_piv, min_col=8, min_row=23, max_row=28))
    hist_chol.series[0].graphicalProperties.solidFill = TEAL
    hist_chol.width = 14
    hist_chol.height = 8
    ws_piv.add_chart(hist_chol, "H46")

    for col_idx, w in enumerate([28, 15, 16, 16, 18, 20, 16, 22, 14, 16], start=1):
        ws_piv.column_dimensions[get_column_letter(col_idx)].width = w

    # =========================================================================
    # 4. DASHBOARD SHEET (Executive Layout + Interactive Filters + Linked KPIs)
    # =========================================================================
    ws_dash.views.sheetView[0].showGridLines = False
    ws_dash.page_setup.orientation = ws_dash.ORIENTATION_LANDSCAPE
    ws_dash.page_setup.paperSize = ws_dash.PAPERSIZE_A3
    ws_dash.sheet_properties.pageSetUpPr.fitToPage = True
    ws_dash.page_setup.fitToWidth = 1
    ws_dash.page_setup.fitToHeight = 1

    # Set clean column widths A..R (18 cols)
    for col_idx in range(1, 19):
        ws_dash.column_dimensions[get_column_letter(col_idx)].width = 13.5

    # Fill background
    style_range(ws_dash, 1, 1, 18, 46, fill=PatternFill("solid", fgColor=LIGHT_BG))
    ws_dash.print_area = "A1:R46"

    # --- Header Banner (Rows 1..2) ---
    ws_dash.merge_cells("A1:R1")
    ws_dash["A1"] = "SAPPHIRE IQ  |  SMOKING & HEALTH ANALYSIS DASHBOARD"
    style_range(
        ws_dash, 1, 1, 18, 1,
        font=Font(name=FONT_FAMILY, size=18, bold=True, color="FFFFFF"),
        fill=PatternFill("solid", fgColor=NAVY),
        alignment=Alignment(horizontal="left", vertical="center", indent=1),
    )
    ws_dash.row_dimensions[1].height = 34

    ws_dash.merge_cells("A2:R2")
    ws_dash["A2"] = "Healthcare Analytics Report  •  Patient Cohort (n = 10,000, Jan 2021 – Sep 2026)  •  Exploratory Analysis (Non-Causal)"
    style_range(
        ws_dash, 1, 2, 18, 2,
        font=Font(name=FONT_FAMILY, size=10, italic=True, color="E5E7EB"),
        fill=PatternFill("solid", fgColor=SAPPHIRE),
        alignment=Alignment(horizontal="left", vertical="center", indent=1),
    )
    ws_dash.row_dimensions[2].height = 20

    # --- Interactive Filter Bar (Row 4) ---
    ws_dash.row_dimensions[3].height = 8
    ws_dash.row_dimensions[4].height = 24
    ws_dash["A4"] = "INTERACTIVE FILTERS:"
    ws_dash["A4"].font = Font(name=FONT_FAMILY, size=10, bold=True, color=NAVY)
    ws_dash.merge_cells("A4:B4")
    ws_dash["A4"].alignment = Alignment(horizontal="left", vertical="center", indent=1)

    # Filter 1: Region (C4 label, D4 dropdown)
    ws_dash["C4"] = "Region:"
    ws_dash["C4"].font = Font(name=FONT_FAMILY, size=10, bold=True, color=TEXT_DARK)
    ws_dash["C4"].alignment = Alignment(horizontal="right", vertical="center")
    ws_dash["D4"] = "All"
    ws_dash["D4"].font = Font(name=FONT_FAMILY, size=10, bold=True, color=NAVY)
    ws_dash["D4"].fill = PatternFill("solid", fgColor=CARD_BG)
    ws_dash["D4"].alignment = Alignment(horizontal="center", vertical="center")
    ws_dash["D4"].border = CARD_BORDER

    # Filter 2: Gender (E4 label, F4 dropdown)
    ws_dash["E4"] = "Gender:"
    ws_dash["E4"].font = Font(name=FONT_FAMILY, size=10, bold=True, color=TEXT_DARK)
    ws_dash["E4"].alignment = Alignment(horizontal="right", vertical="center")
    ws_dash["F4"] = "All"
    ws_dash["F4"].font = Font(name=FONT_FAMILY, size=10, bold=True, color=NAVY)
    ws_dash["F4"].fill = PatternFill("solid", fgColor=CARD_BG)
    ws_dash["F4"].alignment = Alignment(horizontal="center", vertical="center")
    ws_dash["F4"].border = CARD_BORDER

    # Filter 3: Age Group (G4 label, H4 dropdown)
    ws_dash["G4"] = "Age Group:"
    ws_dash["G4"].font = Font(name=FONT_FAMILY, size=10, bold=True, color=TEXT_DARK)
    ws_dash["G4"].alignment = Alignment(horizontal="right", vertical="center")
    ws_dash["H4"] = "All"
    ws_dash["H4"].font = Font(name=FONT_FAMILY, size=10, bold=True, color=NAVY)
    ws_dash["H4"].fill = PatternFill("solid", fgColor=CARD_BG)
    ws_dash["H4"].alignment = Alignment(horizontal="center", vertical="center")
    ws_dash["H4"].border = CARD_BORDER

    ws_dash.merge_cells("I4:R4")
    ws_dash["I4"] = "Tip: Use dropdowns in D4, F4, H4 to dynamically filter all KPI cards below."
    ws_dash["I4"].font = Font(name=FONT_FAMILY, size=9, italic=True, color=TEXT_MUTED)
    ws_dash["I4"].alignment = Alignment(horizontal="left", vertical="center", indent=1)

    dv_reg = DataValidation(type="list", formula1='"All,North,West,South,East,Central"', allow_blank=False)
    dv_gen = DataValidation(type="list", formula1='"All,Male,Female,Other"', allow_blank=False)
    dv_age = DataValidation(type="list", formula1='"All,18-29,30-44,45-59,60+"', allow_blank=False)
    ws_dash.add_data_validation(dv_reg)
    ws_dash.add_data_validation(dv_gen)
    ws_dash.add_data_validation(dv_age)
    dv_reg.add(ws_dash["D4"])
    dv_gen.add(ws_dash["F4"])
    dv_age.add(ws_dash["H4"])

    # Filter criteria expressions for COUNTIFS / AVERAGEIFS
    f_reg = 'IF($D$4="All","*",$D$4)'
    f_gen = 'IF($F$4="All","*",$F$4)'
    f_age = 'IF($H$4="All","*",$H$4)'

    # --- KPI Cards Row (Rows 6..8) ---
    ws_dash.row_dimensions[5].height = 8
    ws_dash.row_dimensions[6].height = 20
    ws_dash.row_dimensions[7].height = 30
    ws_dash.row_dimensions[8].height = 18

    kpis = [
        ("A", "C", "TOTAL PATIENTS",
         f'=COUNTIFS({rng_reg},{f_reg},{rng_gen},{f_gen},{rng_agegrp},{f_age})',
         "#,##0", '="100.0% of Filtered Cohort"', ACCENT_BLUE, NAVY),
        ("D", "F", "CURRENT SMOKERS",
         f'=COUNTIFS({rng_reg},{f_reg},{rng_gen},{f_gen},{rng_agegrp},{f_age},{rng_ss},"Current Smoker")',
         "#,##0", '=TEXT(D7/A7,"0.0%")&" of Filtered Cohort"', ACCENT_AMBER, "B45309"),
        ("G", "I", "RECORDED ORGAN CATEGORY",
         f'=COUNTIFS({rng_reg},{f_reg},{rng_gen},{f_gen},{rng_agegrp},{f_age},{rng_hasorg},"Yes")',
         "#,##0", '=TEXT(G7/A7,"0.0%")&" of Filtered Cohort"', ACCENT_TEAL, TEAL),
        ("J", "L", "RECORDED HEALTH CONDITION",
         f'=COUNTIFS({rng_reg},{f_reg},{rng_gen},{f_gen},{rng_agegrp},{f_age},{rng_hashc},"Yes")',
         "#,##0", '=TEXT(J7/A7,"0.0%")&" of Filtered Cohort"', ACCENT_RED, "B91C1C"),
        ("M", "O", "AVG TOTAL CHOLESTEROL",
         f'=AVERAGEIFS({rng_chol},{rng_reg},{f_reg},{rng_gen},{f_gen},{rng_agegrp},{f_age})',
         '0.0" mg/dL"', '="Cohort Mean (Ref <200)"', ACCENT_BLUE, SAPPHIRE),
        ("P", "R", "HIGH BP RISK PATIENTS",
         f'=COUNTIFS({rng_reg},{f_reg},{rng_gen},{f_gen},{rng_agegrp},{f_age},{rng_bprisk},"High")',
         "#,##0", '=TEXT(P7/A7,"0.0%")&" (Sys>=130 or Dia>=80)"', ACCENT_RED, "991B1B"),
    ]

    for c_start, c_end, title, val_formula, num_fmt, sub_formula, bg_hex, fg_hex in kpis:
        ws_dash.merge_cells(f"{c_start}6:{c_end}6")
        ws_dash.merge_cells(f"{c_start}7:{c_end}7")
        ws_dash.merge_cells(f"{c_start}8:{c_end}8")

        c1 = openpyxl.utils.column_index_from_string(c_start)
        c2 = openpyxl.utils.column_index_from_string(c_end)

        ws_dash[f"{c_start}6"] = title
        ws_dash[f"{c_start}7"] = val_formula
        ws_dash[f"{c_start}8"] = sub_formula

        style_range(
            ws_dash, c1, 6, c2, 6,
            font=Font(name=FONT_FAMILY, size=9, bold=True, color=TEXT_MUTED),
            fill=PatternFill("solid", fgColor=bg_hex),
            alignment=Alignment(horizontal="center", vertical="center"),
            border=Border(top=Side(style="medium", color=fg_hex), left=THIN_SIDE, right=THIN_SIDE),
        )
        style_range(
            ws_dash, c1, 7, c2, 7,
            font=Font(name=FONT_FAMILY, size=18, bold=True, color=fg_hex),
            fill=PatternFill("solid", fgColor=CARD_BG),
            alignment=Alignment(horizontal="center", vertical="center"),
            border=Border(left=THIN_SIDE, right=THIN_SIDE),
            num_format=num_fmt,
        )
        style_range(
            ws_dash, c1, 8, c2, 8,
            font=Font(name=FONT_FAMILY, size=8, italic=True, color=TEXT_MUTED),
            fill=PatternFill("solid", fgColor=CARD_BG),
            alignment=Alignment(horizontal="center", vertical="center"),
            border=Border(bottom=THIN_SIDE, left=THIN_SIDE, right=THIN_SIDE),
        )

    # =========================================================================
    # 5. DASHBOARD CHARTS (6 Native Calc Charts in 2 Rows x 3 Columns)
    # =========================================================================
    # Chart 1: Smoking Status Distribution (Pie Chart) -> A10
    ch1 = PieChart()
    ch1.title = "Smoking Status Distribution (n = 10,000)"
    ch1.add_data(Reference(ws_piv, min_col=2, min_row=5, max_row=8), titles_from_data=True)
    ch1.set_categories(Reference(ws_piv, min_col=1, min_row=6, max_row=8))
    ch1.dataLabels = DataLabelList()
    ch1.dataLabels.showPercent = True
    ch1.dataLabels.showCatName = True
    ch1.dataLabels.showVal = False
    ch1.dataLabels.showSerName = False
    ch1.dataLabels.showLegendKey = False
    ch1.width = 14.0
    ch1.height = 8.8
    ws_dash.add_chart(ch1, "A10")

    # Chart 2: Avg Cholesterol by Smoking Status -> G10
    ch2 = BarChart()
    ch2.type = "col"
    ch2.title = "Avg Cholesterol (mg/dL) by Smoking Status"
    ch2.y_axis.title = "mg/dL"
    ch2.y_axis.scaling.min = 180
    ch2.y_axis.scaling.max = 210
    ch2.legend = None
    ch2.add_data(Reference(ws_piv, min_col=6, min_row=5, max_row=8), titles_from_data=True)
    ch2.set_categories(Reference(ws_piv, min_col=1, min_row=6, max_row=8))
    ch2.series[0].graphicalProperties.solidFill = SAPPHIRE
    ch2.dataLabels = DataLabelList()
    ch2.dataLabels.showVal = True
    ch2.dataLabels.showCatName = False
    ch2.dataLabels.showSerName = False
    ch2.dataLabels.showLegendKey = False
    ch2.width = 14.0
    ch2.height = 8.8
    ws_dash.add_chart(ch2, "G10")

    # Chart 3: Organ-wise Health Condition Distribution -> M10
    ch3 = BarChart()
    ch3.type = "bar"
    ch3.grouping = "stacked"
    ch3.overlap = 100
    ch3.title = "Organ-wise Health Condition Distribution"
    ch3.x_axis.title = "Patients"
    ch3.add_data(Reference(ws_piv, min_col=2, max_col=3, min_row=12, max_row=17), titles_from_data=True)
    ch3.set_categories(Reference(ws_piv, min_col=1, min_row=13, max_row=17))
    ch3.series[0].graphicalProperties.solidFill = "DC2626"
    ch3.series[1].graphicalProperties.solidFill = "93C5FD"
    ch3.width = 14.0
    ch3.height = 8.8
    ws_dash.add_chart(ch3, "M10")

    # Chart 4: Current Smokers Across Age Groups -> A29
    ch4 = BarChart()
    ch4.type = "col"
    ch4.title = "Total Patients vs Current Smokers by Age Group"
    ch4.y_axis.title = "Patients"
    ch4.add_data(Reference(ws_piv, min_col=2, max_col=3, min_row=28, max_row=32), titles_from_data=True)
    ch4.set_categories(Reference(ws_piv, min_col=1, min_row=29, max_row=32))
    ch4.series[0].graphicalProperties.solidFill = "94A3B8"
    ch4.series[1].graphicalProperties.solidFill = "D97706"
    ch4.width = 14.0
    ch4.height = 8.8
    ws_dash.add_chart(ch4, "A29")

    # Chart 5: Avg Cholesterol Across BP Risk Categories -> G29
    ch5 = BarChart()
    ch5.type = "col"
    ch5.title = "Avg Cholesterol Across BP Risk Categories"
    ch5.y_axis.title = "mg/dL"
    ch5.y_axis.scaling.min = 185
    ch5.y_axis.scaling.max = 205
    ch5.legend = None
    ch5.add_data(Reference(ws_piv, min_col=4, min_row=21, max_row=24), titles_from_data=True)
    ch5.set_categories(Reference(ws_piv, min_col=1, min_row=22, max_row=24))
    ch5.series[0].graphicalProperties.solidFill = TEAL
    ch5.dataLabels = DataLabelList()
    ch5.dataLabels.showVal = True
    ch5.dataLabels.showCatName = False
    ch5.dataLabels.showSerName = False
    ch5.dataLabels.showLegendKey = False
    ch5.width = 14.0
    ch5.height = 8.8
    ws_dash.add_chart(ch5, "G29")

    # Chart 6: Recorded Health Conditions Across Smoking Exposure -> M29
    ch6 = BarChart()
    ch6.type = "col"
    ch6.grouping = "stacked"
    ch6.overlap = 100
    ch6.title = "Health Conditions by Estimated Smoking Exposure"
    ch6.y_axis.title = "Patients"
    ch6.add_data(Reference(ws_piv, min_col=2, max_col=3, min_row=36, max_row=41), titles_from_data=True)
    ch6.set_categories(Reference(ws_piv, min_col=1, min_row=37, max_row=41))
    ch6.series[0].graphicalProperties.solidFill = "0D9488"
    ch6.series[1].graphicalProperties.solidFill = "CBD5E1"
    ch6.width = 14.0
    ch6.height = 8.8
    ws_dash.add_chart(ch6, "M29")

    # Footer note on Dashboard
    ws_dash.merge_cells("A46:R46")
    ws_dash["A46"] = "Note: 49 records with Systolic BP <= Diastolic BP are flagged in Cleaned_Data (BP_Validity_Flag). See Pivot_Summaries for histograms & regional tables."
    ws_dash["A46"].font = Font(name=FONT_FAMILY, size=8, italic=True, color=TEXT_MUTED)
    ws_dash["A46"].alignment = Alignment(horizontal="left", vertical="center", indent=1)

    # =========================================================================
    # 6. DATA DICTIONARY & NOTES SHEET
    # =========================================================================
    ws_dict.views.sheetView[0].showGridLines = True
    ws_dict["A1"] = "DATA DICTIONARY, DERIVED COLUMNS & CLEANING LOG"
    ws_dict["A1"].font = Font(name=FONT_FAMILY, size=14, bold=True, color=NAVY)
    dict_rows = [
        ["Column / Item", "Type", "Description / Formula / Cleaning Action"],
        ["Patient_ID", "String (ID)", "Unique patient identifier (PT00001–PT10000). 0 duplicates."],
        ["Age", "Integer", "Patient age in years (18–85, mean 51.25). 0 missing."],
        ["Gender", "Categorical", "Male (5,042), Female (4,769), Other (189)."],
        ["Region", "Categorical", "North (2,400), West (2,274), South (1,971), East (1,746), Central (1,609)."],
        ["Diagnosis_Date", "Date", "ISO date (2021-01-01 to 2026-09-30). 0 parse failures."],
        ["Smoking_Status", "Categorical", "Never Smoked (4,263), Current Smoker (3,015), Former Smoker (2,722)."],
        ["Cigarettes_Per_Day", "Integer", "0 for Never/Former; 1–45 (mean 17.11) for Current Smokers."],
        ["Years_Smoking", "Integer", "0 for Never Smoked; 1–54 for Current/Former Smokers."],
        ["Diagnosed_Organ", "Categorical", "Lungs, Heart, Liver, Kidneys, or No Recorded Organ Condition."],
        ["Health_Condition", "Categorical", "15 specific conditions or No Diagnosed Condition (4,228)."],
        ["Total_Cholesterol_mg_dL", "Integer", "Range 90–329 mg/dL, mean 196.89 mg/dL."],
        ["Systolic_BP_mmHg", "Integer", "Range 85–186 mmHg, mean 123.20 mmHg."],
        ["Diastolic_BP_mmHg", "Integer", "Range 50–124 mmHg, mean 77.43 mmHg."],
        ["BMI", "Float", "Body Mass Index (13.3–45.8, mean 26.53)."],
        ["Resting_Heart_Rate_bpm", "Integer", "Range 40–118 bpm, mean 74.95 bpm."],
        ["Age_Group (Derived)", "Formula", "18-29, 30-44, 45-59, 60+ (Objective 2.1)."],
        ["BP_Risk_Category (Derived)", "Formula", "High (Sys>=130 or Dia>=80), Elevated (Sys 120-129 & Dia<80), Lower Range (<120 & <80) (Objective 2.2)."],
        ["Estimated_Smoking_Exposure (Derived)", "Formula", "No Exposure, Past Exposure, Light (1-9/day), Moderate (10-19/day), Heavy (20+/day) (Objective 4.2)."],
        ["Pack_Years (Derived)", "Formula", "(Cigarettes_Per_Day / 20) * Years_Smoking for Current Smokers; 0 otherwise."],
        ["BP_Validity_Flag (Derived)", "Formula", "Flags 49 records where Systolic_BP_mmHg <= Diastolic_BP_mmHg while preserving cohort count = 10,000."],
    ]
    for r_i, r_vals in enumerate(dict_rows, start=3):
        for c_i, val in enumerate(r_vals, start=1):
            cell = ws_dict.cell(r_i, c_i, val)
            cell.border = CARD_BORDER
            if r_i == 3:
                cell.font = Font(name=FONT_FAMILY, size=10, bold=True, color="FFFFFF")
                cell.fill = PatternFill("solid", fgColor=NAVY)
            else:
                cell.font = Font(name=FONT_FAMILY, size=10)
    ws_dict.column_dimensions["A"].width = 34
    ws_dict.column_dimensions["B"].width = 18
    ws_dict.column_dimensions["C"].width = 85

    wb.save(OUT_XLSX)
    print(f"Workbook saved to: {OUT_XLSX}")


if __name__ == "__main__":
    build_workbook()
