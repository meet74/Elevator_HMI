"""
Centralized logging configuration for Elevator HMI
Provides consistent logging across all modules
"""
import logging
import sys
from pathlib import Path

# Default log level (can be overridden by environment)
DEFAULT_LOG_LEVEL = logging.INFO

def setup_logging(level=None, log_to_file=False, log_dir="logs"):
    """
    Configure logging for the application

    Args:
        level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_to_file: If True, also log to file
        log_dir: Directory for log files
    """
    if level is None:
        level = DEFAULT_LOG_LEVEL

    # Format for log messages
    log_format = '%(asctime)s | %(name)-20s | %(levelname)-8s | %(message)s'
    date_format = '%Y-%m-%d %H:%M:%S'

    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(level)
    console_handler.setFormatter(logging.Formatter(log_format, date_format))

    handlers = [console_handler]

    # File handler (optional)
    if log_to_file:
        log_path = Path(log_dir)
        log_path.mkdir(exist_ok=True)
        file_handler = logging.FileHandler(log_path / 'elevator.log')
        file_handler.setLevel(level)
        file_handler.setFormatter(logging.Formatter(log_format, date_format))
        handlers.append(file_handler)

    # Configure root logger
    logging.basicConfig(
        level=level,
        handlers=handlers,
        force=True  # Override any existing configuration
    )

    # Set specific module levels if needed
    logging.getLogger('PySide6').setLevel(logging.WARNING)  # Reduce PySide6 noise

    return logging.getLogger('elevator')

def get_logger(name):
    """Get a logger for a specific module"""
    return logging.getLogger(f'elevator.{name}')
