"""
Logging utilities for the application.
"""
import logging
import sys
from config import settings

# Create logger
logger = logging.getLogger("ministore")
logger.setLevel(getattr(logging, settings.log_level.upper()))

# Create console handler
console_handler = logging.StreamHandler(sys.stdout)
console_handler.setLevel(getattr(logging, settings.log_level.upper()))

# Create formatter
formatter = logging.Formatter(
    '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
console_handler.setFormatter(formatter)

# Add handler to logger
if not logger.handlers:
    logger.addHandler(console_handler)


def get_logger(name: str = "ministore") -> logging.Logger:
    """Get a logger instance."""
    return logging.getLogger(name)

