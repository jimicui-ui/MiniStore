"""
Unit tests for logger utilities.
"""
import pytest
from utils.logger import get_logger


@pytest.mark.unit
class TestLogger:
    """Test logger utilities."""
    
    def test_get_logger_default(self):
        """Test getting default logger."""
        logger = get_logger()
        
        assert logger is not None
        assert logger.name == "ministore"
    
    def test_get_logger_custom_name(self):
        """Test getting logger with custom name."""
        logger = get_logger("custom.module")
        
        assert logger is not None
        assert logger.name == "custom.module"
    
    def test_logger_can_log(self):
        """Test that logger can log messages."""
        logger = get_logger("test")
        
        # Should not raise
        logger.debug("Test debug message")
        logger.info("Test info message")
        logger.warning("Test warning message")
        logger.error("Test error message")
