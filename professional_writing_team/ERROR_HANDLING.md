# Error Handling Guide

This document describes the error handling and logging system in Professional Writing Team MVP.

## Overview

The system implements comprehensive error handling with:
- Custom exception hierarchy
- Automatic retry logic for LLM API calls
- Structured logging with rotation
- Colored console output
- Detailed error context

## Error Types

### WorkflowError (Base)
Base exception for all workflow-related errors.

```python
from professional_writing_team.core import WorkflowError

raise WorkflowError(
    "Something went wrong",
    details={"context": "value"}
)
```

### LLMAPIError
Errors related to LLM API calls (rate limits, timeouts, authentication).

```python
from professional_writing_team.core import LLMAPIError

raise LLMAPIError(
    "API call failed",
    api_key_suffix="***xyz",
    model="gemini-1.5-pro",
    details={"status_code": 429}
)
```

**Automatic Retry**: LLM API errors are automatically retried with exponential backoff.

### ToolExecutionError
Errors during tool execution.

```python
from professional_writing_team.core import ToolExecutionError

raise ToolExecutionError(
    tool_name="save_draft",
    message="Failed to save draft",
    details={"reason": "Invalid format"}
)
```

### HandoffError
Errors during agent handoffs.

```python
from professional_writing_team.core import HandoffError

raise HandoffError(
    from_agent="writer",
    to_agent="critic",
    message="Handoff condition not met",
    details={"condition": "has_draft"}
)
```

### ValidationError
Data validation errors.

```python
from professional_writing_team.core import ValidationError

raise ValidationError(
    "Invalid brief",
    field="length",
    value=-100,
    details={"constraint": "must be positive"}
)
```

### ConfigurationError
Configuration-related errors.

```python
from professional_writing_team.core import ConfigurationError

raise ConfigurationError(
    "Missing API key",
    config_file=".env",
    details={"key": "GEMINI_API_KEY_1"}
)
```

### TimeoutError
Operation timeout errors.

```python
from professional_writing_team.core import TimeoutError

raise TimeoutError(
    "Operation timed out",
    timeout_seconds=120,
    details={"operation": "workflow"}
)
```

### MaxIterationsError
Maximum iteration limit reached.

```python
from professional_writing_team.core import MaxIterationsError

raise MaxIterationsError(
    max_iterations=5,
    details={"current": 5}
)
```

## Error Handlers (Decorators)

### @handle_llm_errors
Automatically retry LLM API calls with exponential backoff.

```python
from professional_writing_team.core import handle_llm_errors

@handle_llm_errors(max_retries=2, backoff_factor=2.0, timeout_seconds=120)
def call_gemini_api():
    # Your LLM API call
    pass
```

**Features:**
- Automatic retry on rate limits, timeouts, network errors
- Exponential backoff (2^attempt seconds)
- Timeout protection
- Detailed logging

**Retryable Errors:**
- Rate limit (429)
- Timeout
- Connection errors
- Server errors (500, 502, 503)
- Quota exceeded

### @handle_tool_errors
Log and wrap tool execution errors.

```python
from professional_writing_team.core import handle_tool_errors

@handle_tool_errors("save_draft")
def save_draft(draft, context_variables):
    # Tool implementation
    pass
```

**Features:**
- Automatic logging of tool execution
- Duration tracking
- Error wrapping in ToolExecutionError

### @handle_handoff_errors
Log and wrap handoff errors.

```python
from professional_writing_team.core import handle_handoff_errors

@handle_handoff_errors("writer", "assistant")
def handoff_to_assistant():
    # Handoff logic
    pass
```

## Logging System

### Setup

```python
from professional_writing_team.core import setup_logger

logger = setup_logger(
    log_dir="logs",
    log_level="INFO",
    max_bytes=10 * 1024 * 1024,  # 10MB
    backup_count=5
)
```

### Usage

```python
from professional_writing_team.core import get_logger

logger = get_logger()

# Basic logging
logger.debug("Debug message")
logger.info("Info message")
logger.warning("Warning message")
logger.error("Error message")
logger.critical("Critical message")

# Logging with context
logger.info("User action", user_id=123, action="login")

# Structured logging for agents
logger.log_agent_action(
    agent_name="writer",
    action="Created draft",
    details={"word_count": 500}
)

# Log handoffs
logger.log_handoff(
    from_agent="writer",
    to_agent="critic",
    reason="Draft ready for review",
    context_state={"iteration": 1}
)

# Log tool execution
logger.log_tool_execution(
    agent_name="writer",
    tool_name="save_draft",
    success=True,
    duration_ms=123.45
)

# Log iterations
logger.log_iteration(
    iteration=1,
    status="draft_ready",
    details={"word_count": 500}
)

# Log workflow events
logger.log_workflow_start(brief_dict)
logger.log_workflow_complete(
    status="completed",
    iterations=3,
    duration_seconds=45.2
)

# Log exceptions
try:
    risky_operation()
except Exception as e:
    logger.log_exception(e, context={"operation": "risky"})
```

### Log Output

**Console (Colored):**
```
INFO     | Workflow started | topic=AI in Healthcare | length=800
INFO     | Creating agents...
INFO     | ✓ All agents created
INFO     | [writer] Created draft | word_count=500
INFO     | Handoff: writer → critic | reason=Draft ready
ERROR    | [critic] Tool: provide_feedback ✗ | error=Invalid severity
```

