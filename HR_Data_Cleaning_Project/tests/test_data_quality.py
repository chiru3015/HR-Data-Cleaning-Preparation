"""Automated tests for the HR Data Cleaning & Preparation System.

Run with:  pytest tests/test_data_quality.py
           (or, from the project root:  python -m pytest HR_Data_Cleaning_Project/tests/test_data_quality.py)
"""

import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

# Make the src package importable regardless of CWD
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.generate_data import generate_clean_hr_data, inject_quality_issues, generate_raw_dataset
from src.clean_data import load_raw, clean_data
from src.validate_data import run_validation, overall_passed
from src.constants import (
    CLEANED_DATA_PATH,
    RAW_DATA_PATH,
    AGE_MAX,
    AGE_MIN,
    ATTENDANCE_MAX,
    ATTENDANCE_MIN,
    PERFORMANCE_RATING_MAX,
    PERFORMANCE_RATING_MIN,
    SALARY_MAX,
    SALARY_MIN,
)

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture(scope="module")
def raw_df():
    """Generate (or load) the raw dataset once for all tests."""
    if not RAW_DATA_PATH.exists():
        generate_raw_dataset()
    return load_raw()


@pytest.fixture(scope="module")
def cleaned_df_and_audit(raw_df):
    """Run the cleaning pipeline once; return (cleaned_df, audit_df)."""
    cleaned_df, audit = clean_data(raw_df, save=True)
    return cleaned_df, audit.to_dataframe()


# ---------------------------------------------------------------------------
# 1. Dataset generation
# ---------------------------------------------------------------------------

def test_generation_creates_raw_file(raw_df):
    """Raw dataset file exists after generation."""
    assert RAW_DATA_PATH.exists(), "raw CSV was not created"
    assert len(raw_df) > 0, "raw dataset is empty"


def test_generation_record_count(raw_df):
    """Record count is within the expected range (~1,000-1,500 before duplicates inflate it)."""
    assert 1000 <= len(raw_df) <= 2000, f"unexpected raw row count: {len(raw_df)}"


def test_generation_columns(raw_df):
    """All expected columns are present."""
    expected = ["Employee_ID", "Employee_Name", "Gender", "Department",
                "Monthly_Salary", "Joining_Date", "Performance_Rating",
                "Attendance_Percentage", "Date_of_Birth"]
    for col in expected:
        assert col in raw_df.columns, f"missing column: {col}"


# ---------------------------------------------------------------------------
# 2. Unique employee IDs (after cleaning)
# ---------------------------------------------------------------------------

def test_cleaned_employee_ids_unique(cleaned_df_and_audit):
    """Employee_ID must be unique in the final cleaned dataset."""
    cleaned_df, _ = cleaned_df_and_audit
    dups = cleaned_df["Employee_ID"].duplicated().sum()
    assert dups == 0, f"found {dups} duplicate Employee_ID values after cleaning"


def test_cleaned_no_null_ids(cleaned_df_and_audit):
    """No null Employee_ID values after cleaning."""
    cleaned_df, _ = cleaned_df_and_audit
    assert cleaned_df["Employee_ID"].isna().sum() == 0


# ---------------------------------------------------------------------------
# 3. Missing-value handling
# ---------------------------------------------------------------------------

def test_cleaned_no_mandatory_missing(cleaned_df_and_audit):
    """No unresolved missing values in mandatory columns."""
    cleaned_df, _ = cleaned_df_and_audit
    mandatory = ["Employee_ID", "Employee_Name", "Gender", "Department", "Monthly_Salary"]
    for col in mandatory:
        assert col in cleaned_df.columns
        assert cleaned_df[col].isna().sum() == 0, f"mandatory column {col} still has missing values"


# ---------------------------------------------------------------------------
# 4. Duplicate handling
# ---------------------------------------------------------------------------

def test_cleaned_no_duplicate_rows(cleaned_df_and_audit):
    """No unintended duplicate rows remain."""
    cleaned_df, _ = cleaned_df_and_audit
    assert cleaned_df.duplicated().sum() == 0, "duplicate rows remain after cleaning"


# ---------------------------------------------------------------------------
# 5. Data type conversion
# ---------------------------------------------------------------------------

def test_cleaned_data_types(cleaned_df_and_audit):
    """Date columns are datetime; numeric measures are numeric."""
    cleaned_df, _ = cleaned_df_and_audit
    for col in ["Date_of_Birth", "Joining_Date", "Last_Promotion_Date"]:
        assert pd.api.types.is_datetime64_any_dtype(cleaned_df[col]), f"{col} is not datetime"
    for col in ["Monthly_Salary", "Annual_Salary", "Attendance_Percentage",
                "Performance_Rating", "Age"]:
        assert pd.api.types.is_numeric_dtype(cleaned_df[col]), f"{col} is not numeric"


