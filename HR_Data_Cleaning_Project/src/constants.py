"""Central configuration: paths, column names, valid value domains, and cleaning rules.

All paths are resolved relative to the project root using pathlib so that the
project works regardless of where it is checked out (no hardcoded absolute paths).
"""

from pathlib import Path

# ---------------------------------------------------------------------------
# Project paths
# ---------------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"
OUTPUT_DIR = DATA_DIR / "output"
REPORTS_DIR = PROJECT_ROOT / "reports"
CHARTS_DIR = REPORTS_DIR / "charts"
LOGS_DIR = REPORTS_DIR / "logs"
TESTS_DIR = PROJECT_ROOT / "tests"

# Raw / processed / output file paths
RAW_DATA_PATH = RAW_DIR / "hr_raw_data.csv"
CLEANED_DATA_PATH = PROCESSED_DIR / "hr_cleaned_data.csv"
AUDIT_TRAIL_PATH = PROCESSED_DIR / "hr_cleaning_audit.csv"
EXCEL_WORKBOOK_PATH = OUTPUT_DIR / "HR_Data_Analysis.xlsx"
VALIDATION_REPORT_PATH = OUTPUT_DIR / "HR_Validation_Report.csv"
PDF_REPORT_PATH = OUTPUT_DIR / "HR_Data_Cleaning_Methodology.pdf"

# Inspection summary (saved next to raw data)
INSPECTION_SUMMARY_PATH = RAW_DIR / "data_quality_summary.txt"

# ---------------------------------------------------------------------------
# Column definitions (ordered as in the dataset)
# ---------------------------------------------------------------------------
COLUMNS = [
    "Employee_ID",
    "Employee_Name",
    "Gender",
    "Age",
    "Date_of_Birth",
    "Joining_Date",
    "Department",
    "Job_Title",
    "Employment_Status",
    "Work_Location",
    "Years_of_Experience",
    "Employment_Type",
    "Manager_ID",
    "Education_Level",
    "Previous_Experience",
    "Monthly_Salary",
    "Annual_Salary",
    "Salary_Currency",
    "Performance_Rating",
    "Attendance_Percentage",
    "Training_Hours",
    "Promotion_Count",
    "Last_Promotion_Date",
    "Employee_Satisfaction_Score",
    "Overtime_Hours",
    "Attrition_Status",
]

NUMERIC_COLUMNS = [
    "Age",
    "Years_of_Experience",
    "Monthly_Salary",
    "Annual_Salary",
    "Performance_Rating",
    "Attendance_Percentage",
    "Training_Hours",
    "Promotion_Count",
    "Employee_Satisfaction_Score",
    "Overtime_Hours",
]

DATE_COLUMNS = ["Date_of_Birth", "Joining_Date", "Last_Promotion_Date"]

CATEGORICAL_COLUMNS = [
    "Gender",
    "Department",
    "Job_Title",
    "Employment_Status",
    "Work_Location",
    "Employment_Type",
    "Education_Level",
    "Salary_Currency",
    "Attrition_Status",
    "Previous_Experience",
]

IDENTIFIER_COLUMNS = ["Employee_ID", "Manager_ID"]

MANDATORY_COLUMNS = ["Employee_ID", "Employee_Name", "Gender", "Department", "Monthly_Salary"]

# ---------------------------------------------------------------------------
# Valid value domains (used for standardization & validation)
# ---------------------------------------------------------------------------
GENDER_MAP = {
    "m": "Male",
    "male": "Male",
    "f": "Female",
    "female": "Female",
    "o": "Other",
    "other": "Other",
    "prefer not to say": "Prefer not to say",
}
GENDER_VALUES = ["Male", "Female", "Other", "Prefer not to say"]

DEPARTMENT_MAP = {
    "hr": "Human Resources",
    "human resources": "Human Resources",
    "sales": "Sales",
    "marketing": "Marketing",
    "it": "Information Technology",
    "information technology": "Information Technology",
    "finance": "Finance",
    "operations": "Operations",
    "engineering": "Engineering",
    "customer support": "Customer Support",
    "legal": "Legal",
    "r&d": "Research & Development",
    "research & development": "Research & Development",
}
DEPARTMENT_VALUES = [
    "Human Resources",
    "Sales",
    "Marketing",
    "Information Technology",
    "Finance",
    "Operations",
    "Engineering",
    "Customer Support",
    "Legal",
    "Research & Development",
]

