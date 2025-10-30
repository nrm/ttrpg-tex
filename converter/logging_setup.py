"""Logging configuration helper."""

import logging
import sys
from pathlib import Path
from logging.handlers import RotatingFileHandler
from typing import Dict, Any


def setup_logging(config: Dict[str, Any], verbose: bool = False) -> None:
    """Configure logging for the application.

    Args:
        config: Configuration dictionary with logging settings
        verbose: Enable verbose (DEBUG) logging
    """
    logging_config = config.get('logging', {})

    # Determine log level
    if verbose:
        level = logging.DEBUG
    else:
        level_name = logging_config.get('level', 'INFO')
        level = getattr(logging, level_name, logging.INFO)

    # Get log format
    log_format = logging_config.get(
        'format',
        '[%(levelname)s] %(asctime)s - %(name)s - %(message)s'
    )

    # Configure root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(level)

    # Remove existing handlers
    root_logger.handlers.clear()

    # Console handler (always add)
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(level)
    console_formatter = logging.Formatter(log_format)
    console_handler.setFormatter(console_formatter)
    root_logger.addHandler(console_handler)

    # File handler (if configured)
    log_file = logging_config.get('file')
    if log_file:
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)

        # Rotating file handler (max 10MB, keep 5 backups)
        file_handler = RotatingFileHandler(
            log_path,
            maxBytes=10 * 1024 * 1024,  # 10 MB
            backupCount=5,
            encoding='utf-8'
        )
        file_handler.setLevel(level)
        file_formatter = logging.Formatter(log_format)
        file_handler.setFormatter(file_formatter)
        root_logger.addHandler(file_handler)

        root_logger.info(f"Logging to file: {log_path}")
