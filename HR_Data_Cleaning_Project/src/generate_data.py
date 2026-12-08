"""HR raw dataset generation.

Generates a realistic, simulated HR employee dataset (~1,000-1,500 records) with
logical relationships between fields, then intentionally injects a wide range of
data-quality problems into a COPY. The original clean dataset is NOT saved; only
the RAW dataset with issues is written to data/raw/hr_raw_data.csv.

No real personal information is used - all names and values are synthetic.
"""

import random
from datetime import date, datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd
from faker import Faker

from .constants import (
    AGE_MAX,
    AGE_MIN,
    ATTENDANCE_MAX,
    ATTENDANCE_MIN,
    COLUMNS,
    CURRENT_YEAR,
    DEPARTMENT_JOB_TITLES,
    DEPARTMENT_VALUES,
    EDUCATION_LEVEL_VALUES,
    EMPLOYMENT_STATUS_VALUES,
    EMPLOYMENT_TYPE_VALUES,
    N_RECORDS,
    PERFORMANCE_RATING_MAX,
    PERFORMANCE_RATING_MIN,
    RAW_DATA_PATH,
    RANDOM_SEED,
    SALARY_CURRENCY_VALUES,
    SALARY_MAX,
    SALARY_MIN,
    SATISFACTION_MAX,
    SATISFACTION_MIN,
    TRAINING_HOURS_MAX,
    TRAINING_HOURS_MIN,
    WORK_LOCATION_VALUES,
)
from .logger import logger

fake = Faker("en_US")
Faker.seed(RANDOM_SEED)
random.seed(RANDOM_SEED)
np.random.seed(RANDOM_SEED)


def _random_date(start: date, end: date) -> date:
    """Return a random date between start and end (inclusive)."""
    delta = (end - start).days
    return start + timedelta(days=random.randint(0, delta))


def _format_date_mixed(d: date) -> str:
    """Return a date in one of several string formats (to inject format inconsistency)."""
    fmt = random.choice(["%d/%m/%Y", "%m/%d/%Y", "%Y-%m-%d", "%d-%b-%Y", "%Y/%m/%d"])
    return d.strftime(fmt)


