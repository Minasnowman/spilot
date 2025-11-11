"""
Error handling decorators and utilities.
"""

import time
import functools
from typing import Callable, Any, Optional
from .errors import (
    LLMAPIError,
    ToolExecutionError,
    HandoffError,
    TimeoutError,
)
from .logger import get_logger


def handle_llm_errors(
    max_retries: int = 2,
    backoff_factor: float = 2.0,
    timeout_seconds: Optional[int] = None
):
    """
    Decorator to handle LLM API errors with retry logic.
    
    Args:
        max_retries: Maximum number of retry attempts
        backoff_factor: Exponential backoff multiplier
        timeout_seconds: Maximum time to wait for operation
        
    Usage:
        @handle_llm_errors(max_retries=3, backoff_factor=2.0)
        def call_llm_api(...):
            ...
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            logger = get_logger()
            start_time = time.time()
            last_exception = None
            
            for attempt in range(max_retries + 1):
                try:
                    # Check timeout
                    if timeout_seconds:
                        elapsed = time.time() - start_time
                        if elapsed > timeout_seconds:
                            raise TimeoutError(
                                f"Operation timed out after {elapsed:.2f}s",
                                timeout_seconds=timeout_seconds
                            )
                    
                    # Execute function
                    result = func(*args, **kwargs)
                    
                    # Log success if this was a retry
                    if attempt > 0:
                        logger.info(
                            f"LLM call succeeded after {attempt} retries",
                            function=func.__name__,
                            duration=f"{time.time() - start_time:.2f}s"
                        )
                    
                    return result
                
                except Exception as e:
                    last_exception = e
                    
                    # Check if this is a retryable error
                    is_retryable = _is_retryable_error(e)
                    
                    if attempt < max_retries and is_retryable:
                        wait_time = backoff_factor ** attempt
                        logger.warning(
                            f"LLM call failed, retrying in {wait_time}s",
                            function=func.__name__,
                            attempt=f"{attempt + 1}/{max_retries + 1}",
                            error=str(e)
                        )
                        time.sleep(wait_time)
                    else:
                        # No more retries or non-retryable error
                        if is_retryable:
                            logger.error(
                                f"LLM call failed after {max_retries} retries",
                                function=func.__name__,
                                error=str(e)
                            )
                        else:
                            logger.error(
                                f"LLM call failed with non-retryable error",
                                function=func.__name__,
                                error=str(e)
                            )
                        
                        # Wrap in LLMAPIError if not already
                        if not isinstance(e, LLMAPIError):
                            raise LLMAPIError(
                                f"LLM API call failed: {str(e)}",
                                details={"original_error": type(e).__name__}
                            ) from e
                        raise
            
            # Should not reach here, but just in case
            raise last_exception
        
        return wrapper
    return decorator


def handle_tool_errors(tool_name: str):
    """
    Decorator to handle tool execution errors.
    
    Args:
        tool_name: Name of the tool for error reporting
        
    Usage:
        @handle_tool_errors("save_draft")
        def save_draft(...):
            ...
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            logger = get_logger()
            start_time = time.time()
            
            try:
                result = func(*args, **kwargs)
                duration_ms = (time.time() - start_time) * 1000
                logger.log_tool_execution(
                    agent_name=kwargs.get("agent_name", "unknown"),
                    tool_name=tool_name,
                    success=True,
                    duration_ms=duration_ms
                )
                return result
            
            except Exception as e:
                duration_ms = (time.time() - start_time) * 1000
                logger.log_tool_execution(
                    agent_name=kwargs.get("agent_name", "unknown"),
                    tool_name=tool_name,
                    success=False,
                    duration_ms=duration_ms,
                    error=str(e)
                )
                
                # Wrap in ToolExecutionError if not already
                if not isinstance(e, ToolExecutionError):
                    raise ToolExecutionError(
                        tool_name=tool_name,
                        message=str(e),
                        details={"original_error": type(e).__name__}
                    ) from e
                raise
        
        return wrapper
    return decorator


def handle_handoff_errors(from_agent: str, to_agent: str):
    """
    Decorator to handle handoff errors.
    
    Args:
        from_agent: Source agent name
        to_agent: Target agent name
        
    Usage:
        @handle_handoff_errors("writer", "assistant")
        def handoff_to_assistant(...):
            ...
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            logger = get_logger()
            
            try:
                result = func(*args, **kwargs)
                logger.log_handoff(
                    from_agent=from_agent,
                    to_agent=to_agent,
                    reason="Success"
                )
                return result
            
            except Exception as e:
                logger.error(
                    f"Handoff failed: {from_agent} → {to_agent}",
                    error=str(e)
                )
                
                # Wrap in HandoffError if not already
                if not isinstance(e, HandoffError):
                    raise HandoffError(
                        from_agent=from_agent,
                        to_agent=to_agent,
                        message=str(e),
                        details={"original_error": type(e).__name__}
                    ) from e
                raise
        
        return wrapper
    return decorator


def safe_execute(
    func: Callable,
    default_return: Any = None,
    log_errors: bool = True
) -> Any:
    """
    Safely execute a function and return default value on error.
    
    Args:
        func: Function to execute
        default_return: Value to return on error
        log_errors: Whether to log errors
        
    Returns:
        Function result or default value
    """
    try:
        return func()
    except Exception as e:
        if log_errors:
            logger = get_logger()
            logger.error(
                f"Safe execution failed: {func.__name__}",
                error=str(e)
            )
        return default_return


def _is_retryable_error(error: Exception) -> bool:
    """
    Determine if an error is retryable.
    
    Args:
        error: Exception to check
        
    Returns:
        True if error is retryable
    """
    error_str = str(error).lower()
    
    # Retryable error patterns
    retryable_patterns = [
        "rate limit",
        "timeout",
        "connection",
        "network",
        "503",
        "502",
        "500",
        "429",
        "quota",
        "overloaded",
    ]
    
    return any(pattern in error_str for pattern in retryable_patterns)


def log_and_raise(
    error_class: type,
    message: str,
    **kwargs
):
    """
    Log an error and raise exception.
    
    Args:
        error_class: Exception class to raise
        message: Error message
        **kwargs: Additional context for logging
    """
    logger = get_logger()
    logger.error(message, **kwargs)
    raise error_class(message, details=kwargs)
