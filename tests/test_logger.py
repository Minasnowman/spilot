"""
Tests for structured logging module.
"""

import json
import pytest
import tempfile
from pathlib import Path
from agent.utils.logger import (
    StructuredLogger,
    LogContext,
    get_logger,
    set_request_context,
    request_id_ctx,
    session_id_ctx,
    user_id_ctx,
    trace_id_ctx,
)


class TestStructuredLogger:
    """Test StructuredLogger functionality."""
    
    def test_logger_initialization(self):
        """Test logger initialization."""
        logger = StructuredLogger("test_logger")
        assert logger.logger.name == "test_logger"
        assert logger.logger.level == 20  # INFO
    
    def test_logger_with_custom_level(self):
        """Test logger with custom level."""
        logger = StructuredLogger("test", level="DEBUG")
        assert logger.logger.level == 10  # DEBUG
    
    def test_logger_with_file_output(self):
        """Test logger with file output."""
        with tempfile.TemporaryDirectory() as tmpdir:
            log_file = Path(tmpdir) / "test.log"
            logger = StructuredLogger("test", output_file=str(log_file))
            
            logger.info("Test message")
            
            # Check file was created
            assert log_file.exists()
            
            # Read and verify log entry
            content = log_file.read_text()
            assert "Test message" in content
    
    def test_log_info(self):
        """Test info logging."""
        logger = StructuredLogger("test", enable_console=False)
        logger.info("Info message", extra_field="value")
        # No exception means success
    
    def test_log_debug(self):
        """Test debug logging."""
        logger = StructuredLogger("test", level="DEBUG", enable_console=False)
        logger.debug("Debug message")
    
    def test_log_warning(self):
        """Test warning logging."""
        logger = StructuredLogger("test", enable_console=False)
        logger.warning("Warning message")
    
    def test_log_error(self):
        """Test error logging."""
        logger = StructuredLogger("test", enable_console=False)
        logger.error("Error message", error_code="ERR001")
    
    def test_log_critical(self):
        """Test critical logging."""
        logger = StructuredLogger("test", enable_console=False)
        logger.critical("Critical message")
    
    def test_log_exception(self):
        """Test exception logging."""
        logger = StructuredLogger("test", enable_console=False)
        
        try:
            raise ValueError("Test error")
        except ValueError as e:
            logger.exception("Exception occurred", exc_info=e)
    
    def test_context_propagation(self):
        """Test context propagation."""
        logger = StructuredLogger("test", enable_console=False)
        
        # Set context
        request_id_ctx.set("req-123")
        session_id_ctx.set("sess-456")
        
        # Log message
        logger.info("Message with context")
        
        # Context should be included
        # (visual verification in output)
    
    def test_build_context(self):
        """Test context building."""
        logger = StructuredLogger("test")
        
        # Set context variables
        request_id_ctx.set("req-123")
        session_id_ctx.set("sess-456")
        user_id_ctx.set("user-789")
        trace_id_ctx.set("trace-abc")
        
        # Build context
        context = logger._build_context({"extra": "value"})
        
        assert context["request_id"] == "req-123"
        assert context["session_id"] == "sess-456"
        assert context["user_id"] == "user-789"
        assert context["trace_id"] == "trace-abc"
        assert context["extra"] == "value"
        assert "timestamp" in context
        assert "thread_id" in context


class TestLogContext:
    """Test LogContext context manager."""
    
    def test_log_context_manager(self):
        """Test log context manager."""
        with LogContext(request_id="req-123", session_id="sess-456"):
            assert request_id_ctx.get() == "req-123"
            assert session_id_ctx.get() == "sess-456"
        
        # Context should be cleared after exit
        # (depends on implementation)
    
    def test_log_context_with_all_fields(self):
        """Test log context with all fields."""
        with LogContext(
            request_id="req-123",
            session_id="sess-456",
            user_id="user-789",
            trace_id="trace-abc"
        ):
            assert request_id_ctx.get() == "req-123"
            assert session_id_ctx.get() == "sess-456"
            assert user_id_ctx.get() == "user-789"
            assert trace_id_ctx.get() == "trace-abc"
    
    def test_log_context_partial_fields(self):
        """Test log context with partial fields."""
        with LogContext(request_id="req-123"):
            assert request_id_ctx.get() == "req-123"
    
    def test_nested_log_contexts(self):
        """Test nested log contexts."""
        with LogContext(request_id="req-outer"):
            assert request_id_ctx.get() == "req-outer"
            
            with LogContext(request_id="req-inner"):
                assert request_id_ctx.get() == "req-inner"
            
            # Should restore outer context after inner context exits
            assert request_id_ctx.get() == "req-outer"