EMPLOYMENT_STATUS_VALUES = ["Full-Time", "Part-Time", "Contract", "Intern"]
EMPLOYMENT_TYPE_VALUES = ["Permanent", "Fixed-Term", "Temporary"]
WORK_LOCATION_VALUES = ["On-Site", "Remote", "Hybrid"]
EDUCATION_LEVEL_VALUES = [
    "High School",
    "Associate Degree",
    "Bachelor's Degree",
    "Master's Degree",
    "Doctorate",
]
SALARY_CURRENCY_VALUES = ["USD", "EUR", "GBP", "INR"]
ATTRITION_STATUS_VALUES = ["Yes", "No"]

# Performance rating scale (1 to 5)
PERFORMANCE_RATING_MIN = 1
PERFORMANCE_RATING_MAX = 5

# Attendance scale (0 to 100)
ATTENDANCE_MIN = 0
ATTENDANCE_MAX = 100

# Age range (working age)
AGE_MIN = 18
AGE_MAX = 70

# Salary bounds
SALARY_MIN = 1000
SALARY_MAX = 500000

# Training hours bounds
TRAINING_HOURS_MIN = 0
TRAINING_HOURS_MAX = 500

# Satisfaction score (1 to 10)
SATISFACTION_MIN = 1
SATISFACTION_MAX = 10

# ---------------------------------------------------------------------------
# Data generation settings
# ---------------------------------------------------------------------------
N_RECORDS = 1200  # target number of employee records (~1,000-1,500)
RANDOM_SEED = 42  # reproducible data generation

CURRENT_YEAR = 2026

# Mapping of department -> typical job titles (for realistic data)
DEPARTMENT_JOB_TITLES = {
    "Human Resources": ["HR Manager", "HR Specialist", "Recruiter", "HR Coordinator", "Payroll Specialist"],
    "Sales": ["Sales Manager", "Sales Representative", "Account Executive", "Sales Director", "Sales Associate"],
    "Marketing": ["Marketing Manager", "Marketing Specialist", "Content Strategist", "SEO Specialist", "Brand Manager"],
    "Information Technology": ["Software Engineer", "System Administrator", "Database Administrator", "IT Support Specialist", "DevOps Engineer"],
    "Finance": ["Finance Manager", "Accountant", "Financial Analyst", "Payroll Clerk", "Auditor"],
    "Operations": ["Operations Manager", "Operations Specialist", "Logistics Coordinator", "Supply Chain Analyst"],
    "Engineering": ["Engineering Manager", "Mechanical Engineer", "Electrical Engineer", "Civil Engineer", "Quality Engineer"],
    "Customer Support": ["Support Manager", "Customer Support Representative", "Technical Support Specialist", "Help Desk Technician"],
    "Legal": ["Legal Counsel", "Paralegal", "Compliance Officer", "Contract Manager"],
    "Research & Development": ["R&D Manager", "Research Scientist", "Product Developer", "Lab Technician"],
}

# ---------------------------------------------------------------------------
# Cleaning audit column names
# ---------------------------------------------------------------------------
AUDIT_COLUMNS = [
    "Cleaning_Operation",
    "Affected_Column",
    "Records_Affected",
    "Cleaning_Method",
    "Before_Value_Issue",
    "After_Outcome",
    "Reason",
]

# ---------------------------------------------------------------------------
# Validation check definitions
# ---------------------------------------------------------------------------
VALIDATION_CHECKS = [
    "No duplicate Employee_ID values",
    "No unintended duplicate rows",
    "No unresolved mandatory missing values",
    "Correct data types",
    "Valid salary ranges",
    "Valid attendance percentages",
    "Valid performance ratings",
    "Valid dates",
    "Consistent categorical values",
    "Correct salary calculations",
    "Valid employee age ranges",
    "Logical relationships between employment attributes",
]
