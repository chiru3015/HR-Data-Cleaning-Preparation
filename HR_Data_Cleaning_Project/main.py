"""HR Data Cleaning & Preparation System - main execution pipeline.

Execution order (12 steps):
  STEP 1: Generate the raw HR dataset.
  STEP 2: Inspect the raw dataset.
  STEP 3: Produce the initial data quality report.
  STEP 4: Clean and standardize the dataset.
  STEP 5: Generate the cleaning audit trail.
  STEP 6: Validate the cleaned dataset.
  STEP 7: Perform descriptive HR analysis.
  STEP 8: Generate charts.
  STEP 9: Export the cleaned CSV.
  STEP 10: Generate the Excel workbook.
  STEP 11: Generate the PDF methodology report.
  STEP 12: Display the final execution summary.

Run with:  python main.py
"""

import sys
from pathlib import Path

# Ensure the src package is importable when run as a script
sys.path.insert(0, str(Path(__file__).resolve().parent))

from src.logger import logger, setup_logger
from src.generate_data import generate_raw_dataset
from src.inspect_data import inspect_csv, format_inspection_results
from src.clean_data import load_raw, clean_data
from src.validate_data import validate_csv, overall_passed
from src.analyze_data import load_cleaned, compute_statistics, generate_charts
from src.export_reports import run_export
from src.constants import RAW_DATA_PATH, CLEANED_DATA_PATH


def print_header(text: str) -> None:
    logger.info("\n" + "=" * 70)
    logger.info("STEP: %s", text)
    logger.info("=" * 70)