# ---------------------------------------------------------------------------
# 6. Salary validation
# ---------------------------------------------------------------------------

def test_cleaned_salary_valid(cleaned_df_and_audit):
    """Monthly and annual salaries are positive and within range."""
    cleaned_df, _ = cleaned_df_and_audit
    monthly = pd.to_numeric(cleaned_df["Monthly_Salary"], errors="coerce")
    annual = pd.to_numeric(cleaned_df["Annual_Salary"], errors="coerce")
    assert ((monthly > 0) & (monthly <= SALARY_MAX)).all(), "invalid monthly salary"
    assert ((annual > 0) & (annual <= SALARY_MAX * 12)).all(), "invalid annual salary"


def test_cleaned_salary_calculation(cleaned_df_and_audit):
    """Annual_Salary == Monthly_Salary * 12."""
    cleaned_df, _ = cleaned_df_and_audit
    monthly = pd.to_numeric(cleaned_df["Monthly_Salary"], errors="coerce")
    annual = pd.to_numeric(cleaned_df["Annual_Salary"], errors="coerce")
    expected = (monthly * 12).round(2)
    mismatches = ((annual - expected).abs() > 0.01).sum()
    assert mismatches == 0, f"{mismatches} rows have inconsistent annual salary"


# ---------------------------------------------------------------------------
# 7. Attendance validation
# ---------------------------------------------------------------------------

def test_cleaned_attendance_valid(cleaned_df_and_audit):
    """Attendance percentage within [0, 100]."""
    cleaned_df, _ = cleaned_df_and_audit
    att = pd.to_numeric(cleaned_df["Attendance_Percentage"], errors="coerce")
    assert ((att >= ATTENDANCE_MIN) & (att <= ATTENDANCE_MAX)).all(), "attendance out of range"


# ---------------------------------------------------------------------------
# 8. Date validation
# ---------------------------------------------------------------------------

def test_cleaned_dates_valid(cleaned_df_and_audit):
    """Joining_Date not in the future; Date_of_Birth precedes Joining_Date."""
    cleaned_df, _ = cleaned_df_and_audit
    future_cutoff = pd.Timestamp("2026-12-31")
    assert (cleaned_df["Joining_Date"] <= future_cutoff).all(), "future joining date present"
    dob = cleaned_df["Date_of_Birth"]
    jd = cleaned_df["Joining_Date"]
    assert (dob < jd).all(), "Date_of_Birth not before Joining_Date"

    # Last_Promotion_Date (non-null) must not precede Joining_Date
    mask = cleaned_df["Last_Promotion_Date"].notna()
    if mask.any():
        assert (cleaned_df.loc[mask, "Last_Promotion_Date"]
                >= cleaned_df.loc[mask, "Joining_Date"]).all(), "promotion before joining"


# ---------------------------------------------------------------------------
# 9. Categorical standardization
# ---------------------------------------------------------------------------

def test_cleaned_categories_standard(cleaned_df_and_audit):
    """Categorical columns use standardized values."""
    cleaned_df, _ = cleaned_df_and_audit
    valid_gender = {"Male", "Female", "Other", "Prefer not to say", "Unknown"}
    genders = set(cleaned_df["Gender"].dropna().astype(str).unique())
    assert genders.issubset(valid_gender), f"unexpected gender values: {genders - valid_gender}"
    valid_status = {"Full-Time", "Part-Time", "Contract", "Intern", "Unknown"}
    statuses = set(cleaned_df["Employment_Status"].dropna().astype(str).unique())
    assert statuses.issubset(valid_status), f"unexpected status values: {statuses - valid_status}"


# ---------------------------------------------------------------------------
# 10. Final dataset integrity (validation report)
# ---------------------------------------------------------------------------

def test_validation_report_passes(raw_df, cleaned_df_and_audit):
    """The validation report should pass all checks on the cleaned data."""
    cleaned_df, _ = cleaned_df_and_audit
    results = run_validation(cleaned_df, raw_df)
    assert overall_passed(results), "validation did not pass all checks"
    fails = results[results["Status"] == "FAIL"]
    assert len(fails) == 0, f"validation failures: {fails['Validation_Check'].tolist()}"


def test_cleaned_csv_saved(cleaned_df_and_audit):
    """Cleaned CSV file exists on disk."""
    assert CLEANED_DATA_PATH.exists(), "cleaned CSV not saved to disk"


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-v"]))
