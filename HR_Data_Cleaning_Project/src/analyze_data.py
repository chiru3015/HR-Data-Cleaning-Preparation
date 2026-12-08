"""Descriptive HR analysis and chart generation.

Computes descriptive statistics on the CLEANED dataset and saves six
professional charts to reports/charts/. All figures are computed from the
actual cleaned data - nothing is fabricated.

A clear distinction is made between descriptive statistics and any conclusions
about employee performance or organizational causes.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # non-interactive backend, no display required
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd

from .constants import (
    CHARTS_DIR,
    CLEANED_DATA_PATH,
)
from .logger import logger

# Professional styling
sns.set_style("whitegrid")
plt.rcParams["figure.figsize"] = (9, 6)
plt.rcParams["axes.titlesize"] = 13
plt.rcParams["axes.labelsize"] = 11
plt.rcParams["xtick.labelsize"] = 9
plt.rcParams["ytick.labelsize"] = 9

PALETTE = sns.color_palette("Set2")


def load_cleaned(csv_path: str | None = None) -> pd.DataFrame:
    if csv_path is None:
        csv_path = CLEANED_DATA_PATH
    df = pd.read_csv(csv_path, encoding="utf-8", parse_dates=["Date_of_Birth", "Joining_Date", "Last_Promotion_Date"])
    logger.info("Loaded cleaned data: %d rows x %d cols", len(df), len(df.columns))
    return df


def compute_statistics(df: pd.DataFrame) -> dict:
    """Compute all descriptive statistics required by the project.

    Returns a dictionary of actual metrics (no fabrication).
    """
    stats = {}

    stats["total_employees"] = int(len(df))

    if "Department" in df.columns:
        stats["department_distribution"] = df["Department"].value_counts().to_dict()

    if "Gender" in df.columns:
        stats["gender_distribution"] = df["Gender"].value_counts().to_dict()

    if "Monthly_Salary" in df.columns:
        ms = pd.to_numeric(df["Monthly_Salary"], errors="coerce")
        stats["average_monthly_salary"] = float(ms.mean())
        stats["median_monthly_salary"] = float(ms.median())
        stats["min_monthly_salary"] = float(ms.min())
        stats["max_monthly_salary"] = float(ms.max())

    if "Annual_Salary" in df.columns:
        ann = pd.to_numeric(df["Annual_Salary"], errors="coerce")
        stats["average_annual_salary"] = float(ann.mean())
        stats["median_annual_salary"] = float(ann.median())

    if "Performance_Rating" in df.columns:
        pr = pd.to_numeric(df["Performance_Rating"], errors="coerce")
        stats["average_performance_rating"] = float(pr.mean())
        stats["median_performance_rating"] = float(pr.median())

    if "Attendance_Percentage" in df.columns:
        att = pd.to_numeric(df["Attendance_Percentage"], errors="coerce")
        stats["average_attendance_percentage"] = float(att.mean())
        stats["median_attendance_percentage"] = float(att.median())

    if "Employment_Status" in df.columns:
        stats["employment_status_distribution"] = df["Employment_Status"].value_counts().to_dict()

    if "Years_of_Experience" in df.columns:
        exp = pd.to_numeric(df["Years_of_Experience"], errors="coerce")
        stats["experience_distribution"] = df["Years_of_Experience"].value_counts().sort_index().to_dict()
        stats["average_years_experience"] = float(exp.mean())

    if "Attrition_Status" in df.columns:
        stats["attrition_distribution"] = df["Attrition_Status"].value_counts().to_dict()

    if "Work_Location" in df.columns:
        stats["work_location_distribution"] = df["Work_Location"].value_counts().to_dict()

    logger.info("Computed descriptive statistics for %d employees.", stats["total_employees"])
    return stats


def _save_fig(fig: plt.Figure, filename: str) -> Path:
    path = CHARTS_DIR / filename
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    logger.info("Saved chart to %s", path)
    return path


def generate_charts(df: pd.DataFrame) -> list[Path]:
    """Generate the six required professional charts.

    Returns a list of saved chart paths.
    """
    saved: list[Path] = []

    # 1. Employees by department
    if "Department" in df.columns:
        fig, ax = plt.subplots()
        counts = df["Department"].value_counts().sort_values(ascending=True)
        counts.plot(kind="barh", color=PALETTE, ax=ax)
        ax.set_title("Employees by Department")
        ax.set_xlabel("Number of Employees")
        ax.set_ylabel("Department")
        saved.append(_save_fig(fig, "01_employees_by_department.png"))

    # 2. Gender distribution
    if "Gender" in df.columns:
        fig, ax = plt.subplots()
        counts = df["Gender"].value_counts()
        colors = sns.color_palette("pastel", n_colors=len(counts))
        counts.plot(kind="bar", color=colors, ax=ax, edgecolor="black")
        ax.set_title("Gender Distribution")
        ax.set_xlabel("Gender")
        ax.set_ylabel("Number of Employees")
        ax.tick_params(axis="x", rotation=0)
        for p in ax.patches:
            ax.annotate(f"{int(p.get_height())}",
                        (p.get_x() + p.get_width() / 2, p.get_height()),
                        ha="center", va="bottom", fontsize=9)
        saved.append(_save_fig(fig, "02_gender_distribution.png"))

    # 3. Salary distribution
    if "Monthly_Salary" in df.columns:
        fig, ax = plt.subplots()
        ms = pd.to_numeric(df["Monthly_Salary"], errors="coerce").dropna()
        ax.hist(ms, bins=30, color=PALETTE[2], edgecolor="black")
        ax.set_title("Monthly Salary Distribution")
        ax.set_xlabel("Monthly Salary (USD)")
        ax.set_ylabel("Number of Employees")
        saved.append(_save_fig(fig, "03_salary_distribution.png"))

    # 4. Performance rating distribution
    if "Performance_Rating" in df.columns:
        fig, ax = plt.subplots()
        pr = pd.to_numeric(df["Performance_Rating"], errors="coerce").dropna()
        pr.plot(kind="hist", bins=[1, 1.5, 2, 2.5, 3, 3.5, 4, 4.5, 5],
                color=PALETTE[3], edgecolor="black", ax=ax)
        ax.set_title("Performance Rating Distribution")
        ax.set_xlabel("Performance Rating (1-5)")
        ax.set_ylabel("Number of Employees")
        ax.set_xticks([1, 1.5, 2, 2.5, 3, 3.5, 4, 4.5, 5])
        saved.append(_save_fig(fig, "04_performance_rating_distribution.png"))

    # 5. Attendance distribution
    if "Attendance_Percentage" in df.columns:
        fig, ax = plt.subplots()
        att = pd.to_numeric(df["Attendance_Percentage"], errors="coerce").dropna()
        ax.hist(att, bins=20, color=PALETTE[4], edgecolor="black")
        ax.set_title("Attendance Percentage Distribution")
        ax.set_xlabel("Attendance Percentage (%)")
        ax.set_ylabel("Number of Employees")
        saved.append(_save_fig(fig, "05_attendance_distribution.png"))

    # 6. Employment status distribution
    if "Employment_Status" in df.columns:
        fig, ax = plt.subplots()
        counts = df["Employment_Status"].value_counts()
        counts.plot(kind="pie", autopct="%1.1f%%", startangle=90,
                    colors=sns.color_palette("pastel", n_colors=len(counts)), ax=ax)
        ax.set_title("Employment Status Distribution")
        ax.set_ylabel("")
        saved.append(_save_fig(fig, "06_employment_status_distribution.png"))

    logger.info("Generated %d charts.", len(saved))
    return saved


def format_statistics_text(stats: dict) -> str:
    """Render statistics as text for reporting."""
    lines = []
    lines.append("DESCRIPTIVE STATISTICS (CLEANED DATA)")
    lines.append("=" * 60)
    lines.append(f"Total employees: {stats.get('total_employees', 'N/A')}")
    lines.append("")
    lines.append("Department distribution:")
    for k, v in stats.get("department_distribution", {}).items():
        lines.append(f"  {k}: {v}")
    lines.append("")
    lines.append("Gender distribution:")
    for k, v in stats.get("gender_distribution", {}).items():
        lines.append(f"  {k}: {v}")
    lines.append("")
    lines.append(f"Average monthly salary: {stats.get('average_monthly_salary', 'N/A'):.2f}")
    lines.append(f"Median monthly salary: {stats.get('median_monthly_salary', 'N/A'):.2f}")
    lines.append(f"Average annual salary: {stats.get('average_annual_salary', 'N/A'):.2f}")
    lines.append(f"Average performance rating: {stats.get('average_performance_rating', 'N/A'):.2f}")
    lines.append(f"Average attendance percentage: {stats.get('average_attendance_percentage', 'N/A'):.2f}")
    lines.append("")
    lines.append("Employment status distribution:")
    for k, v in stats.get("employment_status_distribution", {}).items():
        lines.append(f"  {k}: {v}")
    lines.append("")
    lines.append("Attrition distribution:")
    for k, v in stats.get("attrition_distribution", {}).items():
        lines.append(f"  {k}: {v}")
    lines.append("")
    lines.append("NOTE: These are descriptive statistics only. They describe the "
                 "dataset and do not establish causes of employee performance "
                 "or organizational outcomes.")
    return "\n".join(lines)


if __name__ == "__main__":
    from .logger import setup_logger
    setup_logger()
    df = load_cleaned()
    stats = compute_statistics(df)
    print(format_statistics_text(stats))
    generate_charts(df)
