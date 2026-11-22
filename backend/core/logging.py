"""
Project Q-Veritas: Structured Academic Logging
Provides standardized scientific and operational log formatting.
"""

import logging
import sys
from typing import Optional


def setup_logging(log_level: str = "INFO") -> None:
    """Configures structured console logging."""
    numeric_level = getattr(logging, log_level.upper(), logging.INFO)
    
    log_format = (
        "[%(asctime)s] [%(levelname)s] [%(name)s:%(lineno)d] - %(message)s"
    )
    date_format = "%Y-%m-%d %H:%M:%S"

    logging.basicConfig(
        level=numeric_level,
        format=log_format,
        datefmt=date_format,
        handlers=[
            logging.StreamHandler(sys.stdout),
        ],
        force=True,
    )


def get_logger(name: Optional[str] = None) -> logging.Logger:
    """Returns a named logger configured for Project Q-Veritas."""
    logger_name = f"qveritas.{name}" if name else "qveritas"
    return logging.getLogger(logger_name)