class TestSetRequestContext:
    """Test set_request_context function."""
    
    def test_set_request_id(self):
        """Test setting request ID."""
        set_request_context(request_id="req-123")
        assert request_id_ctx.get() == "req-123"
    
    def test_set_session_id(self):
        """Test setting session ID."""
        set_request_context(session_id="sess-456")
        assert session_id_ctx.get() == "sess-456"
    
    def test_set_user_id(self):
        """Test setting user ID."""
        set_request_context(user_id="user-789")
        assert user_id_ctx.get() == "user-789"
    
    def test_set_trace_id(self):
        """Test setting trace ID."""
        set_request_context(trace_id="trace-abc")
        assert trace_id_ctx.get() == "trace-abc"
    
    def test_set_multiple_contexts(self):
        """Test setting multiple context variables."""
        set_request_context(
            request_id="req-123",
            session_id="sess-456",
            user_id="user-789",
            trace_id="trace-abc"
        )
        
        assert request_id_ctx.get() == "req-123"
        assert session_id_ctx.get() == "sess-456"
        assert user_id_ctx.get() == "user-789"
        assert trace_id_ctx.get() == "trace-abc"


class TestGetLogger:
    """Test get_logger function."""
    
    def test_get_logger_default(self):
        """Test get_logger with defaults."""
        logger = get_logger("test")
        assert isinstance(logger, StructuredLogger)
        assert logger.logger.name == "test"
    
    def test_get_logger_with_level(self):
        """Test get_logger with custom level."""
        logger = get_logger("test", level="DEBUG")
        assert logger.logger.level == 10
    
    def test_get_logger_with_file(self):
        """Test get_logger with file output."""
        with tempfile.TemporaryDirectory() as tmpdir:
            log_file = Path(tmpdir) / "test.log"
            logger = get_logger("test", output_file=str(log_file))
            logger.info("Test")
            assert log_file.exists()


class TestJSONFormatter:
    """Test JSON formatter."""
    
    def test_json_output_structure(self):
        """Test JSON output structure."""
        with tempfile.TemporaryDirectory() as tmpdir:
            log_file = Path(tmpdir) / "test.log"
            logger = StructuredLogger("test", output_file=str(log_file))
            
            logger.info("Test message", key="value")
            
            # Read log file
            content = log_file.read_text()
            lines = [line for line in content.split('\n') if line]
            
            # Parse JSON
            for line in lines:
                log_entry = json.loads(line)
                assert "level" in log_entry
                assert "logger" in log_entry
                assert "message" in log_entry
                assert "timestamp" in log_entry
    
    def test_json_with_exception(self):
        """Test JSON output with exception."""
        with tempfile.TemporaryDirectory() as tmpdir:
            log_file = Path(tmpdir) / "test.log"
            logger = StructuredLogger("test", output_file=str(log_file))
            
            try:
                raise ValueError("Test error")
            except ValueError as e:
                logger.exception("Error occurred", exc_info=e)
            
            # Read and verify
            content = log_file.read_text()
            assert "ValueError" in content
            assert "Test error" in content


class TestThreadSafety:
    """Test thread safety of logger."""
    
    def test_concurrent_logging(self):
        """Test concurrent logging from multiple threads."""
        import threading
        
        logger = StructuredLogger("test", enable_console=False)
        results = []
        
        def log_messages():
            for i in range(10):
                logger.info(f"Message {i}")
                results.append(i)
        
        threads = [threading.Thread(target=log_messages) for _ in range(5)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        
        # All messages should be logged
        assert len(results) == 50