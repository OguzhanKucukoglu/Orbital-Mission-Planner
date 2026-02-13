"""
Orbital Mission Planner - Centralized Logging Configuration

Call ``setup_logging()`` once at application startup to configure
format, level, and optional file output for all modules.
"""

import logging
import sys
from pathlib import Path

DEFAULT_LOG_FORMAT = "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
DEFAULT_LOG_LEVEL = logging.INFO


def setup_logging(
    level: int = DEFAULT_LOG_LEVEL,
    log_format: str = DEFAULT_LOG_FORMAT,
    log_file: str | None = None,
) -> None:
    """Configure the root logger for the application.

    Args:
        level: Logging level (e.g. ``logging.INFO``, ``logging.DEBUG``).
        log_format: Format string for log messages.
        log_file: Optional path to a log file. If provided, logs are
            written to both the console and the file.
    """
    handlers: list[logging.Handler] = [logging.StreamHandler(sys.stdout)]

    if log_file is not None:
        Path(log_file).parent.mkdir(parents=True, exist_ok=True)
        handlers.append(logging.FileHandler(log_file, encoding="utf-8"))

    logging.basicConfig(
        level=level,
        format=log_format,
        handlers=handlers,
    )
