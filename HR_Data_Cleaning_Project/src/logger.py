"""Centralized logging configuration for the HR Data Cleaning pipeline.

Logs are written both to the console and to a timestamped log file under
reports/logs/. A module-level logger is exposed so every source module can
record execution information consistently.
"""

import logging
import sys
from datetime import datetime
from pathlib import Path

from .constants import LOGS_DIR


def setup_logger(name: str = "hr_data_cleaning", log_file: str | None = None) -> logging.Logger:
    """Configure and return a logger.

    Parameters
    ----------
    name : str
        Logger name.
    log_file : str | None
        Optional log file path. If not provided, a timestamped file is created
        under reports/logs/.

    Returns
    -------
    logging.Logger
        Configured logger instance.
    """
    logger = logging.getLogger(name)
    if logger.handlers:
        # Already configured
        return logger

    logger.setLevel(logging.DEBUG)
    logger.propagate = False

    # Ensure the logs directory exists
    LOGS_DIR.mkdir(parents=True, exist_ok=True)

    if log_file is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        log_file = LOGS_DIR / f"pipeline_{timestamp}.log"
    else:
        log_file = Path(log_file)

    # File handler - captures everything (DEBUG and above)
    file_handler = logging.FileHandler(log_file, encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    file_formatter = logging.Formatter(
        "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    file_handler.setFormatter(file_formatter)

    # Console handler - INFO and above (keeps the terminal readable)
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_formatter = logging.Formatter("%(levelname)s: %(message)s")
    console_handler.setFormatter(console_formatter)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    return logger


# Default application logger
logger = setup_logger()
