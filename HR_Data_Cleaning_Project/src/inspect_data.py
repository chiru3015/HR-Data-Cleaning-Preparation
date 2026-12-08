"""Data inspection and profiling module.

Produces a data-quality summary BEFORE cleaning:
  - number of rows / columns
  - column names
  - data types
  - missing values per column
  - duplicate records
  - unique values in categorical columns
  - min / max numeric values
  - statistical summaries
  - potential invalid records

Results are saved to data/raw/data_quality_summary.txt and also returned as a
dictionary so other modules can reuse them.
"""

from pathlib import Path

import pandas as pd

from .constants import (
    CATEGORICAL_COLUMNS,
    DATE_COLUMNS,
    INSPECTION_SUMMARY_PATH,
    NUMERIC_COLUMNS,
    RAW_DATA_PATH,
)
from .logger import logger


def inspect_dataframe(df: pd.DataFrame, source_name: str = "dataset") -> dict:
    """Run a full inspection of a DataFrame and return a results dictionary.

    Parameters
    ----------
    df : pd.DataFrame
        DataFrame to inspect.
    source_name : str
        Human-readable name of the data source (for logging/reporting).

    Returns
    -------
    dict
        Inspection results keyed by category.
    """
    results: dict = {"source": source_name, "n_rows": int(len(df)), "n_cols": int(len(df.columns))}

    # 1-3. Rows, columns, column names
    results["column_names"] = list(df.columns)

    # 4. Data types
    results["data_types"] = {col: str(dtype) for col, dtype in df.dtypes.items()}

    # 5. Missing values per column
    missing = df.isna().sum()
    results["missing_values"] = {col: int(val) for col, val in missing.items()}
    results["total_missing"] = int(missing.sum())

    # 6. Duplicate records
    results["duplicate_rows"] = int(df.duplicated(keep=False).sum())
    results["duplicate_rows_unique"] = int(df.duplicated().sum())

    # 7. Unique values in categorical columns
    results["categorical_unique"] = {}
    for col in CATEGORICAL_COLUMNS:
        if col in df.columns:
            vals = df[col].dropna().unique().tolist()
            results["categorical_unique"][col] = {
                "n_unique": int(len(vals)),
                "values": [str(v) for v in vals][:50],  # cap for readability
            }

    # 8. Min / max numeric values
    results["numeric_minmax"] = {}
    for col in NUMERIC_COLUMNS:
        if col in df.columns:
            s = pd.to_numeric(df[col], errors="coerce")
            results["numeric_minmax"][col] = {
                "min": float(s.min()) if s.notna().any() else None,
                "max": float(s.max()) if s.notna().any() else None,
            }

    # 9. Statistical summaries (numeric columns only)
    numeric_df = df[NUMERIC_COLUMNS] if NUMERIC_COLUMNS else df
    numeric_df = numeric_df.apply(pd.to_numeric, errors="coerce")
    results["statistics"] = numeric_df.describe(include="all").round(2).to_dict()

    # 10. Potential invalid records (heuristic flags)
    invalid_flags = []
    for col in NUMERIC_COLUMNS:
        if col not in df.columns:
            continue
        s = pd.to_numeric(df[col], errors="coerce")
        # Negative where it should not be
        if col in ("Monthly_Salary", "Annual_Salary", "Training_Hours", "Overtime_Hours"):
            neg = int((s < 0).sum())
            if neg:
                invalid_flags.append(f"{col}: {neg} negative value(s)")
        if col == "Age":
            bad_age = int(((s < 0) | (s > 100)).sum())
            if bad_age:
                invalid_flags.append(f"{col}: {bad_age} out-of-range age(s)")
        if col == "Attendance_Percentage":
            bad_att = int(((s < 0) | (s > 100)).sum())
            if bad_att:
                invalid_flags.append(f"{col}: {bad_att} out-of-range attendance value(s)")
    results["potential_invalid_records"] = invalid_flags

    logger.info(
        "Inspected %s: %d rows, %d cols, missing=%d, duplicate rows=%d.",
        source_name, results["n_rows"], results["n_cols"],
        results["total_missing"], results["duplicate_rows"],
    )
    return results


