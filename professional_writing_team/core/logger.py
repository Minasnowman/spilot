"""
Logging configuration for Professional Writing Team MVP.
"""

import logging
import sys
from pathlib import Path
from datetime import datetime
from logging.handlers import RotatingFileHandler
from typing import Optional


class ColoredFormatter(logging.Formatter):
    """Custom formatter with colors for console output."""
    
    # ANSI color codes
    COLORS = {
        'DEBUG': '\033[36m',      # Cyan
        'INFO': '\033[32m',       # Green
        'WARNING': '\033[33m',    # Yellow
        'ERROR': '\033[31m',      # Red
        'CRITICAL': '\033[35m',   # Magenta
        'RESET': '\033[0m'        # Reset
    }
    
    def format(self, record):
        # Add color to level name
        if record.levelname in self.COLORS:
            record.levelname = (
                f"{self.COLORS[record.levelname]}"
                f"{record.levelname:8}"
                f"{self.COLORS['RESET']}"
            )
        return super().format(record)


class WorkflowLogger:
    """
    Centralized logger for the workflow system.
    
    Features:
    - Console and file logging
    - Colored console output
    - Rotating file handler
    - Structured logging for agent interactions
    """
    
    def __init__(
        self,
        name: str = "professional_writing_team",
        log_dir: str = "logs",
        log_level: str = "INFO",
        max_bytes: int = 10 * 1024 * 1024,  # 10MB
        backup_count: int = 5
    ):
        self.name = name
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(exist_ok=True)
        
        # Create logger
        self.logger = logging.getLogger(name)
        self.logger.setLevel(getattr(logging, log_level.upper()))
        
        # Remove existing handlers
        self.logger.handlers.clear()
        
        # Console handler with colors
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.INFO)
        console_formatter = ColoredFormatter(
            '%(levelname)s | %(message)s'
        )
        console_handler.setFormatter(console_formatter)
        self.logger.addHandler(console_handler)
        
        # File handler with rotation
        log_file = self.log_dir / f"{name}_{datetime.now().strftime('%Y%m%d')}.log"
        file_handler = RotatingFileHandler(
            log_file,
            maxBytes=max_bytes,
            backupCount=backup_count,
            encoding='utf-8'
        )
        file_handler.setLevel(logging.DEBUG)
        file_formatter = logging.Formatter(
            '%(asctime)s | %(levelname)-8s | %(name)s | %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        file_handler.setFormatter(file_formatter)
        self.logger.addHandler(file_handler)
    
    def debug(self, message: str, **kwargs):
        """Log debug message."""
        self._log_with_context(logging.DEBUG, message, kwargs)
    
    def info(self, message: str, **kwargs):
        """Log info message."""
        self._log_with_context(logging.INFO, message, kwargs)
    
    def warning(self, message: str, **kwargs):
        """Log warning message."""
        self._log_with_context(logging.WARNING, message, kwargs)
    
    def error(self, message: str, **kwargs):
        """Log error message."""
        self._log_with_context(logging.ERROR, message, kwargs)
    
    def critical(self, message: str, **kwargs):
        """Log critical message."""
        self._log_with_context(logging.CRITICAL, message, kwargs)
    
    def _log_with_context(self, level: int, message: str, context: dict):
        """Log message with additional context."""
        if context:
            context_str = " | ".join(f"{k}={v}" for k, v in context.items())
            message = f"{message} | {context_str}"
        self.logger.log(level, message)
    
    def log_agent_action(
        self,
        agent_name: str,
        action: str,
        details: Optional[dict] = None
    ):
        """Log agent action with structured format."""
        message = f"[{agent_name}] {action}"
        if details:
            self.info(message, **details)
        else:
            self.info(message)
    
    def log_handoff(
        self,
        from_agent: str,
        to_agent: str,
        reason: str,
        context_state: Optional[dict] = None
    ):
        """Log agent handoff."""
        message = f"Handoff: {from_agent} → {to_agent}"
        details = {"reason": reason}
        if context_state:
            details.update(context_state)
        self.info(message, **details)
    
    def log_tool_execution(
        self,
        agent_name: str,
        tool_name: str,
        success: bool,
        duration_ms: Optional[float] = None,
        error: Optional[str] = None
    ):
        """Log tool execution."""
        status = "✓" if success else "✗"
        message = f"[{agent_name}] Tool: {tool_name} {status}"
        details = {}
        if duration_ms:
            details["duration"] = f"{duration_ms:.2f}ms"
        if error:
            details["error"] = error
        
        if success:
            self.info(message, **details)
        else:
            self.error(message, **details)
    
    def log_iteration(
        self,
        iteration: int,
        status: str,
        details: Optional[dict] = None
    ):
        """Log workflow iteration."""
        message = f"Iteration {iteration}: {status}"
        if details:
            self.info(message, **details)
        else:
            self.info(message)
    
    def log_workflow_start(self, brief: dict):
        """Log workflow start."""
        self.info(
            "Workflow started",
            topic=brief.get("topic", "N/A"),
            length=brief.get("length", 0),
            tone=brief.get("tone", "N/A")
        )
    
    def log_workflow_complete(
        self,
        status: str,
        iterations: int,
        duration_seconds: float
    ):
        """Log workflow completion."""
        self.info(
            f"Workflow complete: {status}",
            iterations=iterations,
            duration=f"{duration_seconds:.2f}s"
        )
    
    def log_exception(
        self,
        exception: Exception,
        context: Optional[dict] = None
    ):
        """Log exception with context."""
        message = f"Exception: {type(exception).__name__}: {str(exception)}"
        if context:
            self.error(message, **context)
        else:
            self.error(message)
        
        # Log full traceback to file only
        import traceback
        self.logger.debug(traceback.format_exc())


# Global logger instance
_logger: Optional[WorkflowLogger] = None


def get_logger() -> WorkflowLogger:
    """Get or create global logger instance."""
    global _logger
    if _logger is None:
        _logger = WorkflowLogger()
    return _logger


def setup_logger(
    log_dir: str = "logs",
    log_level: str = "INFO",
    max_bytes: int = 10 * 1024 * 1024,
    backup_count: int = 5
) -> WorkflowLogger:
    """
    Setup and configure global logger.
    
    Args:
        log_dir: Directory for log files
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        max_bytes: Maximum size of log file before rotation
        backup_count: Number of backup files to keep
        
    Returns:
        Configured WorkflowLogger instance
    """
    global _logger
    _logger = WorkflowLogger(
        log_dir=log_dir,
        log_level=log_level,
        max_bytes=max_bytes,
        backup_count=backup_count
    )
    return _logger