**File (Detailed):**
```
2024-11-09 14:30:22 | INFO     | professional_writing_team | Workflow started | topic=AI in Healthcare | length=800
2024-11-09 14:30:23 | INFO     | professional_writing_team | Creating agents...
2024-11-09 14:30:24 | INFO     | professional_writing_team | ✓ All agents created
2024-11-09 14:30:25 | INFO     | professional_writing_team | [writer] Created draft | word_count=500
2024-11-09 14:30:26 | INFO     | professional_writing_team | Handoff: writer → critic | reason=Draft ready
2024-11-09 14:30:27 | ERROR    | professional_writing_team | [critic] Tool: provide_feedback ✗ | error=Invalid severity
```

### Log Files

Logs are stored in `logs/` directory:
```
logs/
├── professional_writing_team_20241109.log
├── professional_writing_team_20241109.log.1
├── professional_writing_team_20241109.log.2
└── ...
```

**Features:**
- Daily log files
- Automatic rotation at 10MB
- Keep 5 backup files
- UTF-8 encoding

## Error Handling Best Practices

### 1. Use Specific Exceptions

```python
# Good
raise ValidationError("Invalid length", field="length", value=-100)

# Bad
raise Exception("Invalid length")
```

### 2. Provide Context

```python
# Good
raise ToolExecutionError(
    tool_name="save_draft",
    message="Failed to save",
    details={"reason": "Empty draft", "iteration": 1}
)

# Bad
raise ToolExecutionError("save_draft", "Failed")
```

### 3. Log Before Raising

```python
logger.error("Failed to save draft", reason="Empty draft")
raise ToolExecutionError("save_draft", "Empty draft not allowed")
```

### 4. Use Decorators for Common Patterns

```python
# Good - automatic retry and logging
@handle_llm_errors(max_retries=2)
def call_api():
    pass

# Bad - manual retry logic
def call_api():
    for i in range(3):
        try:
            # ...
        except:
            # ...
```

### 5. Catch Specific Exceptions

```python
# Good
try:
    workflow()
except ValidationError as e:
    logger.error(f"Validation failed: {e}")
except LLMAPIError as e:
    logger.error(f"API error: {e}")
except WorkflowError as e:
    logger.error(f"Workflow error: {e}")

# Bad
try:
    workflow()
except Exception as e:
    logger.error(f"Error: {e}")
```

## CLI Logging Options

Control logging from command line:

```bash
# Set log level
python -m professional_writing_team.main --brief brief.json --log-level DEBUG

# Custom log directory
python -m professional_writing_team.main --brief brief.json --log-dir my_logs/

# Quiet mode (ERROR only)
python -m professional_writing_team.main --brief brief.json --log-level ERROR
```

## Debugging

### Enable Debug Logging

```bash
python -m professional_writing_team.main --brief brief.json --log-level DEBUG
```

Debug logs include:
- Full stack traces
- Detailed context variables
- Tool execution details
- Handoff conditions
- LLM API request/response details

### Check Log Files

```bash
# View latest log
tail -f logs/professional_writing_team_20241109.log

# Search for errors
grep ERROR logs/professional_writing_team_20241109.log

# Search for specific agent
grep "\[writer\]" logs/professional_writing_team_20241109.log
```

## Error Recovery

The system implements automatic recovery for:

1. **LLM API Errors**: Automatic retry with exponential backoff
2. **Tool Errors**: Graceful degradation, continue workflow
3. **Handoff Errors**: Fallback to default behavior
4. **Timeout Errors**: Terminate gracefully with partial results

## Monitoring

Monitor workflow health by checking:

1. **Error Rate**: `grep ERROR logs/*.log | wc -l`
2. **Retry Count**: `grep "retrying" logs/*.log | wc -l`
3. **Failed Workflows**: `grep "Workflow error" logs/*.log`
4. **Average Duration**: Check workflow completion logs

## Example: Complete Error Handling

```python
from professional_writing_team.core import (
    get_logger,
    handle_llm_errors,
    handle_tool_errors,
    LLMAPIError,
    ToolExecutionError,
    ValidationError,
)

logger = get_logger()

@handle_tool_errors("my_tool")
def my_tool(data, context_variables):
    """Tool with error handling."""
    # Validate input
    if not data:
        raise ValidationError(
            "Data is required",
            field="data",
            value=data
        )
    
    # Process data
    try:
        result = process_data(data)
        logger.info("Tool executed successfully", result_size=len(result))
        return result
    except Exception as e:
        logger.error("Processing failed", error=str(e))
        raise ToolExecutionError(
            tool_name="my_tool",
            message=f"Processing failed: {e}",
            details={"data_size": len(data)}
        ) from e

@handle_llm_errors(max_retries=3, backoff_factor=2.0)
def call_llm(prompt):
    """LLM call with automatic retry."""
    logger.debug("Calling LLM", prompt_length=len(prompt))
    
    try:
        response = llm_api.generate(prompt)
        logger.info("LLM call successful", response_length=len(response))
        return response
    except Exception as e:
        logger.warning("LLM call failed", error=str(e))
        raise LLMAPIError(
            f"LLM call failed: {e}",
            model="gemini-1.5-pro"
        ) from e
```

## Troubleshooting

### Issue: Too Many Logs

**Solution**: Increase log level
```bash
python -m professional_writing_team.main --log-level WARNING
```

### Issue: Log Files Too Large

**Solution**: Adjust rotation settings in `setup_logger()`
```python
setup_logger(max_bytes=5 * 1024 * 1024, backup_count=3)
```

### Issue: Missing Logs

**Solution**: Check log directory permissions
```bash
chmod 755 logs/
```

### Issue: Errors Not Logged

**Solution**: Ensure logger is initialized
```python
from professional_writing_team.core import setup_logger
setup_logger()  # Call this early in main()
```
