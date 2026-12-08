"""Data validation module.

Runs 12 automated validation checks on the cleaned dataset and produces
data/output/HR_Validation_Report.csv with columns:
  Validation_Check | Expected_Result | Actual_Result | Status (PASS/FAIL) | Remarks

The program reports failure if any CRITICAL check fails.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from .constants import (
    AGE_MAX,
    AGE_MIN,
    ATTENDANCE_MAX,
    ATTENDANCE_MIN,
    CLEANED_DATA_PATH,
    CATEGORICAL_COLUMNS,
    DATE_COLUMNS,
    DEPARTMENT_VALUES,
    EMPLOYMENT_STATUS_VALUES,
    EMPLOYMENT_TYPE_VALUES,
    GENDER_VALUES,
    MANDATORY_COLUMNS,
    NUMERIC_COLUMNS,
    PERFORMANCE_RATING_MAX,
    PERFORMANCE_RATING_MIN,
    RAW_DATA_PATH,
    SALARY_CURRENCY_VALUES,
    SALARY_MAX,
    SALARY_MIN,
    SATISFACTION_MAX,
    SATISFACTION_MIN,
    TRAINING_HOURS_MAX,
    VALIDATION_CHECKS,
    WORK_LOCATION_VALUES,
)
from .logger import logger

# Checks considered critical - if any of these fail, overall validation fails
CRITICAL_CHECKS = {
    "No duplicate Employee_ID values",
    "No unresolved mandatory missing values",
    "Correct data types",
    "Valid employee age ranges",
}


def _status(passed: bool) -> str:
    return "PASS" if passed else "FAIL"


def run_validation(cleaned_df: pd.DataFrame, raw_df: pd.DataFrame | None = None) -> pd.DataFrame:
    """Execute all validation checks and return a results DataFrame.

    Parameters
    ----------
    cleaned_df : pd.DataFrame
        The cleaned dataset.
    raw_df : pd.DataFrame | None
        Optional raw dataset (used for row-count comparison).

    Returns
    -------
    pd.DataFrame
        Validation results.
    """
    results = []

    def add(check: str, expected: str, actual: str, passed: bool, remarks: str) -> None:
        results.append({
            "Validation_Check": check,
            "Expected_Result": expected,
            "Actual_Result": actual,
            "Status": _status(passed),
            "Remarks": remarks,
        })

    n = len(cleaned_df)

    # ---- 1. No duplicate Employee_ID values ----
    dup_ids = int(cleaned_df["Employee_ID"].duplicated().sum()) if "Employee_ID" in cleaned_df.columns else n
    passed = dup_ids == 0
    add(
        VALIDATION_CHECKS[0],
        "0 duplicate Employee_ID values",
        f"{dup_ids} duplicate Employee_ID value(s)",
        passed,
        "Employee_ID is the primary key and must be unique.",
    )

    # ---- 2. No unintended duplicate rows ----
    dup_rows = int(cleaned_df.duplicated().sum())
    passed = dup_rows == 0
    add(
        VALIDATION_CHECKS[1],
        "0 duplicate rows",
        f"{dup_rows} duplicate row(s)",
        passed,
        "No unintended full-row duplicates should remain.",
    )

    # ---- 3. No unresolved mandatory missing values ----
    mandatory_missing = 0
    missing_details = []
    for col in MANDATORY_COLUMNS:
        if col in cleaned_df.columns:
            m = int(cleaned_df[col].isna().sum())
            mandatory_missing += m
            if m > 0:
                missing_details.append(f"{col}: {m}")
    passed = mandatory_missing == 0
    add(
        VALIDATION_CHECKS[2],
        "0 unresolved mandatory missing values",
        f"{mandatory_missing} missing value(s): " + ", ".join(missing_details) if missing_details else "none",
        passed,
        "Mandatory fields (Employee_ID, Employee_Name, Gender, Department, Monthly_Salary) must be populated.",
    )

    # ---- 4. Correct data types ----
    type_issues = []
    for col in DATE_COLUMNS:
        if col in cleaned_df.columns and not pd.api.types.is_datetime64_any_dtype(cleaned_df[col]):
            type_issues.append(f"{col} not datetime")
    numeric_expected = ["Monthly_Salary", "Annual_Salary", "Attendance_Percentage",
                        "Performance_Rating", "Training_Hours", "Age"]
    for col in numeric_expected:
        if col in cleaned_df.columns and not pd.api.types.is_numeric_dtype(cleaned_df[col]):
            type_issues.append(f"{col} not numeric")
    passed = len(type_issues) == 0
    add(
        VALIDATION_CHECKS[3],
        "Date columns = datetime; salary/attendance/rating/experience = numeric",
        "; ".join(type_issues) if type_issues else "all types correct",
        passed,
        "Correct dtypes enable reliable arithmetic and date operations.",
    )

    # ---- 5. Valid salary ranges ----
    salary_ok = True
    salary_detail = []
    if "Monthly_Salary" in cleaned_df.columns:
        sal = pd.to_numeric(cleaned_df["Monthly_Salary"], errors="coerce")
        bad = int(((sal <= 0) | (sal > SALARY_MAX)).sum())
        if bad > 0:
            salary_ok = False
            salary_detail.append(f"Monthly_Salary: {bad} out of range")
    if "Annual_Salary" in cleaned_df.columns:
        ann = pd.to_numeric(cleaned_df["Annual_Salary"], errors="coerce")
        bad = int(((ann <= 0) | (ann > SALARY_MAX * 12)).sum())
        if bad > 0:
            salary_ok = False
            salary_detail.append(f"Annual_Salary: {bad} out of range")
    passed = salary_ok
    add(
        VALIDATION_CHECKS[4],
        f"Salary in [{SALARY_MIN}, {SALARY_MAX}] (monthly) and positive annual",
        "; ".join(salary_detail) if salary_detail else "all salaries valid",
        passed,
        "Salary values must be positive and within a realistic range.",
    )

    # ---- 6. Valid attendance percentages ----
    att_ok = True
    att_detail = []
    if "Attendance_Percentage" in cleaned_df.columns:
        att = pd.to_numeric(cleaned_df["Attendance_Percentage"], errors="coerce")
        bad = int(((att < ATTENDANCE_MIN) | (att > ATTENDANCE_MAX)).sum())
        if bad > 0:
            att_ok = False
            att_detail.append(f"Attendance_Percentage: {bad} out of [0,100]")
    passed = att_ok
    add(
        VALIDATION_CHECKS[5],
        "Attendance percentage in [0, 100]",
        "; ".join(att_detail) if att_detail else "all attendance values valid",
        passed,
        "Attendance is a percentage and must lie between 0 and 100 inclusive.",
    )

    # ---- 7. Valid performance ratings ----
    pr_ok = True
    pr_detail = []
    if "Performance_Rating" in cleaned_df.columns:
        pr = pd.to_numeric(cleaned_df["Performance_Rating"], errors="coerce")
        bad = int(((pr < PERFORMANCE_RATING_MIN) | (pr > PERFORMANCE_RATING_MAX)).sum())
        if bad > 0:
            pr_ok = False
            pr_detail.append(f"Performance_Rating: {bad} out of [{PERFORMANCE_RATING_MIN},{PERFORMANCE_RATING_MAX}]")
    passed = pr_ok
    add(
        VALIDATION_CHECKS[6],
        f"Performance rating in [{PERFORMANCE_RATING_MIN}, {PERFORMANCE_RATING_MAX}]",
        "; ".join(pr_detail) if pr_detail else "all ratings valid",
        passed,
        "Performance ratings follow a defined 1-5 scale.",
    )

    # ---- 8. Valid dates ----
    date_issues = []
    for col in DATE_COLUMNS:
        if col in cleaned_df.columns:
            # NaT counts (Last_Promotion_Date may legitimately be NaT = no promotion)
            nat_count = int(cleaned_df[col].isna().sum())
            if col != "Last_Promotion_Date" and nat_count > 0:
                date_issues.append(f"{col}: {nat_count} unparseable date(s)")
    passed = len(date_issues) == 0
    add(
        VALIDATION_CHECKS[7],
        "All date columns parseable (Last_Promotion_Date may be empty)",
        "; ".join(date_issues) if date_issues else "all dates valid",
        passed,
        "Valid dates are required for employment-history logic.",
    )

    # ---- 9. Consistent categorical values ----
    cat_issues = []
    domain_map = {
        "Gender": GENDER_VALUES + ["Unknown"],
        "Department": DEPARTMENT_VALUES + ["Unknown"],
        "Employment_Status": EMPLOYMENT_STATUS_VALUES + ["Unknown"],
        "Employment_Type": EMPLOYMENT_TYPE_VALUES + ["Unknown"],
        "Work_Location": WORK_LOCATION_VALUES + ["Unknown"],
        "Education_Level": None,  # free text but standardized
        "Salary_Currency": SALARY_CURRENCY_VALUES + ["Unknown"],
        "Attrition_Status": ["Yes", "No", "Unknown"],
    }
    for col, valid_list in domain_map.items():
        if col not in cleaned_df.columns:
            continue
        vals = set(cleaned_df[col].dropna().astype(str).unique())
        if valid_list is not None:
            unexpected = sorted(v for v in vals if v not in valid_list)
        else:
            unexpected = []
        if unexpected:
            cat_issues.append(f"{col}: {unexpected}")
    passed = len(cat_issues) == 0
    add(
        VALIDATION_CHECKS[8],
        "All categorical values within defined domains",
        "; ".join(cat_issues) if cat_issues else "all categories consistent",
        passed,
        "Standardized categories ensure reliable grouping/aggregation.",
    )

    # ---- 10. Correct salary calculations ----
    calc_ok = True
    calc_detail = []
    if {"Monthly_Salary", "Annual_Salary"}.issubset(cleaned_df.columns):
        monthly = pd.to_numeric(cleaned_df["Monthly_Salary"], errors="coerce")
        annual = pd.to_numeric(cleaned_df["Annual_Salary"], errors="coerce")
        expected = (monthly * 12).round(2)
        mismatched = int(((annual - expected).abs() > 0.01).sum())
        if mismatched > 0:
            calc_ok = False
            calc_detail.append(f"{mismatched} row(s) where Annual != Monthly * 12")
    passed = calc_ok
    add(
        VALIDATION_CHECKS[9],
        "Annual_Salary == Monthly_Salary * 12",
        "; ".join(calc_detail) if calc_detail else "salary calculation consistent",
        passed,
        "Annual salary is derived from monthly salary.",
    )

    # ---- 11. Valid employee age ranges ----
    age_ok = True
    age_detail = []
    if "Age" in cleaned_df.columns:
        age = pd.to_numeric(cleaned_df["Age"], errors="coerce")
        bad = int(((age < AGE_MIN) | (age > AGE_MAX)).sum())
        if bad > 0:
            age_ok = False
            age_detail.append(f"Age: {bad} outside [{AGE_MIN},{AGE_MAX}]")
    passed = age_ok
    add(
        VALIDATION_CHECKS[10],
        f"Age in [{AGE_MIN}, {AGE_MAX}]",
        "; ".join(age_detail) if age_detail else "all ages valid",
        passed,
        "Employee age must fall within a reasonable working-age range.",
    )

    # ---- 12. Logical relationships between employment attributes ----
    rel_issues = []
    # Date_of_Birth < Joining_Date
    if {"Date_of_Birth", "Joining_Date"}.issubset(cleaned_df.columns):
        bad_dob = int((cleaned_df["Date_of_Birth"] >= cleaned_df["Joining_Date"]).sum())
        if bad_dob > 0:
            rel_issues.append(f"Date_of_Birth >= Joining_Date: {bad_dob}")
    # Last_Promotion_Date >= Joining_Date (ignore NaT)
    if {"Last_Promotion_Date", "Joining_Date"}.issubset(cleaned_df.columns):
        mask = cleaned_df["Last_Promotion_Date"].notna()
        bad_prom = int((cleaned_df.loc[mask, "Last_Promotion_Date"] < cleaned_df.loc[mask, "Joining_Date"]).sum())
        if bad_prom > 0:
            rel_issues.append(f"Last_Promotion_Date < Joining_Date: {bad_prom}")
    # Years_of_Experience >= 0
    if "Years_of_Experience" in cleaned_df.columns:
        exp = pd.to_numeric(cleaned_df["Years_of_Experience"], errors="coerce")
        bad_exp = int((exp < 0).sum())
        if bad_exp > 0:
            rel_issues.append(f"Years_of_Experience < 0: {bad_exp}")
    passed = len(rel_issues) == 0
    add(
        VALIDATION_CHECKS[11],
        "DOB < joining; promotion >= joining; experience >= 0",
        "; ".join(rel_issues) if rel_issues else "all relationships logical",
        passed,
        "Employment attributes must be logically consistent with one another.",
    )

    results_df = pd.DataFrame(results)
    logger.info("Validation complete: %d PASS, %d FAIL.",
                int((results_df["Status"] == "PASS").sum()),
                int((results_df["Status"] == "FAIL").sum()))
    return results_df


def save_validation_report(results_df: pd.DataFrame, output_path: str | None = None) -> Path:
    """Save validation results to CSV."""
    if output_path is None:
        output_path = Path("data/output/HR_Validation_Report.csv")
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    results_df.to_csv(output_path, index=False, encoding="utf-8")
    logger.info("Saved validation report to %s", output_path)
    return output_path


def overall_passed(results_df: pd.DataFrame) -> bool:
    """Return True if all CRITICAL checks passed (and ideally all checks)."""
    critical = results_df[results_df["Validation_Check"].isin(CRITICAL_CHECKS)]
    critical_pass = (critical["Status"] == "PASS").all()
    all_pass = (results_df["Status"] == "PASS").all()
    return bool(critical_pass and all_pass)


def validate_csv(cleaned_path: str | None = None, raw_path: str | None = None) -> tuple[pd.DataFrame, bool]:
    """Load cleaned data, run validation, save report. Returns (results_df, passed)."""
    if cleaned_path is None:
        cleaned_path = CLEANED_DATA_PATH
    cleaned_df = pd.read_csv(cleaned_path, encoding="utf-8", parse_dates=DATE_COLUMNS)
    raw_df = None
    if raw_path:
        try:
            raw_df = pd.read_csv(raw_path, encoding="utf-8")
        except FileNotFoundError:
            raw_df = None
    results_df = run_validation(cleaned_df, raw_df)
    save_validation_report(results_df)
    passed = overall_passed(results_df)
    if not passed:
        logger.error("VALIDATION FAILED - critical checks did not all pass.")
    else:
        logger.info("Validation PASSED.")
    return results_df, passed


if __name__ == "__main__":
    from .logger import setup_logger
    setup_logger()
    results, passed = validate_csv()
    print(results.to_string(index=False))
    print("\nOVERALL:", "PASSED" if passed else "FAILED")