def format_inspection_results(results: dict) -> str:
    """Render the inspection results as a human-readable text report."""
    lines = []
    lines.append("=" * 70)
    lines.append("INITIAL DATA QUALITY INSPECTION REPORT")
    lines.append("=" * 70)
    lines.append(f"Source: {results.get('source', 'dataset')}")
    lines.append(f"Number of rows: {results.get('n_rows', 'N/A')}")
    lines.append(f"Number of columns: {results.get('n_cols', 'N/A')}")
    lines.append("")

    lines.append("-" * 70)
    lines.append("COLUMN NAMES")
    lines.append("-" * 70)
    for col in results.get("column_names", []):
        lines.append(f"  - {col}")
    lines.append("")

    lines.append("-" * 70)
    lines.append("DATA TYPES")
    lines.append("-" * 70)
    for col, dtype in results.get("data_types", {}).items():
        lines.append(f"  {col:<28} {dtype}")
    lines.append("")

    lines.append("-" * 70)
    lines.append("MISSING VALUES PER COLUMN")
    lines.append("-" * 70)
    for col, val in results.get("missing_values", {}).items():
        marker = "  <-- MISSING" if val > 0 else ""
        lines.append(f"  {col:<28} {val}{marker}")
    lines.append(f"  {'TOTAL MISSING':<28} {results.get('total_missing', 0)}")
    lines.append("")

    lines.append("-" * 70)
    lines.append("DUPLICATE RECORDS")
    lines.append("-" * 70)
    lines.append(f"  Rows involved in duplicates (keep=False): {results.get('duplicate_rows', 0)}")
    lines.append(f"  Duplicate rows beyond first occurrence: {results.get('duplicate_rows_unique', 0)}")
    lines.append("")

    lines.append("-" * 70)
    lines.append("UNIQUE VALUES IN CATEGORICAL COLUMNS")
    lines.append("-" * 70)
    for col, info in results.get("categorical_unique", {}).items():
        lines.append(f"  {col}: {info['n_unique']} unique values")
        lines.append(f"    {', '.join(info['values'])}")
    lines.append("")

    lines.append("-" * 70)
    lines.append("MIN / MAX NUMERIC VALUES")
    lines.append("-" * 70)
    for col, info in results.get("numeric_minmax", {}).items():
        lines.append(f"  {col:<28} min={info['min']}, max={info['max']}")
    lines.append("")

    lines.append("-" * 70)
    lines.append("STATISTICAL SUMMARY (DESCRIBE)")
    lines.append("-" * 70)
    stats = results.get("statistics", {})
    if stats:
        # Print the first column as header row for readability
        cols = list(stats.keys())
        if cols:
            header = "statistic" + "".join(f"{c:>14}" for c in cols)
            lines.append(header)
            first_col_values = list(stats[cols[0]].keys()) if cols else []
            for stat_name in first_col_values:
                row = f"{stat_name:<12}" + "".join(f"{stats[c].get(stat_name, ''):>14}" for c in cols)
                lines.append(row)
    lines.append("")

    lines.append("-" * 70)
    lines.append("POTENTIAL INVALID RECORDS (HEURISTIC FLAGS)")
    lines.append("-" * 70)
    if results.get("potential_invalid_records"):
        for flag in results["potential_invalid_records"]:
            lines.append(f"  [!] {flag}")
    else:
        lines.append("  No heuristic invalid records detected.")
    lines.append("=" * 70)

    return "\n".join(lines)


def save_inspection_summary(results: dict, output_path: str | None = None) -> Path:
    """Save the inspection results to a text file.

    Parameters
    ----------
    results : dict
        Inspection results dictionary.
    output_path : str | None
        Destination path. Defaults to data/raw/data_quality_summary.txt.

    Returns
    -------
    pathlib.Path
        Path to the saved file.
    """
    if output_path is None:
        output_path = INSPECTION_SUMMARY_PATH
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    report_text = format_inspection_results(results)
    output_path.write_text(report_text, encoding="utf-8")
    logger.info("Saved initial data quality summary to %s", output_path)
    return output_path


def inspect_csv(csv_path: str | None = None) -> tuple[pd.DataFrame, dict]:
    """Load a CSV and run the full inspection, saving the summary.

    Parameters
    ----------
    csv_path : str | None
        Path to the CSV. Defaults to data/raw/hr_raw_data.csv.

    Returns
    -------
    (pd.DataFrame, dict)
        The loaded DataFrame and the inspection results dictionary.
    """
    if csv_path is None:
        csv_path = RAW_DATA_PATH
    csv_path = Path(csv_path)

    df = pd.read_csv(csv_path, encoding="utf-8")
    logger.info("Loaded %s: %d rows x %d cols", csv_path, len(df), len(df.columns))

    results = inspect_dataframe(df, source_name=str(csv_path.name))
    save_inspection_summary(results)
    return df, results


if __name__ == "__main__":
    from .logger import setup_logger
    setup_logger()
    df, results = inspect_csv()
    print(format_inspection_results(results))
