# Progress Tracking and Monitoring

This document describes the progress tracking and monitoring system implemented in the Professional Writing Team MVP.

## Overview

The progress tracking system provides real-time visibility into the workflow execution, allowing users to monitor:
- Agent transitions and handoffs
- Tool executions
- Iteration progress
- Errors and issues
- Overall workflow statistics

## Components

### 1. ProgressTracker (`core/progress_tracker.py`)

The `ProgressTracker` class is the core component that tracks all workflow events.

**Features:**
- Event-based tracking system
- Callback registration for real-time notifications
- Statistics collection
- Timeline generation
- Agent activity tracking

**Event Types:**
- `WORKFLOW_START` - Workflow begins
- `WORKFLOW_COMPLETE` - Workflow ends
- `AGENT_START` - Agent begins working
- `AGENT_COMPLETE` - Agent finishes
- `TOOL_EXECUTION` - Tool is executed
- `HANDOFF` - Control transfers between agents
- `ITERATION_START` - New iteration begins
- `ITERATION_COMPLETE` - Iteration ends
- `ERROR` - Error occurs

**Usage:**
```python
from professional_writing_team.core.progress_tracker import get_tracker

# Get global tracker instance
tracker = get_tracker()

# Register callback for real-time updates
tracker.register_callback(my_callback_function)

# Track events
tracker.start_workflow(brief_dict)
tracker.track_tool_execution("writer", "save_draft", success=True, duration_ms=150)
tracker.track_handoff("assistant", "writer", "Start writing")
tracker.complete_workflow("completed", iterations=3)

# Get statistics
stats = tracker.get_statistics()
timeline = tracker.get_timeline()
agent_activity = tracker.get_agent_activity()
```

### 2. ProgressDisplay (`ui/progress_display.py`)

The `ProgressDisplay` class provides console output for workflow progress.

**Features:**
- Colored console output
- Real-time event display
- Agent-specific color coding
- Summary statistics
- Progress indicators

**Agent Colors:**
- Assistant: Blue
- Writer: Green
- Critic: Yellow
- QA: Magenta

**Usage:**
```python
from professional_writing_team.ui.progress_display import ProgressDisplay
from professional_writing_team.core.progress_tracker import get_tracker

# Create display
display = ProgressDisplay(verbose=True)

# Register with tracker
tracker = get_tracker()
tracker.register_callback(display.handle_event)

# Display summary at end
display.display_summary(tracker.get_statistics())
```

### 3. Integration with Workflow

Progress tracking is integrated into the workflow orchestration:

```python
from professional_writing_team.orchestration import initiate_writing_workflow

result = initiate_writing_workflow(
    brief=brief,
    llm_configs=llm_configs,
    max_rounds=40,
    show_progress=True  # Enable progress display
)

# Result includes progress statistics
print(result["progress_stats"])
print(result["agent_activity"])
```

### 4. Integration with Tools

All tools automatically track their execution:

```python
# In save_draft tool
tracker = get_tracker()
start_time = time.time()

# ... tool logic ...

duration_ms = (time.time() - start_time) * 1000
tracker.track_tool_execution(
    agent_name="writer",
    tool_name="save_draft",
    success=True,
    duration_ms=duration_ms
)
```

## CLI Usage

The main application supports progress display control:

```bash
# Show progress (default)
python -m professional_writing_team.main --brief examples/brief_blog_post.json

# Disable progress display
python -m professional_writing_team.main --brief examples/brief_blog_post.json --no-progress
```

## Example Output

```
▶ Starting Writing Workflow
  Topic: AI in Healthcare
  Length: 1000 words
  Tone: professional

▶ ASSISTANT is working...
  ⚙ coordinate_workflow (45ms)
  → Handoff: assistant → writer
    Reason: Start writing based on brief

▶ WRITER is working...
  ⚙ save_draft (230ms)

↻ Iteration 1

▶ ASSISTANT is working...
  ⚙ coordinate_workflow (38ms)
  → Handoff: assistant → critic
    Reason: Request review of draft

▶ CRITIC is working...
  ⚙ provide_feedback (180ms)

▶ ASSISTANT is working...
  ⚙ evaluate_feedback (42ms)
  → Handoff: assistant → qa
    Reason: Feedback is minor, proceed to QA

▶ QA is working...
  ⚙ final_check (195ms)

✓ Workflow Complete
  Status: completed
  Iterations: 1
  Duration: 12.45s

Workflow Summary
  Total Events: 15
  Agent Transitions: 4
  Tool Executions: 5
  Iterations: 1
  Errors: 0
  Duration: 12.45s
  Final Agent: qa
```

## Statistics Available

The progress tracker provides comprehensive statistics:

```python
{
    "total_events": 15,
    "agent_transitions": 4,
    "tool_executions": 5,
    "errors": 0,
    "iterations": 1,
    "duration_seconds": 12.45,
    "current_agent": "qa",
    "current_iteration": 1
}
```

## Agent Activity Tracking

Per-agent activity statistics:

```python
{
    "assistant": {
        "events": 6,
        "tool_executions": 3,
        "errors": 0,
        "first_seen": 1234567890.123,
        "last_seen": 1234567895.456,
        "duration_seconds": 5.333
    },
    "writer": {
        "events": 3,
        "tool_executions": 1,
        "errors": 0,
        "first_seen": 1234567891.234,
        "last_seen": 1234567892.345,
        "duration_seconds": 1.111
    },
    # ... other agents
}
```

## Timeline Export

The complete event timeline can be exported:

```python
timeline = tracker.get_timeline()
# Returns list of event dictionaries with timestamps
```

## Error Tracking

Errors are automatically tracked:

```python
tracker.track_error(
    error_type="ValidationError",
    message="Draft cannot be empty",
    agent_name="writer"
)
```

## Best Practices

1. **Always use the global tracker**: Use `get_tracker()` to get the singleton instance
2. **Track tool execution**: All tools should track their execution time and success
3. **Track handoffs**: Coordinator tools should track handoffs between agents
4. **Reset between workflows**: Call `tracker.reset()` before starting a new workflow
5. **Use callbacks for real-time updates**: Register callbacks for live monitoring

## Future Enhancements

Potential improvements for the progress tracking system:

1. **Web Dashboard**: Real-time web interface for monitoring
2. **Metrics Export**: Export metrics to monitoring systems (Prometheus, etc.)
3. **Performance Analysis**: Identify bottlenecks and optimization opportunities
4. **Historical Tracking**: Store and analyze historical workflow data
5. **Alerts**: Configurable alerts for errors or performance issues
