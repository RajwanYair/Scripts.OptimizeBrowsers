"""
Tests for the utils/logging module.

Tests logging setup and logger retrieval.
"""

from __future__ import annotations

import logging
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest


class TestSetupLogging:
    """Tests for setup_logging function."""

    def test_setup_logging_default(self):
        """Test logging setup with default parameters."""
        from optimize_browsers.utils.logging import setup_logging

        logger = setup_logging()
        assert logger is not None
        assert logger.name == "optimize_browsers"
        assert logger.level == logging.INFO

    def test_setup_logging_debug_level(self):
        """Test logging setup with DEBUG level."""
        from optimize_browsers.utils.logging import setup_logging

        logger = setup_logging(level="DEBUG")
        assert logger.level == logging.DEBUG

    def test_setup_logging_info_level(self):
        """Test logging setup with INFO level."""
        from optimize_browsers.utils.logging import setup_logging

        logger = setup_logging(level="INFO")
        assert logger.level == logging.INFO

    def test_setup_logging_warning_level(self):
        """Test logging setup with WARNING level."""
        from optimize_browsers.utils.logging import setup_logging

        logger = setup_logging(level="WARNING")
        assert logger.level == logging.WARNING

    def test_setup_logging_error_level(self):
        """Test logging setup with ERROR level."""
        from optimize_browsers.utils.logging import setup_logging

        logger = setup_logging(level="ERROR")
        assert logger.level == logging.ERROR

    def test_setup_logging_verbose(self):
        """Test logging setup with verbose mode."""
        from optimize_browsers.utils.logging import setup_logging

        logger = setup_logging(verbose=True)
        assert logger.level == logging.DEBUG

    def test_setup_logging_with_file(self, tmp_path):
        """Test logging setup with log file as Path object."""
        from optimize_browsers.utils.logging import setup_logging

        log_file = tmp_path / "logs" / "test.log"

        logger = setup_logging(log_file=log_file)
        assert logger is not None
        assert log_file.parent.exists()
        # Should have at least 2 handlers (console + file)
        assert len(logger.handlers) >= 2

    def test_setup_logging_returns_logger(self):
        """Test that setup_logging returns a Logger instance."""
        from optimize_browsers.utils.logging import setup_logging

        logger = setup_logging()
        assert isinstance(logger, logging.Logger)

    def test_setup_logging_clears_handlers(self):
        """Test that setup_logging clears existing handlers."""
        from optimize_browsers.utils.logging import setup_logging

        # Call twice to ensure handlers are cleared
        logger1 = setup_logging()
        handler_count_1 = len(logger1.handlers)

        logger2 = setup_logging()
        handler_count_2 = len(logger2.handlers)

        assert handler_count_1 == handler_count_2


class TestGetLogger:
    """Tests for get_logger function."""

    def test_get_logger_default_name(self):
        """Test get_logger with default name."""
        from optimize_browsers.utils.logging import get_logger

        logger = get_logger()
        assert logger.name == "optimize_browsers"

    def test_get_logger_custom_name(self):
        """Test get_logger with custom name."""
        from optimize_browsers.utils.logging import get_logger

        logger = get_logger("test.module")
        assert logger.name == "test.module"

    def test_get_logger_returns_logger(self):
        """Test that get_logger returns a Logger instance."""
        from optimize_browsers.utils.logging import get_logger

        logger = get_logger()
        assert isinstance(logger, logging.Logger)

    def test_get_logger_multiple_calls_same_logger(self):
        """Test that multiple calls return the same logger."""
        from optimize_browsers.utils.logging import get_logger

        logger1 = get_logger("test.same")
        logger2 = get_logger("test.same")
        assert logger1 is logger2

    def test_get_logger_different_names_different_loggers(self):
        """Test that different names return different loggers."""
        from optimize_browsers.utils.logging import get_logger

        logger1 = get_logger("test.one")
        logger2 = get_logger("test.two")
        assert logger1 is not logger2
