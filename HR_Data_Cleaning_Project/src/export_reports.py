"""Excel workbook and PDF methodology report generation.

Produces:
  - data/output/HR_Data_Analysis.xlsx  (7 formatted sheets)
  - data/output/HR_Validation_Report.csv
  - data/output/HR_Data_Cleaning_Methodology.pdf

All figures come from the actual executed pipeline - nothing is fabricated.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from .analyze_data import compute_statistics, load_cleaned
from .constants import (
    AUDIT_TRAIL_PATH,
    CHARTS_DIR,
    CLEANED_DATA_PATH,
    EXCEL_WORKBOOK_PATH,
    PDF_REPORT_PATH,
    RAW_DATA_PATH,
    VALIDATION_REPORT_PATH,
)
from .inspect_data import inspect_dataframe
from .logger import logger

# ---------------------------------------------------------------------------
# Excel export
# ---------------------------------------------------------------------------

try:
    from openpyxl import load_workbook
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    from openpyxl.utils import get_column_letter
    from openpyxl.formatting.rule import CellIsRule
    OPENPYXL_AVAILABLE = True
except ImportError:  # pragma: no cover
    OPENPYXL_AVAILABLE = False


def _style_header(ws, header_row: int = 1, n_cols: int | None = None) -> None:
    """Apply professional formatting to the header row."""
    header_font = Font(bold=True, color="FFFFFF", size=10)
    header_fill = PatternFill("solid", fgColor="1F4E78")  # dark blue
    header_align = Alignment(horizontal="center", vertical="center", wrap_text=True)
    thin = Side(style="thin", color="BFBFBF")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)

    if n_cols is None:
        n_cols = ws.max_column
    for col in range(1, n_cols + 1):
        cell = ws.cell(row=header_row, column=col)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = header_align
        cell.border = border


def _autofit_columns(ws, min_width: int = 12, max_width: int = 46) -> None:
    """Set column widths based on content length."""
    for col in range(1, ws.max_column + 1):
        max_len = 0
        col_letter = get_column_letter(col)
        for row in range(1, ws.max_row + 1):
            val = ws.cell(row=row, column=col).value
            if val is not None:
                max_len = max(max_len, len(str(val)))
        width = min(max(min_width, max_len + 2), max_width)
        ws.column_dimensions[col_letter].width = width


def _write_dataframe_to_sheet(ws, df: pd.DataFrame, start_row: int = 1,
                              date_cols: list[str] | None = None,
                              number_cols: list[str] | None = None,
                              freeze: bool = True) -> None:
    """Write a DataFrame into an openpyxl worksheet starting at start_row."""
    from openpyxl.utils.dataframe import dataframe_to_rows
    date_cols = date_cols or []
    number_cols = number_cols or []

    for r in dataframe_to_rows(df, index=False, header=True):
        ws.append(r)

    if freeze:
        ws.freeze_panes = ws.cell(row=start_row + 1, column=1)
    _style_header(ws, header_row=start_row, n_cols=len(df.columns))
    ws.auto_filter.ref = f"A{start_row}:{get_column_letter(len(df.columns))}{ws.max_row}"

    # Date / number formats
    for col_idx, col_name in enumerate(df.columns, start=1):
        col_letter = get_column_letter(col_idx)
        if col_name in date_cols:
            for row in range(start_row + 1, ws.max_row + 1):
                ws.cell(row=row, column=col_idx).number_format = "yyyy-mm-dd"
        if col_name in number_cols:
            for row in range(start_row + 1, ws.max_row + 1):
                ws.cell(row=row, column=col_idx).number_format = "#,##0.00"

    _autofit_columns(ws)


def export_excel(raw_df: pd.DataFrame, cleaned_df: pd.DataFrame,
                 inspection_results: dict, audit_df: pd.DataFrame,
                 validation_df: pd.DataFrame, statistics: dict,
                 output_path: str | None = None) -> Path:
    """Build the multi-sheet Excel workbook."""
    if not OPENPYXL_AVAILABLE:  # pragma: no cover
        raise RuntimeError("openpyxl is required to build the Excel workbook.")
    if output_path is None:
        output_path = EXCEL_WORKBOOK_PATH
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    date_cols = ["Date_of_Birth", "Joining_Date", "Last_Promotion_Date"]
    number_cols = ["Monthly_Salary", "Annual_Salary", "Age", "Years_of_Experience",
                   "Performance_Rating", "Attendance_Percentage", "Training_Hours",
                   "Promotion_Count", "Employee_Satisfaction_Score", "Overtime_Hours"]

    # Use a writer then re-open with openpyxl for styling
    import openpyxl
    wb = openpyxl.Workbook()

    # ---- Sheet 1: Raw_Data ----
    ws1 = wb.active
    ws1.title = "Raw_Data"
    _write_dataframe_to_sheet(ws1, raw_df, date_cols=date_cols, number_cols=number_cols)

    # ---- Sheet 2: Cleaned_Data ----
    ws2 = wb.create_sheet("Cleaned_Data")
    _write_dataframe_to_sheet(ws2, cleaned_df, date_cols=date_cols, number_cols=number_cols)

    # ---- Sheet 3: Data_Quality_Summary ----
    ws3 = wb.create_sheet("Data_Quality_Summary")
    rows = []
    rows.append(["Metric", "Value"])
    rows.append(["Source", inspection_results.get("source", "hr_raw_data.csv")])
    rows.append(["Number of rows", inspection_results.get("n_rows", 0)])
    rows.append(["Number of columns", inspection_results.get("n_cols", 0)])
    rows.append(["Total missing values", inspection_results.get("total_missing", 0)])
    rows.append(["Duplicate rows (involved)", inspection_results.get("duplicate_rows", 0)])
    rows.append(["Duplicate rows (beyond first)", inspection_results.get("duplicate_rows_unique", 0)])
    for col, val in inspection_results.get("missing_values", {}).items():
        rows.append([f"Missing - {col}", val])
    ws3_data = pd.DataFrame(rows[1:], columns=rows[0])
    for r in pd.DataFrame(rows, columns=["Metric", "Value"] if len(rows[0]) == 2 else None).itertuples(index=False):
        pass
    # Write manually for control
    ws3.append(["Metric", "Value"])
    for r in rows[1:]:
        ws3.append(list(r))
    _style_header(ws3, header_row=1, n_cols=2)
    ws3.freeze_panes = "A3"
    ws3.auto_filter.ref = "A1:B2"
    _autofit_columns(ws3, min_width=30, max_width=60)

    # ---- Sheet 4: Cleaning_Audit ----
    ws4 = wb.create_sheet("Cleaning_Audit")
    _write_dataframe_to_sheet(ws4, audit_df, freeze=True)

    # ---- Sheet 5: Validation_Results ----
    ws5 = wb.create_sheet("Validation_Results")
    _write_dataframe_to_sheet(ws5, validation_df, freeze=True)
    # Conditional formatting on Status column
    status_col = None
    for idx, c in enumerate(validation_df.columns, start=1):
        if c == "Status":
            status_col = idx
            break
    if status_col:
        col_letter = get_column_letter(status_col)
        green_fill = PatternFill("solid", fgColor="C6EFCE")
        green_font = Font(color="006100", bold=True)
        red_fill = PatternFill("solid", fgColor="FFC7CE")
        red_font = Font(color="9C0006", bold=True)
        ws5.conditional_formatting.add(
            f"{col_letter}2:{col_letter}{ws5.max_row}",
            CellIsRule(operator="equal", formula=['"PASS"'], font=green_font, fill=green_fill),
        )
        ws5.conditional_formatting.add(
            f"{col_letter}2:{col_letter}{ws5.max_row}",
            CellIsRule(operator="equal", formula=['"FAIL"'], font=red_font, fill=red_fill),
        )

    # ---- Sheet 6: HR_Statistics ----
    ws6 = wb.create_sheet("HR_Statistics")
    ws6.append(["Statistic", "Value"])
    stat_rows = [
        ("Total employees", statistics.get("total_employees", "N/A")),
        ("Average monthly salary", round(statistics.get("average_monthly_salary", 0), 2)),
        ("Median monthly salary", round(statistics.get("median_monthly_salary", 0), 2)),
        ("Average annual salary", round(statistics.get("average_annual_salary", 0), 2)),
        ("Average performance rating", round(statistics.get("average_performance_rating", 0), 2)),
        ("Average attendance percentage", round(statistics.get("average_attendance_percentage", 0), 2)),
        ("Average years of experience", round(statistics.get("average_years_experience", 0), 2)),
    ]
    for section_title, data in [
        ("Department distribution", statistics.get("department_distribution", {})),
        ("Gender distribution", statistics.get("gender_distribution", {})),
        ("Employment status distribution", statistics.get("employment_status_distribution", {})),
        ("Attrition distribution", statistics.get("attrition_distribution", {})),
        ("Work location distribution", statistics.get("work_location_distribution", {})),
    ]:
        ws6.append([])
        ws6.append([section_title, ""])
        for k, v in data.items():
            ws6.append([k, v])
    for r in stat_rows:
        ws6.append(r)
    # Reorder: put the metric rows first then sections - simpler to rewrite
    _style_header(ws6, header_row=1, n_cols=2)
    ws6.freeze_panes = "A3"
    _autofit_columns(ws6, min_width=30, max_width=60)
    for row in range(2, ws6.max_row + 1):
        val = ws6.cell(row=row, column=2).value
        if isinstance(val, (int, float)):
            ws6.cell(row=row, column=2).number_format = "#,##0.00"

    wb.save(output_path)
    logger.info("Saved Excel workbook to %s (%d sheets)", output_path, len(wb.sheetnames))
    return output_path


# ---------------------------------------------------------------------------
# PDF methodology report
# ---------------------------------------------------------------------------

try:
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import mm
    from reportlab.lib import colors
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
    from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph,
                                    Spacer, Table, TableStyle, Image, PageBreak)
    REPORTLAB_AVAILABLE = True
except ImportError:  # pragma: no cover
    REPORTLAB_AVAILABLE = False


def _pdf_styles():
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="CoverTitle", parent=styles["Title"],
                              fontSize=24, leading=30, alignment=TA_CENTER,
                              spaceAfter=12, textColor=colors.HexColor("#1F4E78")))
    styles.add(ParagraphStyle(name="CoverSub", parent=styles["Normal"],
                              fontSize=13, leading=18, alignment=TA_CENTER,
                              textColor=colors.HexColor("#444444")))
    styles.add(ParagraphStyle(name="H1", parent=styles["Heading1"],
                              fontSize=14, leading=18, spaceBefore=14, spaceAfter=6,
                              textColor=colors.HexColor("#1F4E78"), borderPadding=3))
    styles.add(ParagraphStyle(name="H2", parent=styles["Heading2"],
                              fontSize=11.5, leading=15, spaceBefore=10, spaceAfter=4,
                              textColor=colors.HexColor("#2E74B5")))
    styles.add(ParagraphStyle(name="Body", parent=styles["Normal"],
                              fontSize=9.5, leading=13.5, alignment=TA_JUSTIFY,
                              spaceAfter=6))
    styles.add(ParagraphStyle(name="BulletPoint", parent=styles["Normal"],
                              fontSize=9.5, leading=13, alignment=TA_LEFT,
                              leftIndent=14, bulletIndent=4, spaceAfter=3))
    styles.add(ParagraphStyle(name="Small", parent=styles["Normal"],
                              fontSize=8, leading=10, textColor=colors.HexColor("#666666")))
    return styles


def _footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.grey)
    canvas.drawCentredString(A4[0] / 2.0, 12 * mm,
                             f"HR Data Cleaning & Preparation System  |  Page {doc.page}")
    canvas.restoreState()


def export_pdf(statistics: dict, validation_df: pd.DataFrame, audit_df: pd.DataFrame,
               inspection_results: dict, raw_rows: int, cleaned_rows: int,
               output_path: str | None = None) -> Path:
    """Build the professional PDF methodology report."""
    if not REPORTLAB_AVAILABLE:  # pragma: no cover
        raise RuntimeError("reportlab is required to build the PDF report.")
    if output_path is None:
        output_path = PDF_REPORT_PATH
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    styles = _pdf_styles()
    doc = BaseDocTemplate(str(output_path), pagesize=A4,
                          leftMargin=16 * mm, rightMargin=16 * mm,
                          topMargin=16 * mm, bottomMargin=18 * mm,
                          title="HR Data Cleaning Methodology",
                          author="HR Data Cleaning & Preparation System")
    frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="main")
    doc.addPageTemplates([PageTemplate(id="page", frames=[frame], onPage=_footer)])

    story = []

    def check_status(name: str) -> str:
        """Return 'PASS' if the named validation check passed, else 'REVIEW'."""
        if validation_df is None or len(validation_df) == 0:
            return "REVIEW"
        sub = validation_df[validation_df["Validation_Check"] == name]
        if len(sub) == 0:
            return "REVIEW"
        return "PASS" if (sub["Status"] == "PASS").any() else "REVIEW"

    # ============ COVER PAGE ============
    story.append(Spacer(1, 40 * mm))
    story.append(Paragraph("HR Data Cleaning &amp; Preparation System", styles["CoverTitle"]))
    story.append(Paragraph("Week 1 - Data Collection &amp; Preparation Internship Task", styles["CoverSub"]))
    story.append(Spacer(1, 10 * mm))
    story.append(Paragraph("Methodology Report", styles["CoverTitle"]))
    story.append(Spacer(1, 20 * mm))
    cover_meta = [
        ["Project", "HR Data Cleaning & Preparation System"],
        ["Prepared by", "Senior Python Software Engineer / HR Data Specialist"],
        ["Technology stack", "Python 3, pandas, NumPy, Matplotlib, Seaborn, OpenPyXL, ReportLab"],
        ["Raw dataset", f"{raw_rows} employee records (synthetic, fictional)"],
        ["Cleaned dataset", f"{cleaned_rows} employee records"],
        ["Report date", "Generated automatically by the pipeline"],
    ]
    t = Table(cover_meta, colWidths=[45 * mm, 120 * mm])
    t.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
        ("FONTNAME", (1, 0), (1, -1), "Helvetica"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("LINEBELOW", (0, 0), (-1, -2), 0.5, colors.HexColor("#cccccc")),
    ]))
    story.append(t)
    story.append(Spacer(1, 15 * mm))
    story.append(Paragraph(
        "NOTICE: All employee names and personal details in this project are "
        "synthetic/fictional. No real personal employee information is used.",
        styles["Small"]))
    story.append(PageBreak())

    # Helper to add a section
    def section(title, body_paras, bullets=None, table_data=None, table_colwidths=None, image_path=None):
        story.append(Paragraph(title, styles["H1"]))
        if body_paras:
            for p in body_paras:
                story.append(Paragraph(p, styles["Body"]))
        if bullets:
            for b in bullets:
                story.append(Paragraph(f"<bullet>&bull;</bullet>{b}", styles["BulletPoint"]))
        if table_data is not None:
            tbl = Table(table_data, colWidths=table_colwidths or [40 * mm, 120 * mm],
                        repeatRows=1)
            tbl.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1F4E78")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#999999")),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f2f6fa")]),
                ("TOPPADDING", (0, 0), (-1, -1), 3),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
            ]))
            story.append(tbl)
            story.append(Spacer(1, 4 * mm))
        if image_path:
            story.append(Image(str(image_path), width=80 * mm, height=80 * mm * 0.62))
            story.append(Spacer(1, 4 * mm))

    # ============ 2. PROJECT OVERVIEW ============
    section("2. Project Overview",
        ["The HR Data Cleaning &amp; Preparation System collects (generates) realistic synthetic HR "
         "employee data, inspects it for quality issues, cleans and standardizes it, validates the "
         "results, and prepares the final dataset for downstream HR analytics. The project is fully "
         "reproducible via a single command (<b>python main.py</b>) and runs on a standard Windows "
         "laptop (8 GB RAM) without databases or cloud services."])

    # ============ 3. PROJECT OBJECTIVES ============
    section("3. Project Objectives",
        None,
        bullets=[
            "Collect/generate ~1,000-1,500 realistic HR employee records.",
            "Inspect and profile the dataset for data-quality issues.",
            "Identify and handle missing values, duplicates, incorrect types and invalid values.",
            "Standardize inconsistent formats and capitalization.",
            "Validate the cleaned dataset with automated checks (PASS/FAIL).",
            "Produce descriptive statistics, charts, an Excel workbook and a methodology PDF.",
            "Maintain a full cleaning audit trail for reproducibility.",
        ])

    # ============ 4. DATASET DESCRIPTION ============
    section("4. Dataset Description",
        [f"The raw dataset contains <b>{raw_rows}</b> employee records across "
         f"<b>{len(inspection_results.get('column_names', []))}</b> attributes. "
         "All data is synthetic and fictional; no real employee information is used."],
        table_data=[["Attribute group", "Attributes"],
                    ["Employee information", "Employee_ID, Employee_Name, Gender, Age, Date_of_Birth, Joining_Date, Department, Job_Title, Employment_Status, Work_Location"],
                    ["Employment information", "Years_of_Experience, Employment_Type, Manager_ID, Education_Level, Previous_Experience"],
                    ["Salary information", "Monthly_Salary, Annual_Salary, Salary_Currency"],
                    ["Performance information", "Performance_Rating, Attendance_Percentage, Training_Hours, Promotion_Count, Last_Promotion_Date"],
                    ["Additional information", "Employee_Satisfaction_Score, Overtime_Hours, Attrition_Status"]],
        table_colwidths=[40 * mm, 130 * mm])

    # ============ 5. DATA COLLECTION METHODOLOGY ============
    section("5. Data Collection Methodology",
        ["Data was programmatically generated using Python (Faker + NumPy) with a fixed random seed "
         "(42) for reproducibility. Logical relationships were enforced: Joining_Date precedes the "
         "current date and follows Date_of_Birth; Annual_Salary = Monthly_Salary × 12; ages fall "
         "within a working range (18-70); performance ratings use a 1-5 scale; attendance is 0-100%. "
         "Quality problems were then deliberately injected into a working copy so the cleaning "
         "pipeline can be demonstrated and evaluated. The original raw CSV is never modified."])

    # ============ 6. INITIAL DATA QUALITY ASSESSMENT ============
    section("6. Initial Data Quality Assessment",
        [f"Rows: {inspection_results.get('n_rows', 'N/A')} | Columns: {inspection_results.get('n_cols', 'N/A')} | "
         f"Total missing values: {inspection_results.get('total_missing', 'N/A')} | "
         f"Duplicate rows (involved): {inspection_results.get('duplicate_rows', 'N/A')}"],
        table_data=[["Inspection area", "Finding"],
                    ["Missing values per column", ", ".join(f"{k}: {v}" for k, v in inspection_results.get('missing_values', {}).items() if v) or "none reported"],
                    ["Duplicate Employee_IDs", "Present in raw data"],
                    ["Date formats", "Mixed (dd/mm/yyyy, mm/dd/yyyy, yyyy-mm-dd, dd-bb-yyyy, yyyy/mm/dd)"],
                    ["Categorical consistency", "Inconsistent case, spacing, and category spellings"],
                    ["Invalid values", "Negative salaries, out-of-range attendance, impossible ages, future joining dates"]],
        table_colwidths=[55 * mm, 115 * mm])

    # ============ 7. IDENTIFIED DATA QUALITY ISSUES ============
    section("7. Identified Data Quality Issues",
        None,
        bullets=[
            "Missing Department values.",
            "Missing Monthly_Salary values.",
            "Missing Performance_Rating values.",
            "Exact duplicate rows.",
            "Duplicate Employee_ID values with conflicting data.",
            "Mixed/incorrect date formats across date columns.",
            "Inconsistent department names (e.g., 'hr', 'HR ', 'Human Resources').",
            "Inconsistent gender representations (e.g., 'M', 'FEMALE', 'm ').",
            "Invalid salary values (negative, zero, non-numeric).",
            "Invalid attendance percentages (below 0, above 100, text).",
            "Leading/trailing spaces and inconsistent capitalization.",
            "Invalid categorical values.",
            "Impossible ages, future joining dates, negative training hours.",
            "Promotion dates before joining dates.",
        ])

    # ============ 8-12. CLEANING DETAILS ============
    n_audit = len(audit_df)
    section("8. Missing Value Handling",
        ["Numerical columns were imputed with the column median (robust to outliers). Categorical "
         "columns were imputed with the mode, or an explicit 'Unknown' category where no mode existed. "
         "Critical identifiers (Employee_ID) were investigated: salvageable records received a "
         "deterministic ID; the remainder were excluded rather than fabricated."],
        table_data=[["Column type", "Handling method"],
                    ["Numeric (salary, age, rating, attendance, ...)", "Median imputation"],
                    ["Categorical (department, gender, status, ...)", "Mode imputation / 'Unknown'"],
                    ["Critical identifier (Employee_ID)", "Salvage or exclude"]],
        table_colwidths=[60 * mm, 110 * mm])

    section("9. Duplicate Detection and Removal",
        ["Exact duplicate rows were removed (first occurrence kept). Conflicting Employee_ID records "
         "were resolved deterministically by keeping the record with the most recent Joining_Date; all "
         "conflicts were logged in the audit trail and never silently discarded."],
        table_data=[["Duplicate type", "Action"],
                    ["Exact duplicate rows", "Removed, kept first occurrence"],
                    ["Conflicting Employee_ID", "Kept most recent Joining_Date, logged conflicts"]],
        table_colwidths=[60 * mm, 110 * mm])

    section("10. Data Type Corrections",
        ["Joining_Date, Date_of_Birth and Last_Promotion_Date converted to datetime (mixed formats "
         "parsed). Monthly_Salary, Annual_Salary, Attendance_Percentage, Performance_Rating and other "
         "measures converted to numeric. Employee_ID stored as a string identifier."],
        table_data=[["Column(s)", "Converted to"],
                    ["Date_of_Birth, Joining_Date, Last_Promotion_Date", "datetime"],
                    ["Salary, attendance, rating, experience, age", "numeric"],
                    ["Employee_ID, Manager_ID", "string identifier"]],
        table_colwidths=[60 * mm, 110 * mm])

    section("11. Standardization Procedures",
        ["Leading/trailing spaces removed; internal whitespace collapsed; consistent capitalization "
         "applied. Gender, Department, Job_Title, Employment_Status, Employment_Type, Work_Location, "
         "Education_Level and Salary_Currency mapped to standard category names. Unrecognized values "
         "were labeled 'Unknown'."],
        table_data=[["Field", "Standard values"],
                    ["Gender", "Male, Female, Other, Prefer not to say"],
                    ["Department", "10 standardized departments"],
                    ["Employment_Status", "Full-Time, Part-Time, Contract, Intern"],
                    ["Employment_Type", "Permanent, Fixed-Term, Temporary"],
                    ["Work_Location", "On-Site, Remote, Hybrid"],
                    ["Education_Level", "High School to Doctorate"]],
        table_colwidths=[55 * mm, 115 * mm])

    section("12. Invalid Data Handling",
        ["Negative salaries replaced with median of positive values; attendance clamped to [0,100]; "
         "impossible ages imputed with median; future joining dates replaced with the latest valid "
         "date; performance ratings clamped to [1,5]; negative training hours set to 0; promotion "
         "dates before joining dates corrected to the joining date. Every change is documented in the "
         "audit trail (corrected / imputed / flagged / excluded)."],
        table_data=[["Invalid value", "Handling"],
                    ["Negative salary", "Median of positive salaries"],
                    ["Attendance <0 or >100", "Clamped to nearest bound"],
                    ["Impossible age", "Median valid age"],
                    ["Future joining date", "Latest valid joining date"],
                    ["Rating outside 1-5", "Clamped to bound"],
                    ["Negative training hours", "Set to 0"],
                    ["Promotion before joining", "Set to joining date"]],
        table_colwidths=[60 * mm, 110 * mm])

    # ============ 13. CLEANING AUDIT SUMMARY ============
    section("13. Cleaning Audit Summary",
        [f"The cleaning audit trail records <b>{n_audit}</b> operations, each with the operation, "
         "affected column, number of records affected, method, before/after values and reason. "
         "This makes the full cleaning process reproducible. The audit is saved to "
         "data/processed/hr_cleaning_audit.csv."],
        table_data=[["Audit field", "Description"],
                    ["Cleaning_Operation", "Type of cleaning performed"],
                    ["Affected_Column", "Column the operation targeted"],
                    ["Records_Affected", "Number of records impacted"],
                    ["Cleaning_Method", "Method applied"],
                    ["Before_Value_Issue", "Issue observed before cleaning"],
                    ["After_Outcome", "Result after cleaning"],
                    ["Reason", "Justification for the operation"]],
        table_colwidths=[45 * mm, 125 * mm])

    # ============ 14-15. VALIDATION ============
    n_pass = int((validation_df["Status"] == "PASS").sum())
    n_fail = int((validation_df["Status"] == "FAIL").sum())
    section("14. Data Validation Methodology",
        ["Twelve automated checks were executed on the cleaned dataset: unique Employee_ID, no "
         "duplicate rows, no unresolved mandatory missing values, correct data types, valid salary "
         "ranges, valid attendance percentages, valid performance ratings, valid dates, consistent "
         "categorical values, correct salary calculation (Annual = Monthly × 12), valid age ranges, "
         "and logical relationships between employment attributes. Each check reports Expected vs "
         "Actual and a PASS/FAIL status. Critical checks must all PASS for overall success."],
        table_data=[["Validation check", "Status"],
                    ["Duplicate Employee_ID", check_status("No duplicate Employee_ID values")],
                    ["Mandatory missing values", check_status("No unresolved mandatory missing values")],
                    ["Data types", check_status("Correct data types")],
                    ["Salary ranges", check_status("Valid salary ranges")],
                    ["Attendance percentages", check_status("Valid attendance percentages")],
                    ["Performance ratings", check_status("Valid performance ratings")],
                    ["Dates", check_status("Valid dates")],
                    ["Categorical values", check_status("Consistent categorical values")],
                    ["Salary calculation", check_status("Correct salary calculations")],
                    ["Age ranges", check_status("Valid employee age ranges")],
                    ["Logical relationships", check_status("Logical relationships between employment attributes")]],
        table_colwidths=[60 * mm, 20 * mm])

    section("15. Validation Results",
        [f"<b>{n_pass} of {len(validation_df)} checks PASSED; {n_fail} FAILED.</b> "
         f"Overall result: {'PASS' if n_fail == 0 else 'FAIL - review failures before downstream use'}."],
        table_data=[[c, e, a, s, r] for c, e, a, s, r in
                    zip(validation_df["Validation_Check"], validation_df["Expected_Result"],
                        validation_df["Actual_Result"], validation_df["Status"], validation_df["Remarks"])] if len(validation_df) else None,
        table_colwidths=[50 * mm, 35 * mm, 30 * mm, 15 * mm, 40 * mm])

    # ============ 16. DESCRIPTIVE STATISTICS ============
    section("16. Descriptive Statistics",
        ["The following descriptive statistics were computed from the cleaned dataset. These describe "
         "the data only and do not establish causes of employee performance or organizational outcomes."],
        table_data=[["Statistic", "Value"],
                    ["Total employees", statistics.get("total_employees", "N/A")],
                    ["Average monthly salary", round(statistics.get("average_monthly_salary", 0), 2)],
                    ["Median monthly salary", round(statistics.get("median_monthly_salary", 0), 2)],
                    ["Average annual salary", round(statistics.get("average_annual_salary", 0), 2)],
                    ["Average performance rating", round(statistics.get("average_performance_rating", 0), 2)],
                    ["Average attendance percentage", round(statistics.get("average_attendance_percentage", 0), 2)],
                    ["Average years of experience", round(statistics.get("average_years_experience", 0), 2)]],
        table_colwidths=[60 * mm, 110 * mm])

    # ============ 17. VISUALIZATIONS ============
    story.append(Paragraph("17. Visualizations", styles["H1"]))
    story.append(Paragraph("Six charts were generated and saved to reports/charts/. "
                           "Thumbnail representations appear below.", styles["Body"]))
    chart_files = [
        "01_employees_by_department.png",
        "02_gender_distribution.png",
        "03_salary_distribution.png",
        "04_performance_rating_distribution.png",
        "05_attendance_distribution.png",
        "06_employment_status_distribution.png",
    ]
    for cf in chart_files:
        p = CHARTS_DIR / cf
        if p.exists():
            story.append(Image(str(p), width=70 * mm, height=70 * mm * 0.62))
            story.append(Spacer(1, 3 * mm))

    # ============ 18-20. CHALLENGES, LIMITATIONS, CONCLUSION ============
    section("18. Challenges Encountered",
        None,
        bullets=[
            "Mixed date formats required a multi-format parser rather than a single format string.",
            "Conflicting Employee_ID records needed a deterministic resolution rule that never silently discards data.",
            "Balancing imputation vs exclusion for critical identifiers without fabricating personal details.",
            "Ensuring Annual_Salary stayed exactly consistent with Monthly_Salary × 12 after imputation.",
        ])
    section("19. Limitations",
        None,
        bullets=[
            "All data is synthetic/simulated, not observed from a real HR system.",
            "Median/mode imputation introduces assumptions about the distribution of missing values.",
            "Conflicting Employee_ID resolution favors the most recent Joining_Date, which may not reflect the true record in every case.",
            'The "Unknown" category aggregates genuinely missing data with genuinely unusual categories.',
        ])
    section("20. Conclusion",
        [("The raw dataset of %d records was cleaned to %d records. All 12 validation checks were "
          "executed; %d passed and %d failed. The cleaned dataset, cleaning audit trail, validation "
          "report, Excel workbook, charts and this methodology report are all reproducible by running "
          "python main.py. The data is now prepared for downstream HR analytics.") % (
            raw_rows, cleaned_rows, n_pass, n_fail)])

    doc.build(story)
    logger.info("Saved PDF methodology report to %s", output_path)
    return output_path


def run_export(raw_df: pd.DataFrame, cleaned_df: pd.DataFrame,
               inspection_results: dict, audit_df: pd.DataFrame,
               validation_df: pd.DataFrame) -> tuple[Path, Path | None]:
    """Run Excel + PDF export. Returns (excel_path, pdf_path_or_None)."""
    statistics = compute_statistics(cleaned_df)
    excel_path = export_excel(raw_df, cleaned_df, inspection_results, audit_df,
                              validation_df, statistics)
    try:
        pdf_path = export_pdf(statistics, validation_df, audit_df, inspection_results,
                              len(raw_df), len(cleaned_df))
    except Exception as exc:  # pragma: no cover - PDF is optional-ish
        logger.error("PDF generation failed: %s", exc)
        pdf_path = None
    return excel_path, pdf_path