def main() -> int:
    setup_logger()
    logger.info("HR Data Cleaning & Preparation System - starting pipeline")

    overall_success = True
    step_results: list[tuple[str, bool, str]] = []

    # ------------------------------------------------------------------
    # STEP 1: Generate the raw HR dataset
    # ------------------------------------------------------------------
    print_header("1 - Generate the raw HR dataset")
    try:
        raw_df = generate_raw_dataset()
        step_results.append(("STEP 1 - Generate raw dataset", True,
                             f"{len(raw_df)} rows x {len(raw_df.columns)} columns"))
        logger.info("STEP 1 complete: raw dataset generated.")
    except Exception as exc:
        logger.exception("STEP 1 failed: %s", exc)
        step_results.append(("STEP 1 - Generate raw dataset", False, str(exc)))
        overall_success = False
        _print_summary(step_results, overall_success)
        return 1

    # ------------------------------------------------------------------
    # STEP 2: Inspect the raw dataset
    # ------------------------------------------------------------------
    print_header("2 - Inspect the raw dataset")
    try:
        df, results = inspect_csv()
        step_results.append(("STEP 2 - Inspect raw dataset", True,
                             f"{results['n_rows']} rows, {results['n_cols']} cols, "
                             f"{results['total_missing']} missing values"))
        logger.info("STEP 2 complete: dataset inspected.")
    except Exception as exc:
        logger.exception("STEP 2 failed: %s", exc)
        step_results.append(("STEP 2 - Inspect raw dataset", False, str(exc)))
        overall_success = False
        _print_summary(step_results, overall_success)
        return 1

    # ------------------------------------------------------------------
    # STEP 3: Produce the initial data quality report
    # ------------------------------------------------------------------
    print_header("3 - Produce the initial data quality report")
    try:
        report_text = format_inspection_results(results)
        logger.info("\n%s", report_text)
        step_results.append(("STEP 3 - Data quality report", True,
                             "saved to data/raw/data_quality_summary.txt"))
        logger.info("STEP 3 complete: initial data quality report produced.")
    except Exception as exc:
        logger.exception("STEP 3 failed: %s", exc)
        step_results.append(("STEP 3 - Data quality report", False, str(exc)))
        overall_success = False
        _print_summary(step_results, overall_success)
        return 1

    # ------------------------------------------------------------------
    # STEP 4: Clean and standardize the dataset
    # ------------------------------------------------------------------
    print_header("4 - Clean and standardize the dataset")
    try:
        raw_df = load_raw()
        cleaned_df, audit = clean_data(raw_df, save=True)
        step_results.append(("STEP 4 - Clean and standardize", True,
                             f"{len(raw_df)} -> {len(cleaned_df)} rows"))
        logger.info("STEP 4 complete: dataset cleaned.")
    except Exception as exc:
        logger.exception("STEP 4 failed: %s", exc)
        step_results.append(("STEP 4 - Clean and standardize", False, str(exc)))
        overall_success = False
        _print_summary(step_results, overall_success)
        return 1

    # ------------------------------------------------------------------
    # STEP 5: Generate the cleaning audit trail
    # ------------------------------------------------------------------
    print_header("5 - Generate the cleaning audit trail")
    try:
        audit_path = audit.save()
        n_entries = len(audit.records)
        step_results.append(("STEP 5 - Cleaning audit trail", True,
                             f"{n_entries} entries saved to {audit_path}"))
        logger.info("STEP 5 complete: audit trail generated (%d entries).", n_entries)
    except Exception as exc:
        logger.exception("STEP 5 failed: %s", exc)
        step_results.append(("STEP 5 - Cleaning audit trail", False, str(exc)))
        overall_success = False
        _print_summary(step_results, overall_success)
        return 1

    # ------------------------------------------------------------------
    # STEP 6: Validate the cleaned dataset
    # ------------------------------------------------------------------
    print_header("6 - Validate the cleaned dataset")
    try:
        validation_df, passed = validate_csv(cleaned_path=CLEANED_DATA_PATH,
                                             raw_path=RAW_DATA_PATH)
        validation_passed = overall_passed(validation_df)
        n_pass = int((validation_df["Status"] == "PASS").sum())
        n_fail = int((validation_df["Status"] == "FAIL").sum())
        step_results.append(("STEP 6 - Validate cleaned dataset",
                             validation_passed,
                             f"{n_pass} PASS, {n_fail} FAIL"))
        if not validation_passed:
            logger.warning("Validation did not fully pass. Continuing to generate reports, "
                           "but review failures before downstream use.")
        logger.info("STEP 6 complete: validation run (%d PASS, %d FAIL).", n_pass, n_fail)
    except Exception as exc:
        logger.exception("STEP 6 failed: %s", exc)
        step_results.append(("STEP 6 - Validate cleaned dataset", False, str(exc)))
        overall_success = False
        # Validation is critical; we still attempt reporting so the user sees output
        validation_df = None

    # ------------------------------------------------------------------
    # STEP 7: Perform descriptive HR analysis
    # ------------------------------------------------------------------
    print_header("7 - Perform descriptive HR analysis")
    try:
        cleaned_df = load_cleaned()
        statistics = compute_statistics(cleaned_df)
        step_results.append(("STEP 7 - Descriptive HR analysis", True,
                             f"{statistics.get('total_employees', 'N/A')} employees analyzed"))
        logger.info("STEP 7 complete: descriptive statistics computed.")
    except Exception as exc:
        logger.exception("STEP 7 failed: %s", exc)
        step_results.append(("STEP 7 - Descriptive HR analysis", False, str(exc)))
        overall_success = False
        statistics = {}

    # ------------------------------------------------------------------
    # STEP 8: Generate charts
    # ------------------------------------------------------------------
    print_header("8 - Generate charts")
    try:
        chart_paths = generate_charts(cleaned_df)
        step_results.append(("STEP 8 - Generate charts", True,
                             f"{len(chart_paths)} charts in reports/charts/"))
        logger.info("STEP 8 complete: %d charts generated.", len(chart_paths))
    except Exception as exc:
        logger.exception("STEP 8 failed: %s", exc)
        step_results.append(("STEP 8 - Generate charts", False, str(exc)))
        overall_success = False
        chart_paths = []

    # ------------------------------------------------------------------
    # STEP 9: Export the cleaned CSV
    # ------------------------------------------------------------------
    print_header("9 - Export the cleaned CSV")
    try:
        # clean_data already saved cleaned CSV in STEP 4; confirm it exists
        if CLEANED_DATA_PATH.exists():
            step_results.append(("STEP 9 - Export cleaned CSV", True,
                                 f"saved to {CLEANED_DATA_PATH} ({len(cleaned_df)} rows)"))
        else:
            cleaned_df.to_csv(CLEANED_DATA_PATH, index=False, encoding="utf-8")
            step_results.append(("STEP 9 - Export cleaned CSV", True,
                                 f"saved to {CLEANED_DATA_PATH} ({len(cleaned_df)} rows)"))
        logger.info("STEP 9 complete: cleaned CSV exported.")
    except Exception as exc:
        logger.exception("STEP 9 failed: %s", exc)
        step_results.append(("STEP 9 - Export cleaned CSV", False, str(exc)))
        overall_success = False

    # ------------------------------------------------------------------
    # STEP 10: Generate the Excel workbook
    # ------------------------------------------------------------------
    print_header("10 - Generate the Excel workbook")
    try:
        audit_df = audit.to_dataframe()
        val_df = validation_df if validation_df is not None else None
        excel_path, pdf_path = run_export(raw_df, cleaned_df, results, audit_df,
                                          val_df if val_df is not None else __import__("pandas").DataFrame())
        step_results.append(("STEP 10 - Excel workbook", True,
                             f"saved to {excel_path}"))
        logger.info("STEP 10 complete: Excel workbook generated.")
    except Exception as exc:
        logger.exception("STEP 10 failed: %s", exc)
        step_results.append(("STEP 10 - Excel workbook", False, str(exc)))
        overall_success = False
        excel_path = None
        pdf_path = None

    # ------------------------------------------------------------------
    # STEP 11: Generate the PDF methodology report
    # ------------------------------------------------------------------
    print_header("11 - Generate the PDF methodology report")
    try:
        if pdf_path is None:
            # Re-run export to get PDF if not already generated
            audit_df = audit.to_dataframe()
            val_df = validation_df if validation_df is not None else __import__("pandas").DataFrame()
            excel_path, pdf_path = run_export(raw_df, cleaned_df, results, audit_df, val_df)
        if pdf_path is not None:
            step_results.append(("STEP 11 - PDF methodology report", True,
                                 f"saved to {pdf_path}"))
            logger.info("STEP 11 complete: PDF report generated.")
        else:
            step_results.append(("STEP 11 - PDF methodology report", False,
                                 "PDF generation skipped/failed"))
            overall_success = False
    except Exception as exc:
        logger.exception("STEP 11 failed: %s", exc)
        step_results.append(("STEP 11 - PDF methodology report", False, str(exc)))
        overall_success = False

    # ------------------------------------------------------------------
    # STEP 12: Display the final execution summary
    # ------------------------------------------------------------------
    print_header("12 - Final execution summary")
    _print_summary(step_results, overall_success)

    if overall_success:
        logger.info("Pipeline completed successfully.")
        return 0
    logger.warning("Pipeline completed with some failures - review the log above.")
    return 1


def _print_summary(step_results: list[tuple[str, bool, str]], overall_success: bool) -> None:
    """Print a formatted execution summary to the log/console."""
    logger.info("\n%s", "=" * 70)
    logger.info("EXECUTION SUMMARY")
    logger.info("=" * 70)
    for name, ok, detail in step_results:
        status = "OK" if ok else "FAILED"
        logger.info("  %-38s [%s] %s", name, status, detail)
    logger.info("-" * 70)
    logger.info("Overall: %s", "SUCCESS" if overall_success else "FAILURE")
    logger.info("=" * 70)


if __name__ == "__main__":
    raise SystemExit(main())
