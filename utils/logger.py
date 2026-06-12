"""Logging helpers for the PDF Utility Tool application."""
from __future__ import annotations

import logging
from pathlib import Path
from typing import Optional


LOGGER_NAME = "pdf_utility_tool"


def get_logger(base_dir: Optional[Path] = None) -> logging.Logger:
    """Return a configured application logger.

    The logger writes to logs/application.log under the application directory.
    """

    logger = logging.getLogger(LOGGER_NAME)
    if logger.handlers:
        return logger

    logger.setLevel(logging.INFO)
    logger.propagate = False

    app_dir = base_dir or Path(__file__).resolve().parents[1]
    log_dir = app_dir / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    log_file = log_dir / "application.log"

    formatter = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")

    file_handler = logging.FileHandler(log_file, encoding="utf-8")
    file_handler.setLevel(logging.INFO)
    file_handler.setFormatter(formatter)

    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    return logger
