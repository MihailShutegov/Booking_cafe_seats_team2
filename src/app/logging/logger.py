import sys
from pathlib import Path
from typing import Optional

from loguru import logger

from app.core.config import settings


class LoggerConfig:
    """Logger configuration class."""

    def __init__(self):
        """Initialize logger configuration."""
        self._setup_logger()

    def _setup_logger(self) -> None:
        """Configure loguru logger with application settings."""
        # Remove default handler
        logger.remove()

        # Console handler with colored output
        console_format = (
            '<green>{time:YYYY-MM-DD HH:mm:ss}</green> | '
            '<level>{level: <8}</level> | '
            '<cyan>{name}</cyan>:<cyan>{function}</cyan>:'
            '<cyan>{line}</cyan> - <level>{message}</level>'
        )

        logger.add(
            sys.stdout,
            format=console_format,
            level=settings.log_level,
            colorize=settings.log_colorize,
            backtrace=settings.log_backtrace,
            diagnose=settings.log_diagnose
        )

        # File handler for all logs
        log_file = Path(settings.log_file)
        log_file.parent.mkdir(exist_ok=True)

        logger.add(
            str(log_file),
            format=settings.log_format,
            level='DEBUG',
            rotation=settings.log_rotation,
            retention=settings.log_retention,
            compression=settings.log_compression,
            backtrace=settings.log_backtrace,
            diagnose=settings.log_diagnose
        )

        # Error file handler
        error_log_file = Path(settings.log_error_file)
        error_log_file.parent.mkdir(exist_ok=True)

        logger.add(
            str(error_log_file),
            format=settings.log_format,
            level='ERROR',
            rotation='5 MB',
            retention='90 days',
            compression=settings.log_compression,
            backtrace=settings.log_backtrace,
            diagnose=settings.log_diagnose
        )

    def get_logger(self, name: Optional[str] = None):
        """
        Get logger instance.

        Args:
            name: Logger name. If None, returns default logger.

        Returns:
            Logger instance.
        """
        if name:
            return logger.bind(name=name)
        return logger


# Global logger instance
app_logger = LoggerConfig()
app_logger_instance = app_logger.get_logger()


def get_logger(name: Optional[str] = None):
    """
    Get logger instance for specific module.

    Args:
        name: Logger name for the module.

    Returns:
        Logger instance.
    """
    return app_logger.get_logger(name)
