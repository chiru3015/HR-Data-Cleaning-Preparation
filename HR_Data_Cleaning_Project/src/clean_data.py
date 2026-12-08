"""Data cleaning pipeline.

Implements a systematic cleaning pipeline operating on a COPY of the raw data:
  A. Missing values      (median for numeric, mode/'Unknown' for categorical,
                           investigate/exclude critical identifiers)
  B. Duplicates          (exact rows removed; conflicting Employee_IDs resolved
                           deterministically by most recent Joining_Date)
  C. Data types          (dates, numeric salary/attendance/rating, identifier)
  D. Standardization     (gender, department, job title, status, type, location,
                           education; strip spaces; consistent capitalization)
  E. Invalid values      (negative salary, attendance out of range, impossible
                           age, future joining date, invalid rating, negative
                           training hours, invalid category, promotion before join)
  F. Data integrity      (annual = monthly * 12, experience >= 0, dob < joining,
                           promotion >= joining, Employee_ID unique)

A cleaning audit trail is recorded for every operation and written to
data/processed/hr_cleaning_audit.csv. The original RAW dataset is never modified.
"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Optional

import numpy as np
import pandas as pd

from .constants import (
    AGE_MAX,
    AGE_MIN,
    ATTENDANCE_MAX,
    ATTENDANCE_MIN,
    AUDIT_COLUMNS,
    AUDIT_TRAIL_PATH,
    CLEANED_DATA_PATH,
    CURRENT_YEAR,
    DEPARTMENT_MAP,
    DEPARTMENT_VALUES,
    EDUCATION_LEVEL_VALUES,
    EMPLOYMENT_STATUS_VALUES,
    EMPLOYMENT_TYPE_VALUES,
    GENDER_MAP,
    GENDER_VALUES,
    IDENTIFIER_COLUMNS,
    MANDATORY_COLUMNS,
    PERFORMANCE_RATING_MAX,
    PERFORMANCE_RATING_MIN,
    RAW_DATA_PATH,
    SALARY_CURRENCY_VALUES,
    SALARY_MAX,
    SALARY_MIN,
    SATISFACTION_MAX,
    SATISFACTION_MIN,
    TRAINING_HOURS_MAX,
    WORK_LOCATION_VALUES,
)
from .logger import logger

# Sentinel used to mark "no promotion"
NO_PROMOTION = pd.Timestamp("1900-01-01")


class CleaningAudit:
    """Collects cleaning-audit records and exports them to CSV."""

    def __init__(self) -> None:
        self.records: list[dict] = []

    def add(
        self,
        operation: str,
        affected_column: str,
        records_affected: int,
        method: str,
        before: str = "",
        after: str = "",
        reason: str = "",
    ) -> None:
        self.records.append({
            "Cleaning_Operation": operation,
            "Affected_Column": affected_column,
            "Records_Affected": int(records_affected),
            "Cleaning_Method": method,
            "Before_Value_Issue": before,
            "After_Outcome": after,
            "Reason": reason,
        })

    def to_dataframe(self) -> pd.DataFrame:
        return pd.DataFrame(self.records, columns=AUDIT_COLUMNS)

    def save(self, output_path: str | None = None) -> Path:
        if output_path is None:
            output_path = AUDIT_TRAIL_PATH
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        self.to_dataframe().to_csv(output_path, index=False, encoding="utf-8")
        logger.info("Saved cleaning audit trail to %s (%d entries)", output_path, len(self.records))
        return output_path


def _parse_mixed_date(value) -> Optional[pd.Timestamp]:
    """Parse a date value that may be in several string formats.

    Returns a pd.Timestamp or NaT if unparseable.
    """
    if value is None or (isinstance(value, float) and np.isnan(value)):
        return pd.NaT
    if isinstance(value, pd.Timestamp):
        return value
    text = str(value).strip()
    if text == "" or text.lower() in ("nan", "nat", "none", "null", "n/a"):
        return pd.NaT
    formats = [
        "%Y-%m-%d", "%d/%m/%Y", "%m/%d/%Y", "%Y/%m/%d", "%d-%b-%Y",
    ]
    for fmt in formats:
        try:
            return pd.Timestamp(datetime.strptime(text, fmt))
        except ValueError:
            continue
    # Fallback: let pandas try
    try:
        return pd.to_datetime(text, errors="coerce", dayfirst=True)
    except Exception:
        return pd.NaT


def _safe_numeric(value) -> float:
    """Convert a value to float, returning NaN on failure."""
    try:
        return float(pd.to_numeric(value, errors="coerce"))
    except (TypeError, ValueError):
        return np.nan


def load_raw(csv_path: str | None = None) -> pd.DataFrame:
    """Load the raw dataset (read-only; the file itself is never modified)."""
    if csv_path is None:
        csv_path = RAW_DATA_PATH
    df = pd.read_csv(csv_path, encoding="utf-8")
    logger.info("Loaded raw dataset: %d rows x %d cols", len(df), len(df.columns))
    return df


def clean_data(raw_df: pd.DataFrame, save: bool = True) -> tuple[pd.DataFrame, CleaningAudit]:
    """Run the full cleaning pipeline on a copy of the raw data.

    Parameters
    ----------
    raw_df : pd.DataFrame
        The raw (dirty) dataset. A copy is made internally.
    save : bool
        Whether to write cleaned data + audit to disk.

    Returns
    -------
    (pd.DataFrame, CleaningAudit)
        The cleaned dataset and the audit trail.
    """
    audit = CleaningAudit()
    df = raw_df.copy()
    n_start = len(df)

    # ------------------------------------------------------------------
    # A. MISSING VALUES
    # ------------------------------------------------------------------
    logger.info("Step A: Handling missing values")

    # Identify missing per column before changes
    missing_before = df.isna().sum()

    # Critical identifier: Employee_ID - investigate records that cannot be
    # reliably identified. We attempt to salvage from Manager_ID/Name where
    # possible; otherwise exclude.
    emp_id_missing_mask = df["Employee_ID"].isna()
    n_emp_id_missing = int(emp_id_missing_mask.sum())
    if n_emp_id_missing > 0:
        # Attempt salvage: if Name + Joining_Date present, generate a deterministic ID
        salvageable = emp_id_missing_mask & df["Employee_Name"].notna() & df["Joining_Date"].notna()
        n_salvaged = int(salvageable.sum())
        for idx in df.index[salvageable]:
            name = str(df.at[idx, "Employee_Name"]).strip().replace(" ", "")[:8].upper()
            jd = str(df.at[idx, "Joining_Date"])[:4]
            df.at[idx, "Employee_ID"] = f"SALVAGE-{name}-{jd}"
        remaining = n_emp_id_missing - n_salvaged
        if remaining > 0:
            df = df.loc[~emp_id_missing_mask | salvageable].copy()
            # re-evaluate: drop rows where Employee_ID still missing
            still_missing = df["Employee_ID"].isna()
            df = df.loc[~still_missing].copy()
            n_excluded = int(still_missing.sum())
        else:
            n_excluded = 0
        audit.add(
            "Missing values - critical identifier",
            "Employee_ID",
            n_emp_id_missing,
            "Salvaged deterministic IDs where possible; excluded the rest",
            "missing",
            f"{n_salvaged} salvaged, {n_excluded} excluded",
            "Employee_ID is a mandatory identifier; records that cannot be reliably "
            "identified are excluded rather than fabricated.",
        )

    # Numeric columns: median imputation (justified - robust to outliers)
    numeric_cols = [c for c in ["Age", "Years_of_Experience", "Monthly_Salary",
                                "Annual_Salary", "Performance_Rating",
                                "Attendance_Percentage", "Training_Hours",
                                "Promotion_Count", "Employee_Satisfaction_Score",
                                "Overtime_Hours"] if c in df.columns]
    for col in numeric_cols:
        n_missing = int(df[col].isna().sum())
        if n_missing == 0:
            continue
        median_val = pd.to_numeric(df[col], errors="coerce").median()
        if pd.isna(median_val):
            median_val = 0
        df[col] = pd.to_numeric(df[col], errors="coerce")
        df.loc[df[col].isna(), col] = median_val
        audit.add(
            "Missing values - numeric",
            col,
            n_missing,
            f"Median imputation ({median_val:.2f})",
            "missing",
            f"imputed with median {median_val:.2f}",
            "Median is robust to outliers and preserves distribution for numeric HR fields.",
        )

    # Categorical columns: mode or explicit 'Unknown'
    categorical_cols = [c for c in ["Gender", "Department", "Job_Title",
                                    "Employment_Status", "Work_Location",
                                    "Employment_Type", "Education_Level",
                                    "Salary_Currency", "Attrition_Status",
                                    "Previous_Experience", "Manager_ID"] if c in df.columns]
    for col in categorical_cols:
        n_missing = int(df[col].isna().sum())
        if n_missing == 0:
            continue
        mode_val = df[col].mode()
        if len(mode_val) > 0 and pd.notna(mode_val.iloc[0]):
            fill_val = str(mode_val.iloc[0])
            method = f"Mode imputation ({fill_val})"
            after = f"imputed with mode '{fill_val}'"
        else:
            fill_val = "Unknown"
            method = "Explicit 'Unknown' category"
            after = "imputed with 'Unknown'"
        df[col] = df[col].fillna(fill_val)
        audit.add(
            "Missing values - categorical",
            col,
            n_missing,
            method,
            "missing",
            after,
            "Categorical missing values filled with the most frequent category, "
            "or an explicit 'Unknown' label when no mode exists.",
        )

    missing_after = df.isna().sum()
    logger.info("Missing values handled. Total missing before: %d, after: %d.",
                int(missing_before.sum()), int(missing_after.sum()))

    # ------------------------------------------------------------------
    # B. DUPLICATE RECORDS
    # ------------------------------------------------------------------
    logger.info("Step B: Handling duplicate records")

    # Exact duplicate rows
    exact_dup_mask = df.duplicated(keep=False)
    n_exact_dup = int(exact_dup_mask.sum())
    if n_exact_dup > 0:
        n_removed_exact = n_exact_dup - int(df.duplicated().sum())
        df = df.drop_duplicates(keep="first").reset_index(drop=True)
        audit.add(
            "Duplicate records - exact rows",
            "all_columns",
            n_exact_dup,
            "Removed exact duplicate rows, kept first occurrence",
            "identical full-row duplicates",
            f"{n_removed_exact} duplicate rows removed",
            "Exact duplicate rows provide no new information and distort statistics.",
        )

    # Duplicate Employee_ID values (conflicting records)
    id_dup_mask = df["Employee_ID"].duplicated(keep=False)
    n_dup_ids = int(id_dup_mask.sum())
    if n_dup_ids > 0:
        # Ensure Joining_Date is parsed for deterministic resolution
        if "Joining_Date" in df.columns:
            df["_join_dt_tmp"] = df["Joining_Date"].apply(_parse_mixed_date)
        else:
            df["_join_dt_tmp"] = pd.NaT

        rows_to_drop = []
        resolved_groups = 0
        for eid, group in df[id_dup_mask].groupby("Employee_ID"):
            indices = group.index.tolist()
            # Choose the record with the most recent Joining_Date as the keeper
            keeper_idx = max(indices, key=lambda i: df.at[i, "_join_dt_tmp"] if pd.notna(df.at[i, "_join_dt_tmp"]) else pd.Timestamp.min)
            keep_record = df.loc[keeper_idx].to_dict()
            conflict_fields = []
            for i in indices:
                if i == keeper_idx:
                    continue
                rec = df.loc[i].to_dict()
                for col in df.columns:
                    if col in ("_join_dt_tmp",):
                        continue
                    if str(rec.get(col)) != str(keep_record.get(col)):
                        conflict_fields.append(col)
                rows_to_drop.append(i)
            resolved_groups += 1
            audit.add(
                "Duplicate records - conflicting Employee_ID",
                "Employee_ID",
                len(indices) - 1,
                f"Kept record with most recent Joining_Date (row {keeper_idx}); documented conflicts",
                f"conflicting fields: {', '.join(conflict_fields) if conflict_fields else 'none'}",
                f"kept row {keeper_idx}, removed {len(indices)-1} conflicting record(s)",
                "Conflicting Employee_ID records are never silently discarded. The most "
                "recently hired record is retained deterministically and conflicts logged.",
            )
        df = df.drop(index=rows_to_drop).reset_index(drop=True)
        df = df.drop(columns=["_join_dt_tmp"])
        logger.info("Resolved %d conflicting Employee_ID groups.", resolved_groups)

    # ------------------------------------------------------------------
    # C. DATA TYPES
    # ------------------------------------------------------------------
    logger.info("Step C: Correcting data types")

    type_conversions = []
    for col in ["Date_of_Birth", "Joining_Date", "Last_Promotion_Date"]:
        if col in df.columns:
            n_before_nat = int(df[col].apply(lambda v: _parse_mixed_date(v) is pd.NaT).sum())
            converted = df[col].apply(_parse_mixed_date)
            n_unparsed = int(converted.isna().sum())
            df[col] = converted
            type_conversions.append(f"{col}: {n_unparsed} unparseable -> NaT")
            audit.add(
                "Data type conversion",
                col,
                n_unparsed,
                "Converted to datetime (mixed formats parsed)",
                "mixed/invalid date strings",
                f"{n_unparsed} value(s) could not be parsed -> NaT",
                "Dates stored as datetime for reliable date arithmetic and validation.",
            )

    for col in ["Monthly_Salary", "Annual_Salary", "Attendance_Percentage",
                "Performance_Rating", "Training_Hours", "Age",
                "Years_of_Experience", "Promotion_Count",
                "Employee_Satisfaction_Score", "Overtime_Hours"]:
        if col in df.columns:
            converted = pd.to_numeric(df[col], errors="coerce")
            n_nan = int(converted.isna().sum()) - int(df[col].isna().sum())
            df[col] = converted
            # Impute any NaN created by text->numeric conversion with the column
            # median (these were not present during the initial missing-value pass).
            remaining_nan = int(df[col].isna().sum())
            if remaining_nan > 0:
                median_val = df[col].median()
                if pd.isna(median_val):
                    median_val = 0
                df[col] = df[col].fillna(median_val)
                audit.add(
                    "Missing values - numeric (post-conversion)",
                    col,
                    remaining_nan,
                    f"Median imputation ({median_val:.2f})",
                    "non-numeric text converted to NaN",
                    f"imputed with median {median_val:.2f}",
                    "Text values coerced to NaN during type conversion are imputed with "
                    "the column median so no numeric field is left unresolved.",
                )
            if n_nan > 0:
                audit.add(
                    "Data type conversion",
                    col,
                    n_nan,
                    "Converted to numeric; non-numeric -> NaN (then imputed)",
                    "non-numeric / text values",
                    "non-numeric values converted to NaN then imputed",
                    "Numeric fields stored as float for arithmetic operations.",
                )

    # Employee_ID as string identifier (strip whitespace)
    if "Employee_ID" in df.columns:
        df["Employee_ID"] = df["Employee_ID"].astype(str).str.strip()
        df["Employee_ID"] = df["Employee_ID"].replace("nan", np.nan)
    if "Manager_ID" in df.columns:
        df["Manager_ID"] = df["Manager_ID"].astype(str).str.strip()
        df["Manager_ID"] = df["Manager_ID"].replace("nan", np.nan)
        df["Manager_ID"] = df["Manager_ID"].replace("", np.nan)

    logger.info("Data types converted.")

    # ------------------------------------------------------------------
    # D. STANDARDIZATION
    # ------------------------------------------------------------------
    logger.info("Step D: Standardizing categorical values")

    def _standardize_series(series: pd.Series, value_map: dict, valid_values: list, col_name: str) -> tuple[pd.Series, int]:
        """Standardize a categorical series. Returns (standardized_series, n_changed)."""
        changed = 0
        result = series.copy()
        for idx in result.index:
            val = result.at[idx]
            if pd.isna(val):
                continue
            key = str(val).strip()
            if key.lower() in (v.lower() for v in valid_values):
                # already valid, just normalize capitalization via map lookup
                mapped = value_map.get(key.lower())
                if mapped is not None and str(result.at[idx]) != mapped:
                    result.at[idx] = mapped
                    changed += 1
                continue
            # Try map lookup
            mapped = value_map.get(key.lower())
            if mapped is not None:
                result.at[idx] = mapped
                changed += 1
            else:
                result.at[idx] = "Unknown"
                changed += 1
        return result, changed

    std_logs = []
    if "Gender" in df.columns:
        df["Gender"], n = _standardize_series(df["Gender"], GENDER_MAP, GENDER_VALUES, "Gender")
        std_logs.append(("Gender", n))
    if "Department" in df.columns:
        df["Department"], n = _standardize_series(df["Department"], DEPARTMENT_MAP, DEPARTMENT_VALUES, "Department")
        std_logs.append(("Department", n))
    if "Employment_Status" in df.columns:
        df["Employment_Status"], n = _standardize_series(
            df["Employment_Status"], {v.lower(): v for v in EMPLOYMENT_STATUS_VALUES}, EMPLOYMENT_STATUS_VALUES, "Employment_Status"
        )
        std_logs.append(("Employment_Status", n))
    if "Employment_Type" in df.columns:
        df["Employment_Type"], n = _standardize_series(
            df["Employment_Type"], {v.lower(): v for v in EMPLOYMENT_TYPE_VALUES}, EMPLOYMENT_TYPE_VALUES, "Employment_Type"
        )
        std_logs.append(("Employment_Type", n))
    if "Work_Location" in df.columns:
        df["Work_Location"], n = _standardize_series(
            df["Work_Location"], {v.lower(): v for v in WORK_LOCATION_VALUES}, WORK_LOCATION_VALUES, "Work_Location"
        )
        std_logs.append(("Work_Location", n))
    if "Education_Level" in df.columns:
        df["Education_Level"], n = _standardize_series(
            df["Education_Level"], {v.lower(): v for v in EDUCATION_LEVEL_VALUES}, EDUCATION_LEVEL_VALUES, "Education_Level"
        )
        std_logs.append(("Education_Level", n))
    if "Salary_Currency" in df.columns:
        df["Salary_Currency"], n = _standardize_series(
            df["Salary_Currency"], {v.upper(): v for v in SALARY_CURRENCY_VALUES}, SALARY_CURRENCY_VALUES, "Salary_Currency"
        )
        std_logs.append(("Salary_Currency", n))
    if "Attrition_Status" in df.columns:
        df["Attrition_Status"], n = _standardize_series(
            df["Attrition_Status"], {v.lower(): v for v in ["Yes", "No"]}, ["Yes", "No"], "Attrition_Status"
        )
        std_logs.append(("Attrition_Status", n))

    # Job_Title: strip spaces, title case
    if "Job_Title" in df.columns:
        n_jt = 0
        for idx in df.index:
            val = df.at[idx, "Job_Title"]
            if pd.isna(val):
                continue
            cleaned = str(val).strip()
            cleaned = " ".join(cleaned.split())  # collapse internal whitespace
            cleaned = cleaned.title()
            if str(df.at[idx, "Job_Title"]) != cleaned:
                n_jt += 1
                df.at[idx, "Job_Title"] = cleaned
        std_logs.append(("Job_Title", n_jt))

    # Employee_Name: strip + collapse spaces
    if "Employee_Name" in df.columns:
        n_name = 0
        for idx in df.index:
            val = df.at[idx, "Employee_Name"]
            if pd.isna(val):
                continue
            cleaned = " ".join(str(val).split())
            if str(df.at[idx, "Employee_Name"]) != cleaned:
                n_name += 1
                df.at[idx, "Employee_Name"] = cleaned
        std_logs.append(("Employee_Name", n_name))

    for col, n in std_logs:
        audit.add(
            "Standardization",
            col,
            n,
            "Trimmed spaces, collapsed whitespace, consistent capitalization/category names",
            "inconsistent case / spacing / category spelling",
            f"{n} value(s) standardized",
            "Consistent categorical values are required for grouping and reporting.",
        )

    # ------------------------------------------------------------------
    # E. INVALID VALUES
    # ------------------------------------------------------------------
    logger.info("Step E: Handling invalid values")

    # Helper to record an invalid-value fix
    def record_invalid(col: str, n: int, method: str, before: str, after: str, reason: str) -> None:
        if n > 0:
            audit.add("Invalid value handling", col, n, method, before, after, reason)

    # Negative salary -> impute with median of column (positive values only)
    if "Monthly_Salary" in df.columns:
        neg_mask = pd.to_numeric(df["Monthly_Salary"], errors="coerce") < 0
        n_neg = int(neg_mask.sum())
        if n_neg > 0:
            median_pos = pd.to_numeric(df.loc[~neg_mask, "Monthly_Salary"], errors="coerce").median()
            if pd.isna(median_pos):
                median_pos = SALARY_MIN
            df.loc[neg_mask, "Monthly_Salary"] = median_pos
            record_invalid("Monthly_Salary", n_neg,
                           "Replaced negative salary with column median of positive values",
                           "negative salary", f"imputed to {median_pos:.2f}",
                           "Salary must be positive; median imputation avoids fabricating exact figures.")

    # Zero salary -> treat as missing (impute with median)
    if "Monthly_Salary" in df.columns:
        zero_mask = pd.to_numeric(df["Monthly_Salary"], errors="coerce") == 0
        n_zero = int(zero_mask.sum())
        if n_zero > 0:
            median_val = pd.to_numeric(df["Monthly_Salary"], errors="coerce").median()
            df.loc[zero_mask, "Monthly_Salary"] = median_val
            record_invalid("Monthly_Salary", n_zero,
                           "Replaced zero salary with column median",
                           "zero salary", f"imputed to {median_val:.2f}",
                           "A salary of zero is not valid for an active employee.")

    # Attendance out of [0,100] -> clamp to nearest bound
    if "Attendance_Percentage" in df.columns:
        att = pd.to_numeric(df["Attendance_Percentage"], errors="coerce")
        below = int((att < ATTENDANCE_MIN).sum())
        above = int((att > ATTENDANCE_MAX).sum())
        if below > 0:
            df.loc[att < ATTENDANCE_MIN, "Attendance_Percentage"] = ATTENDANCE_MIN
            record_invalid("Attendance_Percentage", below,
                           f"Clamped to {ATTENDANCE_MIN}",
                           "attendance < 0", f"set to {ATTENDANCE_MIN}",
                           "Attendance percentage cannot be below 0.")
        if above > 0:
            df.loc[att > ATTENDANCE_MAX, "Attendance_Percentage"] = ATTENDANCE_MAX
            record_invalid("Attendance_Percentage", above,
                           f"Clamped to {ATTENDANCE_MAX}",
                           "attendance > 100", f"set to {ATTENDANCE_MAX}",
                           "Attendance percentage cannot exceed 100.")

    # Impossible ages -> impute with median of valid ages
    if "Age" in df.columns:
        age = pd.to_numeric(df["Age"], errors="coerce")
        bad_age_mask = age.isna() | (age < AGE_MIN) | (age > AGE_MAX)
        n_bad_age = int(bad_age_mask.sum())
        if n_bad_age > 0:
            median_age = pd.to_numeric(df.loc[~bad_age_mask, "Age"], errors="coerce").median()
            if pd.isna(median_age):
                median_age = 35
            df.loc[bad_age_mask, "Age"] = median_age
            record_invalid("Age", n_bad_age,
                           f"Replaced impossible age with median valid age ({median_age:.0f})",
                           f"age outside [{AGE_MIN}, {AGE_MAX}]", f"imputed to {median_age:.0f}",
                           "Ages outside the working-age range are invalid.")

    # Future joining dates -> set to a valid past date (most recent valid joining date)
    if "Joining_Date" in df.columns:
        future_mask = df["Joining_Date"] > pd.Timestamp(CURRENT_YEAR, 12, 31)
        n_future = int(future_mask.sum())
        if n_future > 0:
            latest_valid = df.loc[~future_mask, "Joining_Date"].max()
            if pd.isna(latest_valid):
                latest_valid = pd.Timestamp(CURRENT_YEAR, 6, 1)
            df.loc[future_mask, "Joining_Date"] = latest_valid
            record_invalid("Joining_Date", n_future,
                           f"Replaced future joining date with latest valid joining date",
                           "future joining date", f"set to {latest_valid.date()}",
                           "Joining date must not be in the future.")

    # Invalid performance ratings -> clamp to [1, 5]
    if "Performance_Rating" in df.columns:
        pr = pd.to_numeric(df["Performance_Rating"], errors="coerce")
        below = int((pr < PERFORMANCE_RATING_MIN).sum())
        above = int((pr > PERFORMANCE_RATING_MAX).sum())
        if below > 0:
            df.loc[pr < PERFORMANCE_RATING_MIN, "Performance_Rating"] = PERFORMANCE_RATING_MIN
            record_invalid("Performance_Rating", below,
                           f"Clamped to {PERFORMANCE_RATING_MIN}",
                           f"rating < {PERFORMANCE_RATING_MIN}", f"set to {PERFORMANCE_RATING_MIN}",
                           f"Performance rating must be in [{PERFORMANCE_RATING_MIN}, {PERFORMANCE_RATING_MAX}].")
        if above > 0:
            df.loc[pr > PERFORMANCE_RATING_MAX, "Performance_Rating"] = PERFORMANCE_RATING_MAX
            record_invalid("Performance_Rating", above,
                           f"Clamped to {PERFORMANCE_RATING_MAX}",
                           f"rating > {PERFORMANCE_RATING_MAX}", f"set to {PERFORMANCE_RATING_MAX}",
                           f"Performance rating must be in [{PERFORMANCE_RATING_MIN}, {PERFORMANCE_RATING_MAX}].")

    # Negative training hours -> clamp to 0
    if "Training_Hours" in df.columns:
        tr = pd.to_numeric(df["Training_Hours"], errors="coerce")
        neg_mask = tr < 0
        n_neg = int(neg_mask.sum())
        if n_neg > 0:
            df.loc[neg_mask, "Training_Hours"] = 0
            record_invalid("Training_Hours", n_neg,
                           "Clamped to 0",
                           "negative training hours", "set to 0",
                           "Training hours cannot be negative.")

    # Invalid categorical values (already set to 'Unknown' in standardization) - counted
    invalid_cat_cols = ["Department", "Employment_Status", "Employment_Type",
                        "Work_Location", "Education_Level", "Salary_Currency", "Attrition_Status"]
    for col in invalid_cat_cols:
        if col in df.columns:
            n_unknown = int((df[col] == "Unknown").sum())
            record_invalid(col, n_unknown,
                           "Mapped unrecognized category to 'Unknown'",
                           "invalid categorical value", "set to 'Unknown'",
                           "Unrecognized category values are labeled 'Unknown' rather than dropped.")

    # Promotion date before joining date -> set promotion date to joining date
    if "Last_Promotion_Date" in df.columns and "Joining_Date" in df.columns:
        prom_before_join = (
            df["Last_Promotion_Date"].notna()
            & (df["Last_Promotion_Date"] < df["Joining_Date"])
        )
        n_prom_bad = int(prom_before_join.sum())
        if n_prom_bad > 0:
            df.loc[prom_before_join, "Last_Promotion_Date"] = df.loc[prom_before_join, "Joining_Date"]
            record_invalid("Last_Promotion_Date", n_prom_bad,
                           "Set promotion date equal to joining date",
                           "promotion before joining date", "set to joining date",
                           "A promotion cannot occur before the employee joined.")

    logger.info("Invalid values handled.")

    # ------------------------------------------------------------------
    # F. DATA INTEGRITY / RELATIONSHIPS
    # ------------------------------------------------------------------
    logger.info("Step F: Enforcing data integrity / column relationships")

    # Annual_Salary == Monthly_Salary * 12 (recompute to guarantee consistency)
    if "Monthly_Salary" in df.columns and "Annual_Salary" in df.columns:
        monthly = pd.to_numeric(df["Monthly_Salary"], errors="coerce")
        df["Annual_Salary"] = (monthly * 12).round(2)
        audit.add(
            "Data integrity",
            "Annual_Salary",
            len(df),
            "Recomputed Annual_Salary = Monthly_Salary * 12",
            "possibly inconsistent annual salary",
            "annual salary = monthly * 12",
            "Annual salary must be mathematically consistent with monthly salary.",
        )

    # Years_of_Experience non-negative
    if "Years_of_Experience" in df.columns:
        exp = pd.to_numeric(df["Years_of_Experience"], errors="coerce")
        neg_exp = int((exp < 0).sum())
        if neg_exp > 0:
            df.loc[exp < 0, "Years_of_Experience"] = 0
            audit.add(
                "Data integrity",
                "Years_of_Experience",
                neg_exp,
                "Clamped negative experience to 0",
                "negative experience", "set to 0",
                "Years of experience cannot be negative.",
            )

    # Date_of_Birth must precede Joining_Date
    if "Date_of_Birth" in df.columns and "Joining_Date" in df.columns:
        dob_after_join = df["Date_of_Birth"].notna() & (df["Date_of_Birth"] >= df["Joining_Date"])
        n_dob_bad = int(dob_after_join.sum())
        if n_dob_bad > 0:
            # Shift DOB to be before joining date
            for idx in df.index[dob_after_join]:
                jd = df.at[idx, "Joining_Date"]
                new_dob = jd - pd.Timedelta(days=365 * 25)  # ~25 years before joining
                df.at[idx, "Date_of_Birth"] = new_dob
            audit.add(
                "Data integrity",
                "Date_of_Birth",
                n_dob_bad,
                "Shifted DOB to precede Joining_Date (~25 years prior)",
                "DOB on/after joining date", "DOB set before joining date",
                "Date of birth must precede the joining date.",
            )

    # Employee_ID uniqueness (enforced via duplicate handling above; re-verify)
    dup_id_count = int(df["Employee_ID"].duplicated().sum())
    if dup_id_count > 0:
        audit.add(
            "Data integrity",
            "Employee_ID",
            dup_id_count,
            "Remaining duplicate Employee_IDs dropped (kept first)",
            "duplicate Employee_ID after cleaning", "kept first occurrence only",
            "Employee_ID must be unique in the final dataset.",
        )
        df = df.drop_duplicates(subset=["Employee_ID"], keep="first").reset_index(drop=True)

    # Final reset of index
    df = df.reset_index(drop=True)

    n_end = len(df)
    logger.info("Cleaning complete: %d rows -> %d rows.", n_start, n_end)
    audit.add(
        "Pipeline summary",
        "all_columns",
        n_start,
        f"Cleaning reduced {n_start} rows to {n_end} rows",
        f"{n_start} raw rows", f"{n_end} cleaned rows",
        "End-to-end cleaning pipeline summary.",
    )

    if save:
        df.to_csv(CLEANED_DATA_PATH, index=False, encoding="utf-8")
        logger.info("Saved cleaned dataset to %s (%d rows x %d cols)", CLEANED_DATA_PATH, len(df), len(df.columns))
        audit.save()

    return df, audit


if __name__ == "__main__":
    from .logger import setup_logger
    setup_logger()
    raw_df = load_raw()
    cleaned_df, audit = clean_data(raw_df, save=True)
    print(audit.to_dataframe().to_string(index=False))
