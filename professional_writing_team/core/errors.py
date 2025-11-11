"""
Custom exception classes for Professional Writing Team MVP.
"""


class WorkflowError(Exception):
    """Base exception for workflow-related errors."""
    
    def __init__(self, message: str, details: dict = None):
        super().__init__(message)
        self.message = message
        self.details = details or {}
    
    def __str__(self):
        if self.details:
            details_str = ", ".join(f"{k}={v}" for k, v in self.details.items())
            return f"{self.message} ({details_str})"
        return self.message


class LLMAPIError(WorkflowError):
    """Exception for LLM API related errors."""
    
    def __init__(self, message: str, api_key_suffix: str = None, model: str = None, details: dict = None):
        details = details or {}
        if api_key_suffix:
            details["api_key"] = f"***{api_key_suffix}"
        if model:
            details["model"] = model
        super().__init__(message, details)


class ToolExecutionError(WorkflowError):
    """Exception for tool execution errors."""
    
    def __init__(self, tool_name: str, message: str, details: dict = None):
        details = details or {}
        details["tool"] = tool_name
        super().__init__(message, details)


class HandoffError(WorkflowError):
    """Exception for handoff-related errors."""
    
    def __init__(self, from_agent: str, to_agent: str, message: str, details: dict = None):
        details = details or {}
        details["from"] = from_agent
        details["to"] = to_agent
        super().__init__(message, details)


class ContextError(WorkflowError):
    """Exception for context management errors."""
    
    def __init__(self, message: str, context_key: str = None, details: dict = None):
        details = details or {}
        if context_key:
            details["key"] = context_key
        super().__init__(message, details)


class ValidationError(WorkflowError):
    """Exception for validation errors."""
    
    def __init__(self, message: str, field: str = None, value: any = None, details: dict = None):
        details = details or {}
        if field:
            details["field"] = field
        if value is not None:
            details["value"] = str(value)[:100]  # Limit length
        super().__init__(message, details)


class ConfigurationError(WorkflowError):
    """Exception for configuration errors."""
    
    def __init__(self, message: str, config_file: str = None, details: dict = None):
        details = details or {}
        if config_file:
            details["config_file"] = config_file
        super().__init__(message, details)


class TimeoutError(WorkflowError):
    """Exception for timeout errors."""
    
    def __init__(self, message: str, timeout_seconds: int = None, details: dict = None):
        details = details or {}
        if timeout_seconds:
            details["timeout"] = f"{timeout_seconds}s"
        super().__init__(message, details)


class MaxIterationsError(WorkflowError):
    """Exception when maximum iterations are reached."""
    
    def __init__(self, max_iterations: int, details: dict = None):
        details = details or {}
        details["max_iterations"] = max_iterations
        super().__init__(f"Maximum iterations ({max_iterations}) reached", details)
