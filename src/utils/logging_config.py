"""
Logging configuration for the application
"""

import json
import logging
import logging.handlers
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional

# Global flag to track if logging has been configured
_LOGGING_CONFIGURED = False


class PrettyFormatter(logging.Formatter):
    """Pretty formatter for console output in debug mode"""

    COLORS = {
        "DEBUG": "\033[36m",  # Cyan
        "INFO": "\033[32m",  # Green
        "WARNING": "\033[33m",  # Yellow
        "ERROR": "\033[31m",  # Red
        "CRITICAL": "\033[35m",  # Magenta
    }
    RESET = "\033[0m"
    BOLD = "\033[1m"

    def format(self, record):
        # Get color for log level
        color = self.COLORS.get(record.levelname, "")

        # Format timestamp
        timestamp = datetime.fromtimestamp(record.created).strftime("%H:%M:%S")

        # Create pretty format
        level_colored = f"{color}{record.levelname:8s}{self.RESET}"
        name_part = (
            f"{self.BOLD}{record.name}{self.RESET}" if record.name != "root" else "app"
        )

        return f"{timestamp} │ {level_colored} │ {name_part} │ {record.getMessage()}"


class JSONFormatter(logging.Formatter):
    """JSON formatter for production logs"""

    def format(self, record):
        log_entry = {
            "timestamp": datetime.fromtimestamp(record.created).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno,
        }

        # Add exception info if present
        if record.exc_info:
            log_entry["exception"] = self.formatException(record.exc_info)

        return json.dumps(log_entry, ensure_ascii=False)


def setup_logging(
    level: str = "INFO",
    log_file: Optional[str] = None,
    debug_mode: bool = False,
    max_bytes: int = 10_000_000,  # 10MB
    backup_count: int = 5,
):
    """Setup logging configuration"""
    global _LOGGING_CONFIGURED

    # Prevent duplicate configuration
    if _LOGGING_CONFIGURED:
        return

    # Configure root logger
    logger = logging.getLogger()
    logger.setLevel(getattr(logging, level.upper()))

    # Clear existing handlers
    logger.handlers.clear()

    # Choose formatter based on debug mode
    if debug_mode:
        console_formatter = PrettyFormatter()
    else:
        console_formatter = JSONFormatter()

    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(getattr(logging, level.upper()))
    console_handler.setFormatter(console_formatter)
    logger.addHandler(console_handler)

    # File handler (if specified) - always use JSON for file logs
    if log_file:
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)

        file_handler = logging.handlers.RotatingFileHandler(
            log_file, maxBytes=max_bytes, backupCount=backup_count, encoding="utf-8"
        )
        file_handler.setLevel(getattr(logging, level.upper()))
        file_handler.setFormatter(JSONFormatter())
        logger.addHandler(file_handler)

    # Configure third-party loggers to be less verbose
    logging.getLogger("uvicorn.error").setLevel(logging.WARNING)
    logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
    logging.getLogger("fastapi").setLevel(logging.WARNING)

    # Mark as configured
    _LOGGING_CONFIGURED = True

    # Log configuration message
    if debug_mode:
        logger.info("🚀 Logging configured with pretty console output")
    else:
        logger.info("Logging configured with JSON output")


def reset_logging():
    """Reset logging configuration (mainly for testing)"""
    global _LOGGING_CONFIGURED
    _LOGGING_CONFIGURED = False

    # Clear all handlers
    root_logger = logging.getLogger()
    root_logger.handlers.clear()


def get_logger(name: str) -> logging.Logger:
    """Get a logger with the specified name"""
    return logging.getLogger(name)