def generate_clean_hr_data(n_records: int = N_RECORDS) -> pd.DataFrame:
    """Generate a clean, logically-consistent HR employee dataset.

    Parameters
    ----------
    n_records : int
        Number of employee records to generate.

    Returns
    -------
    pd.DataFrame
        Clean HR dataset with all columns defined in constants.COLUMNS.
    """
    records = []
    used_ids = set()

    for i in range(1, n_records + 1):
        # ---- Employee identifier ----
        while True:
            emp_id = f"EMP{random.randint(10000, 99999)}"
            if emp_id not in used_ids:
                used_ids.add(emp_id)
                break

        # ---- Demographics ----
        gender = random.choice(["Male", "Female", "Other", "Prefer not to say"])
        age = random.randint(AGE_MIN, AGE_MAX)
        dob = date(CURRENT_YEAR - age, random.randint(1, 12), random.randint(1, 28))

        # ---- Employment dates (Joining date in the past, DOB before joining) ----
        joining_date = _random_date(date(CURRENT_YEAR - 15, 1, 1), date(CURRENT_YEAR, 12, 31))
        while joining_date <= dob:
            joining_date = _random_date(date(CURRENT_YEAR - 15, 1, 1), date(CURRENT_YEAR, 12, 31))

        years_experience = max(0, age - random.randint(22, 26) - random.randint(0, 5))

        department = random.choice(DEPARTMENT_VALUES)
        job_title = random.choice(DEPARTMENT_JOB_TITLES[department])

        employment_status = random.choices(
            EMPLOYMENT_STATUS_VALUES, weights=[0.78, 0.08, 0.10, 0.04]
        )[0]
        employment_type = random.choices(
            EMPLOYMENT_TYPE_VALUES, weights=[0.70, 0.20, 0.10]
        )[0]
        work_location = random.choices(
            WORK_LOCATION_VALUES, weights=[0.55, 0.25, 0.20]
        )[0]
        education_level = random.choice(EDUCATION_LEVEL_VALUES)

        # Manager ID (some employees have none)
        manager_id = f"EMP{random.randint(10000, 99999)}" if random.random() < 0.7 else ""

        previous_experience = random.choice(["Yes", "No"])

        # ---- Salary (realistic by department/level, annual = monthly * 12) ----
        base_monthly = random.randint(SALARY_MIN, SALARY_MAX // 12)
        monthly_salary = base_monthly
        annual_salary = monthly_salary * 12
        salary_currency = random.choice(SALARY_CURRENCY_VALUES)

        # ---- Performance & attendance ----
        performance_rating = round(random.uniform(PERFORMANCE_RATING_MIN, PERFORMANCE_RATING_MAX), 1)
        attendance_percentage = round(random.uniform(ATTENDANCE_MIN, ATTENDANCE_MAX), 1)
        training_hours = round(random.uniform(TRAINING_HOURS_MIN, 120), 1)
        promotion_count = random.randint(0, 4)

        # Last promotion date after joining date; empty when no promotion
        if promotion_count > 0:
            last_promotion_date = _random_date(joining_date, date(CURRENT_YEAR, 12, 31)).strftime("%Y-%m-%d")
        else:
            last_promotion_date = ""  # sentinel: no promotion -> empty (parsed as NaT in cleaning)

        employee_satisfaction_score = round(random.uniform(SATISFACTION_MIN, SATISFACTION_MAX), 1)
        overtime_hours = round(random.uniform(0, 40), 1)
        attrition_status = random.choices(ATTRITION_STATUS_VALUES if False else ["No", "Yes"], weights=[0.88, 0.12])[0]

        records.append({
            "Employee_ID": emp_id,
            "Employee_Name": fake.name(),
            "Gender": gender,
            "Age": age,
            "Date_of_Birth": dob.strftime("%Y-%m-%d"),
            "Joining_Date": joining_date.strftime("%Y-%m-%d"),
            "Department": department,
            "Job_Title": job_title,
            "Employment_Status": employment_status,
            "Work_Location": work_location,
            "Years_of_Experience": years_experience,
            "Employment_Type": employment_type,
            "Manager_ID": manager_id,
            "Education_Level": education_level,
            "Previous_Experience": previous_experience,
            "Monthly_Salary": monthly_salary,
            "Annual_Salary": annual_salary,
            "Salary_Currency": salary_currency,
            "Performance_Rating": performance_rating,
            "Attendance_Percentage": attendance_percentage,
            "Training_Hours": training_hours,
            "Promotion_Count": promotion_count,
            "Last_Promotion_Date": last_promotion_date,
            "Employee_Satisfaction_Score": employee_satisfaction_score,
            "Overtime_Hours": overtime_hours,
            "Attrition_Status": attrition_status,
        })

    df = pd.DataFrame(records, columns=COLUMNS)
    logger.info("Generated clean HR dataset with %d records and %d columns.", len(df), len(df.columns))
    return df


def inject_quality_issues(df: pd.DataFrame) -> pd.DataFrame:
    """Intentionally inject realistic data-quality problems into a COPY of the data.

    The original DataFrame is not modified; a copy is returned. Issues injected:
      - Missing department values
      - Missing salary values
      - Missing performance ratings
      - Exact duplicate rows
      - Duplicate Employee_ID with conflicting data
      - Incorrect / mixed date formats
      - Inconsistent department names
      - Inconsistent gender representations
      - Invalid salary values (negative, zero, non-numeric)
      - Invalid attendance percentages (<0, >100, non-numeric)
      - Leading / trailing spaces
      - Inconsistent capitalization
      - Invalid categorical values
      - Impossible ages
      - Future joining dates
      - Negative training hours
      - Promotion dates before joining dates
    """
    df = df.copy()

    # Cast columns that will receive text/invalid values to object dtype so
    # pandas (>=3.0) permits assigning strings into them. The cleaning step
    # converts them back to numeric (non-numeric -> NaN -> imputed).
    df["Monthly_Salary"] = df["Monthly_Salary"].astype(object)
    df["Attendance_Percentage"] = df["Attendance_Percentage"].astype(object)
    n = len(df)
    rng = np.random.default_rng(RANDOM_SEED)

    # Helper to pick random row indices
    def pick_indices(frac: int) -> list[int]:
        k = max(1, int(n * frac / 100))
        return rng.choice(n, size=min(k, n), replace=False).tolist()

    # 1. Missing department values (~3%)
    for idx in pick_indices(3):
        df.at[idx, "Department"] = np.nan

    # 2. Missing salary values (~2%)
    for idx in pick_indices(2):
        df.at[idx, "Monthly_Salary"] = np.nan

    # 3. Missing performance ratings (~2.5%)
    for idx in pick_indices(2.5):
        df.at[idx, "Performance_Rating"] = np.nan

    # 4. Leading / trailing spaces on names and departments (~5%)
    for idx in pick_indices(5):
        df.at[idx, "Employee_Name"] = " " + str(df.at[idx, "Employee_Name"]) + " "
    for idx in pick_indices(5):
        dept = str(df.at[idx, "Department"])
        if pd.notna(dept):
            df.at[idx, "Department"] = " " + dept + " "

    # 5. Inconsistent capitalization (~5%)
    for idx in pick_indices(5):
        df.at[idx, "Department"] = str(df.at[idx, "Department"]).upper()
    for idx in pick_indices(5):
        df.at[idx, "Gender"] = str(df.at[idx, "Gender"]).lower()

    # 6. Inconsistent gender representations (~4%)
    gender_variants = ["M", "F", "MALE", "FEMALE", "m ", " f", "Male ", "female", "O", "other"]
    for idx in pick_indices(4):
        df.at[idx, "Gender"] = random.choice(gender_variants)

    # 7. Inconsistent department names (~4%)
    dept_variants = ["hr", "HR ", " Human Resources ", "IT", "information technology", "FINANCE", "sales", "marketing", "Ops", "legal"]
    for idx in pick_indices(4):
        df.at[idx, "Department"] = random.choice(dept_variants)

    # 8. Invalid categorical values (~3%)
    invalid_cats = ["UnknownDept", "N/A", "TBD", "OtherGender", "Executive", "Fulltime"]
    for idx in pick_indices(3):
        col = random.choice(["Department", "Employment_Status", "Education_Level", "Work_Location"])
        df.at[idx, col] = random.choice(invalid_cats)

    # 9. Invalid salary values (~3%)
    for idx in pick_indices(3):
        choice = random.choice(["negative", "zero", "text"])
        if choice == "negative":
            df.at[idx, "Monthly_Salary"] = -random.randint(1000, 5000)
        elif choice == "zero":
            df.at[idx, "Monthly_Salary"] = 0
        else:
            df.at[idx, "Monthly_Salary"] = "not_available"

    # 10. Invalid attendance percentages (~3%)
    for idx in pick_indices(3):
        choice = random.choice(["below_zero", "above_100", "text"])
        if choice == "below_zero":
            df.at[idx, "Attendance_Percentage"] = -random.randint(1, 50)
        elif choice == "above_100":
            df.at[idx, "Attendance_Percentage"] = 100 + random.randint(1, 50)
        else:
            df.at[idx, "Attendance_Percentage"] = "pending"

    # 11. Incorrect / mixed date formats (~6% of date columns)
    for col in ["Date_of_Birth", "Joining_Date", "Last_Promotion_Date"]:
        for idx in pick_indices(6):
            val = df.at[idx, col]
            if pd.isna(val):
                continue
            try:
                d = datetime.strptime(str(val), "%Y-%m-%d").date()
                df.at[idx, col] = _format_date_mixed(d)
            except (ValueError, TypeError):
                continue

    # 12. Impossible ages (~2%)
    for idx in pick_indices(2):
        df.at[idx, "Age"] = random.choice([150, -5, 200, 0])

    # 13. Future joining dates (~2%)
    future_date = date(CURRENT_YEAR + 1, random.randint(1, 12), random.randint(1, 28))
    for idx in pick_indices(2):
        df.at[idx, "Joining_Date"] = future_date.strftime("%Y-%m-%d")

    # 14. Negative training hours (~2%)
    for idx in pick_indices(2):
        df.at[idx, "Training_Hours"] = -round(random.uniform(1, 40), 1)

    # 15. Promotion dates before joining dates (~3%)
    for idx in pick_indices(3):
        d = df.at[idx, "Last_Promotion_Date"]
        try:
            prom_d = datetime.strptime(str(d), "%Y-%m-%d").date()
            join_d = datetime.strptime(str(df.at[idx, "Joining_Date"]), "%Y-%m-%d").date()
        except (ValueError, TypeError):
            continue
        if prom_d > join_d:
            # set promotion date before joining date
            early = join_d - timedelta(days=random.randint(1, 365))
            df.at[idx, "Last_Promotion_Date"] = early.strftime("%Y-%m-%d")

    # 16. Exact duplicate rows (~2% of rows duplicated)
    n_dups = max(1, int(n * 0.02))
    dup_indices = rng.choice(n, size=n_dups, replace=False).tolist()
    dup_rows = df.iloc[dup_indices].copy()
    df = pd.concat([df, dup_rows], ignore_index=True)

    # 17. Duplicate Employee_ID with conflicting data (~1.5%)
    n_conflict = max(1, int(n * 0.015))
    conflict_source = rng.choice(n, size=n_conflict, replace=False).tolist()
    for src_idx in conflict_source:
        new_row = df.iloc[src_idx].copy()
        emp_id = new_row["Employee_ID"]
        # Modify a couple of fields to create a conflict
        new_row["Monthly_Salary"] = random.randint(3000, 12000)
        new_row["Department"] = random.choice(DEPARTMENT_VALUES)
        new_row["Joining_Date"] = _format_date_mixed(
            _random_date(date(CURRENT_YEAR - 10, 1, 1), date(CURRENT_YEAR, 12, 31))
        )
        df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)

    # Shuffle to distribute issues randomly
    df = df.sample(frac=1, random_state=RANDOM_SEED).reset_index(drop=True)

    # Count injected issue summary for logging
    missing_dept = df["Department"].isna().sum()
    missing_salary = df["Monthly_Salary"].isna().sum()
    missing_rating = df["Performance_Rating"].isna().sum()
    dup_rows_count = df.duplicated(keep=False).sum()
    dup_ids = df["Employee_ID"].duplicated(keep=False).sum()

    logger.info(
        "Injected quality issues: missing dept=%d, missing salary=%d, missing rating=%d, "
        "duplicate rows=%d, duplicate Employee_IDs=%d, total rows=%d.",
        missing_dept, missing_salary, missing_rating, dup_rows_count, dup_ids, len(df),
    )
    return df


def generate_raw_dataset(n_records: int = N_RECORDS, output_path: str | None = None) -> pd.DataFrame:
    """Generate the raw HR dataset with quality issues and save it to CSV.

    Parameters
    ----------
    n_records : int
        Target number of records.
    output_path : str | None
        Where to write the CSV. Defaults to data/raw/hr_raw_data.csv.

    Returns
    -------
    pd.DataFrame
        The raw dataset (with intentional quality issues).
    """
    if output_path is None:
        output_path = RAW_DATA_PATH
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    clean_df = generate_clean_hr_data(n_records)
    raw_df = inject_quality_issues(clean_df)

    raw_df.to_csv(output_path, index=False, encoding="utf-8")
    logger.info("Saved raw dataset to %s (%d rows x %d cols)", output_path, len(raw_df), len(raw_df.columns))
    return raw_df


if __name__ == "__main__":
    generate_raw_dataset()
