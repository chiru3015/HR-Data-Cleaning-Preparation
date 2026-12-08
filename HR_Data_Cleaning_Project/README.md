# HR Data Cleaning & Preparation System

**Project:** HR Data Cleaning & Preparation System  
**Purpose:** Week 1 - HR Data Collection & Preparation internship task  
**Role:** Senior Python Software Engineer / HR Data Specialist  
**Stack:** Python 3, pandas, NumPy, Matplotlib, Seaborn, OpenPyXL, ReportLab, pytest, Faker

---

## 1. Introduction

This project collects/generates a realistic, synthetic HR employee dataset (~1,200 records),
inspects it for data-quality problems, cleans and standardizes it, validates the results,
produces descriptive statistics and charts, and exports everything to a formatted Excel
workbook and a professional PDF methodology report.

**Important:** All employee names and personal details are synthetic/fictional. No real
personal employee information is used.

The entire pipeline runs with a single command:

```powershell
python main.py
```

---

## 2. Objectives

1. HR data collection (synthetic generation)
2. Data inspection and exploration
3. Identification of missing values
4. Detection and removal of duplicate records
5. Correction of incorrect data types
6. Standardization of inconsistent formats
7. Identification and handling of invalid values
8. Data validation and quality assurance
9. Statistical summaries
10. Professional documentation of the complete methodology

---

## 3. Features

- Generates ~1,200 realistic HR employee records with logical field relationships
- Intentionally injects common HR data-quality problems (missing values, duplicates,
  mixed date formats, inconsistent categories, invalid salaries/attendance, etc.)
- Never modifies the original raw CSV; cleaning works on copies
- Full cleaning audit trail (every operation logged with before/after and reason)
- 12 automated validation checks with PASS/FAIL status
- Descriptive statistics and 6 professional charts
- Formatted Excel workbook (6 sheets) with conditional formatting
- Professional PDF methodology report (20 sections)
- Automated test suite with pytest
- Lightweight: runs on Windows 11 with 8 GB RAM, no databases or cloud services

---

## 4. Technology Stack

| Technology | Purpose |
|------------|---------|
| Python 3 | Core language |
| pandas | Data manipulation |
| NumPy | Numerical operations |
| Matplotlib | Charting |
| Seaborn | Statistical chart styling |
| OpenPyXL | Excel workbook generation |
| ReportLab | PDF report generation |
| pytest | Automated testing |
| Faker | Synthetic name/data generation |

---

## 5. Directory Structure

```
HR_Data_Cleaning_Project/
├── data/
│   ├── raw/
│   │   └── hr_raw_data.csv              <-- ORIGINAL raw data (never modified)
│   │   └── data_quality_summary.txt     <-- initial inspection report
│   ├── processed/
│   │   ├── hr_cleaned_data.csv          <-- cleaned dataset
│   │   └── hr_cleaning_audit.csv        <-- cleaning audit trail
│   └── output/
│       ├── HR_Data_Analysis.xlsx        <-- formatted Excel workbook (6 sheets)
│       ├── HR_Validation_Report.csv     <-- validation results (PASS/FAIL)
│       └── HR_Data_Cleaning_Methodology.pdf
├── src/
│   ├── generate_data.py   # raw dataset generation + intentional quality issues
│   ├── inspect_data.py    # data inspection & profiling
│   ├── clean_data.py      # cleaning pipeline + audit trail
│   ├── validate_data.py   # 12 validation checks
│   ├── analyze_data.py    # descriptive statistics + charts
│   └── export_reports.py  # Excel workbook + PDF report
├── reports/
│   ├── charts/            # 6 PNG charts
│   └── logs/              # pipeline execution logs
├── tests/
│   └── test_data_quality.py   # pytest suite
├── main.py                # 12-step execution pipeline
├── requirements.txt       # Python dependencies
└── README.md              # this file
```

---

## 6. Installation Instructions

These are exact Windows PowerShell commands. Run them from the **project root folder**
(the folder that contains `HR_Data_Cleaning_Project/`).

### Step A: Open PowerShell in the project folder

```powershell
# Navigate to the folder containing HR_Data_Cleaning_Project
cd C:\Users\uppal\OneDrive\Documents\Default Project
```

### Step B: (Optional but recommended) Create and activate a virtual environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

> If you get a script-execution error, run: `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser`

### Step C: Install dependencies

```powershell
python -m pip install --upgrade pip
python -m pip install -r HR_Data_Cleaning_Project\requirements.txt
```

This installs pandas, numpy, matplotlib, seaborn, openpyxl, reportlab, pytest and faker.

---

## 7. Execution Instructions

From the project root folder:

```powershell
cd HR_Data_Cleaning_Project
python main.py
```

The pipeline runs 12 steps and prints a final summary. On success it creates:

- `data/raw/hr_raw_data.csv`
- `data/raw/data_quality_summary.txt`
- `data/processed/hr_cleaned_data.csv`
- `data/processed/hr_cleaning_audit.csv`
- `data/output/HR_Data_Analysis.xlsx`
- `data/output/HR_Validation_Report.csv`
- `data/output/HR_Data_Cleaning_Methodology.pdf`
- `reports/charts/*.png` (6 charts)
- `reports/logs/pipeline_*.log`

