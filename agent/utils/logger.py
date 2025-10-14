"""
Structured JSON logging for production observability.

This module provides structured JSON logging with context propagation,
request tracking, and integration with tracing systems.
"""

import json
import logging
import sys
import threading
import traceback
from contextvars import ContextVar
from datetime import datetime, timezone
from typing import Any, Dict, Optional
from pathlib import Path

# Context variables for request/session tracking
request_id_ctx: ContextVar[Optional[str]] = ContextVar("request_id", default=None)
session_id_ctx: ContextVar[Optional[str]] = ContextVar("session_id", default=None)
user_id_ctx: ContextVar[Optional[str]] = ContextVar("user_id", default=None)
trace_id_ctx: ContextVar[Optional[str]] = ContextVar("trace_id", default=None)


class StructuredLogger:
    """
    Structured logger with JSON output and context propagation.
    
    Features:
    - JSON-formatted logs for machine parsing
    - Context propagation (request_id, session_id, trace_id)
    - Thread-safe logging
    - Automatic exception tracking
    - Performance metrics integration
    """
    
    def __init__(
        self,
        name: str,
        level: str = "INFO",
        output_file: Optional[str] = None,
        enable_console: bool = True
    ):
        """
        Initialize structured logger.
        
        Args:
            name: Logger name (usually module name)
            level: Log level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
            output_file: Optional file path for log output
            enable_console: Whether to enable console output
        """
        self.logger = logging.getLogger(name)
        self.logger.setLevel(getattr(logging, level.upper()))
        self.logger.handlers.clear()  # Remove default handlers
        
        # Add console handler
        if enable_console:
            console_handler = logging.StreamHandler(sys.stdout)
            console_handler.setFormatter(self._get_json_formatter())
            self.logger.addHandler(console_handler)
        
        # Add file handler if specified
        if output_file:
            Path(output_file).parent.mkdir(parents=True, exist_ok=True)
            file_handler = logging.FileHandler(output_file)
            file_handler.setFormatter(self._get_json_formatter())
            self.logger.addHandler(file_handler)
        
        self.logger.propagate = False
    
    def _get_json_formatter(self) -> logging.Formatter:
        """Get JSON formatter for structured logging."""
        return JSONFormatter()
    
    def _build_context(self, extra: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Build log context with request/session tracking.
        
        Args:
            extra: Additional context fields
            
        Returns:
            Complete context dictionary
        """
        context = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "thread_id": threading.get_ident(),
            "request_id": request_id_ctx.get(),
            "session_id": session_id_ctx.get(),
            "user_id": user_id_ctx.get(),
            "trace_id": trace_id_ctx.get(),
        }
        
        # Remove None values
        context = {k: v for k, v in context.items() if v is not None}
        
        # Add extra fields
        if extra:
            context.update(extra)
        
        return context
    
    def debug(self, message: str, **kwargs):
        """Log debug message."""
        context = self._build_context(kwargs)
        self.logger.debug(message, extra={"context": context})
    
    def info(self, message: str, **kwargs):
        """Log info message."""
        context = self._build_context(kwargs)
        self.logger.info(message, extra={"context": context})
    
    def warning(self, message: str, **kwargs):
        """Log warning message."""
        context = self._build_context(kwargs)
        self.logger.warning(message, extra={"context": context})
    
    def error(self, message: str, **kwargs):
        """Log error message."""
        context = self._build_context(kwargs)
        self.logger.error(message, extra={"context": context})
    
    def critical(self, message: str, **kwargs):
        """Log critical message."""
        context = self._build_context(kwargs)
        self.logger.critical(message, extra={"context": context})
    
    def exception(self, message: str, exc_info: Optional[Exception] = None, **kwargs):
        """
        Log exception with traceback.
        
        Args:
            message: Error message
            exc_info: Exception instance
            **kwargs: Additional context
        """
        context = self._build_context(kwargs)
        
        if exc_info:
            context["exception"] = {
                "type": type(exc_info).__name__,
                "message": str(exc_info),
                "traceback": traceback.format_exc()
            }
        
        self.logger.error(message, extra={"context": context}, exc_info=exc_info)


class JSONFormatter(logging.Formatter):
    """Custom JSON formatter for structured logs."""
    
    def format(self, record: logging.LogRecord) -> str:
        """
        Format log record as JSON.
        
        Args:
            record: Log record
            
        Returns:
            JSON-formatted log string
        """
        log_data = {
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
        
        # Add context if present
        if hasattr(record, "context"):
            log_data.update(record.context)
        
        # Add exception info if present
        if record.exc_info:
            log_data["exception"] = {
                "type": record.exc_info[0].__name__,
                "message": str(record.exc_info[1]),
                "traceback": self.formatException(record.exc_info)
            }
        
        return json.dumps(log_data)


class LogContext:
    """
    Context manager for setting log context variables.
    
    Usage:
        with LogContext(request_id="req-123", session_id="sess-456"):
            logger.info("Processing request")
    """
    
    def __init__(
        self,
        request_id: Optional[str] = None,
        session_id: Optional[str] = None,
        user_id: Optional[str] = None,
        trace_id: Optional[str] = None
    ):
        """
        Initialize log context.
        
        Args:
            request_id: Request identifier
            session_id: Session identifier
            user_id: User identifier (hashed)
            trace_id: Distributed trace identifier
        """
        self.request_id = request_id
        self.session_id = session_id
        self.user_id = user_id
        self.trace_id = trace_id
        self.tokens = {}
    
    def __enter__(self):
        """Set context variables."""
        if self.request_id:
            self.tokens["request_id"] = request_id_ctx.set(self.request_id)
        if self.session_id:
            self.tokens["session_id"] = session_id_ctx.set(self.session_id)
        if self.user_id:
            self.tokens["user_id"] = user_id_ctx.set(self.user_id)
        if self.trace_id:
            self.tokens["trace_id"] = trace_id_ctx.set(self.trace_id)
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Reset context variables."""
        for token in self.tokens.values():
            token.var.reset(token)


def get_logger(
    name: str,
    level: str = "INFO",
    output_file: Optional[str] = None,
    enable_console: bool = True
) -> StructuredLogger:
    """
    Get or create a structured logger.
    
    Args:
        name: Logger name (usually __name__)
        level: Log level
        output_file: Optional file output
        enable_console: Enable console output
        
    Returns:
        StructuredLogger instance
    """
    return StructuredLogger(name, level, output_file, enable_console)


# Convenience function for setting context
def set_request_context(
    request_id: Optional[str] = None,
    session_id: Optional[str] = None,
    user_id: Optional[str] = None,
    trace_id: Optional[str] = None
):
    """
    Set log context variables directly.
    
    Args:
        request_id: Request identifier
        session_id: Session identifier
        user_id: User identifier
        trace_id: Trace identifier
    """
    if request_id:
        request_id_ctx.set(request_id)
    if session_id:
        session_id_ctx.set(session_id)
    if user_id:
        user_id_ctx.set(user_id)
    if trace_id:
        trace_id_ctx.set(trace_id)