import logging
import sys
from pathlib import Path

def setup_logger(name: str = "kinopoisk_exporter", log_file: str = "kinopoisk_exporter.log", level: int = logging.INFO):
    """
    Sets up a logger with a file handler and a console handler.
    """
    logger = logging.getLogger(name)
    logger.setLevel(level)

    # Prevent double logging if logger is already configured
    if logger.handlers:
        return logger

    formatter = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )

    # File handler
    file_handler = logging.FileHandler(log_file, encoding="utf-8")
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    # Console handler
    console_handler = logging.StreamHandler(sys.stderr)
    console_handler.setFormatter(formatter)
    # Usually we want console to be less verbose if we have a CLI with progress bars,
    # but for debugging it's useful. We can set it to WARNING by default if needed.
    console_handler.setLevel(logging.WARNING) 
    logger.addHandler(console_handler)

    return logger

logger = setup_logger()