> The original `data/raw/hr_raw_data.csv` is never overwritten or modified during cleaning.

---

## 8. Dataset Description

Approximately 1,200 synthetic employee records with these attributes:

| Group | Attributes |
|-------|------------|
| Employee information | Employee_ID, Employee_Name, Gender, Age, Date_of_Birth, Joining_Date, Department, Job_Title, Employment_Status, Work_Location |
| Employment information | Years_of_Experience, Employment_Type, Manager_ID, Education_Level, Previous_Experience |
| Salary information | Monthly_Salary, Annual_Salary, Salary_Currency |
| Performance information | Performance_Rating, Attendance_Percentage, Training_Hours, Promotion_Count, Last_Promotion_Date |
| Additional information | Employee_Satisfaction_Score, Overtime_Hours, Attrition_Status |

Logical relationships enforced: Joining_Date not in the future and after Date_of_Birth;
Annual_Salary = Monthly_Salary × 12; ages 18-70; performance rating 1-5; attendance 0-100%.

### Intentional data-quality issues (in the raw data)

- Missing Department, Monthly_Salary and Performance_Rating values
- Exact duplicate rows and duplicate Employee_ID values with conflicting data
- Mixed/incorrect date formats
- Inconsistent department names, gender representations, and capitalization
- Leading/trailing spaces
- Invalid salaries (negative, zero, text), invalid attendance (<0, >100, text)
- Impossible ages, future joining dates, negative training hours
- Promotion dates before joining dates

---

## 9. Cleaning Methodology

All cleaning operations are documented in `data/processed/hr_cleaning_audit.csv`.

- **Missing values:** Numeric columns imputed with the median (robust to outliers);
  categorical columns imputed with the mode, or an explicit "Unknown" category;
  critical identifiers (Employee_ID) salvaged with a deterministic ID or excluded.
- **Duplicates:** Exact duplicate rows removed (first occurrence kept). Conflicting
  Employee_ID records resolved deterministically by most recent Joining_Date; conflicts
  logged, never silently discarded.
- **Data types:** Date columns to datetime; salary/attendance/rating/experience to
  numeric; Employee_ID to string identifier.
- **Standardization:** Spaces trimmed, whitespace collapsed, consistent capitalization,
  categories mapped to standard names; unrecognized values labeled "Unknown".
- **Invalid values:** Negative salaries imputed with median; attendance clamped to [0,100];
  impossible ages imputed; future joining dates replaced; ratings clamped to [1,5];
  negative training hours set to 0; promotion-before-joining corrected.
- **Integrity:** Annual_Salary recomputed as Monthly_Salary × 12; DOB < Joining_Date;
  Employee_ID unique.

---

## 10. Validation Methodology

Twelve automated checks run on the cleaned dataset (`data/output/HR_Validation_Report.csv`):

1. No duplicate Employee_ID values
2. No unintended duplicate rows
3. No unresolved mandatory missing values
4. Correct data types
5. Valid salary ranges
6. Valid attendance percentages
7. Valid performance ratings
8. Valid dates
9. Consistent categorical values
10. Correct salary calculations (Annual = Monthly × 12)
11. Valid employee age ranges
12. Logical relationships between employment attributes

Each check reports Expected vs Actual and PASS/FAIL. Critical checks must all PASS.

---

## 11. Output Descriptions

| File | Description |
|------|-------------|
| `data/raw/hr_raw_data.csv` | Original raw dataset (never modified) |
| `data/raw/data_quality_summary.txt` | Initial inspection report |
| `data/processed/hr_cleaned_data.csv` | Cleaned dataset |
| `data/processed/hr_cleaning_audit.csv` | Cleaning audit trail |
| `data/output/HR_Validation_Report.csv` | Validation results (PASS/FAIL) |
| `data/output/HR_Data_Analysis.xlsx` | Excel workbook: Raw_Data, Cleaned_Data, Data_Quality_Summary, Cleaning_Audit, Validation_Results, HR_Statistics |
| `data/output/HR_Data_Cleaning_Methodology.pdf` | 20-section professional methodology report |
| `reports/charts/*.png` | 6 charts (department, gender, salary, rating, attendance, status) |
| `reports/logs/pipeline_*.log` | Execution log |

---

## 12. Testing Instructions

Run the automated test suite:

```powershell
cd HR_Data_Cleaning_Project
python -m pytest tests/test_data_quality.py -v
```

Tests cover: dataset generation, unique employee IDs, missing-value handling,
duplicate handling, data type conversion, salary validation, attendance validation,
date validation, categorical standardization, and final dataset integrity.

**Actual test results (latest run):** 15 passed, 0 failed.
```
============================= 15 passed in 2.97s ==============================
```

---

## 13. Limitations

- All data is synthetic/simulated, not observed from a real HR system.
- Median/mode imputation introduces assumptions about missing-value distributions.
- Conflicting Employee_ID resolution favors the most recent Joining_Date.
- Descriptive statistics describe the data only; they do not establish causes of
  employee performance or organizational outcomes.

---

## 14. Notes

- Do not push to GitHub, deploy online, or upload to external services without explicit approval.
- If a step fails, check `reports/logs/pipeline_*.log` for details.
