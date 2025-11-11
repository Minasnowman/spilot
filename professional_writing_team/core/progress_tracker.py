"""
Progress tracking for workflow execution.
"""

import time
from typing import Dict, List, Optional, Callable
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


class EventType(Enum):
    """Types of workflow events."""
    WORKFLOW_START = "workflow_start"
    WORKFLOW_COMPLETE = "workflow_complete"
    AGENT_START = "agent_start"
    AGENT_COMPLETE = "agent_complete"
    TOOL_EXECUTION = "tool_execution"
    HANDOFF = "handoff"
    ITERATION_START = "iteration_start"
    ITERATION_COMPLETE = "iteration_complete"
    ERROR = "error"


@dataclass
class WorkflowEvent:
    """Represents a workflow event."""
    event_type: EventType
    timestamp: float
    agent_name: Optional[str] = None
    tool_name: Optional[str] = None
    details: Dict = field(default_factory=dict)
    
    def to_dict(self) -> dict:
        """Convert event to dictionary."""
        return {
            "event_type": self.event_type.value,
            "timestamp": self.timestamp,
            "datetime": datetime.fromtimestamp(self.timestamp).isoformat(),
            "agent_name": self.agent_name,
            "tool_name": self.tool_name,
            "details": self.details,
        }


class ProgressTracker:
    """
    Track workflow progress and emit events.
    
    Features:
    - Event tracking for all workflow activities
    - Real-time progress callbacks
    - Statistics collection
    - Timeline generation
    """
    
    def __init__(self):
        self.events: List[WorkflowEvent] = []
        self.callbacks: List[Callable[[WorkflowEvent], None]] = []
        self.start_time: Optional[float] = None
        self.end_time: Optional[float] = None
        self.current_agent: Optional[str] = None
        self.current_iteration: int = 0
        
        # Statistics
        self.stats = {
            "total_events": 0,
            "agent_transitions": 0,
            "tool_executions": 0,
            "errors": 0,
            "iterations": 0,
        }
    
    def register_callback(self, callback: Callable[[WorkflowEvent], None]):
        """
        Register a callback to be called on each event.
        
        Args:
            callback: Function that takes a WorkflowEvent
        """
        self.callbacks.append(callback)
    
    def emit_event(
        self,
        event_type: EventType,
        agent_name: Optional[str] = None,
        tool_name: Optional[str] = None,
        **details
    ):
        """
        Emit a workflow event.
        
        Args:
            event_type: Type of event
            agent_name: Name of agent involved
            tool_name: Name of tool involved
            **details: Additional event details
        """
        event = WorkflowEvent(
            event_type=event_type,
            timestamp=time.time(),
            agent_name=agent_name,
            tool_name=tool_name,
            details=details
        )
        
        self.events.append(event)
        self.stats["total_events"] += 1
        
        # Update statistics
        if event_type == EventType.HANDOFF:
            self.stats["agent_transitions"] += 1
        elif event_type == EventType.TOOL_EXECUTION:
            self.stats["tool_executions"] += 1
        elif event_type == EventType.ERROR:
            self.stats["errors"] += 1
        elif event_type == EventType.ITERATION_START:
            self.stats["iterations"] += 1
        
        # Call registered callbacks
        for callback in self.callbacks:
            try:
                callback(event)
            except Exception as e:
                # Don't let callback errors break the workflow
                print(f"Warning: Progress callback error: {e}")
    
    def start_workflow(self, brief: dict):
        """Mark workflow start."""
        self.start_time = time.time()
        self.emit_event(
            EventType.WORKFLOW_START,
            topic=brief.get("topic", "N/A"),
            length=brief.get("length", 0),
            tone=brief.get("tone", "N/A")
        )
    
    def complete_workflow(self, status: str, iterations: int):
        """Mark workflow completion."""
        self.end_time = time.time()
        duration = self.end_time - self.start_time if self.start_time else 0
        self.emit_event(
            EventType.WORKFLOW_COMPLETE,
            status=status,
            iterations=iterations,
            duration_seconds=duration
        )
    
    def start_agent(self, agent_name: str):
        """Mark agent start."""
        self.current_agent = agent_name
        self.emit_event(
            EventType.AGENT_START,
            agent_name=agent_name
        )
    
    def complete_agent(self, agent_name: str, success: bool = True):
        """Mark agent completion."""
        self.emit_event(
            EventType.AGENT_COMPLETE,
            agent_name=agent_name,
            success=success
        )
    
    def track_tool_execution(
        self,
        agent_name: str,
        tool_name: str,
        success: bool,
        duration_ms: Optional[float] = None,
        error: Optional[str] = None
    ):
        """Track tool execution."""
        self.emit_event(
            EventType.TOOL_EXECUTION,
            agent_name=agent_name,
            tool_name=tool_name,
            success=success,
            duration_ms=duration_ms,
            error=error
        )
    
    def track_handoff(
        self,
        from_agent: str,
        to_agent: str,
        reason: str,
        context_state: Optional[dict] = None
    ):
        """Track agent handoff."""
        self.emit_event(
            EventType.HANDOFF,
            from_agent=from_agent,
            to_agent=to_agent,
            reason=reason,
            context_state=context_state or {}
        )
    
    def start_iteration(self, iteration: int):
        """Mark iteration start."""
        self.current_iteration = iteration
        self.emit_event(
            EventType.ITERATION_START,
            iteration=iteration
        )
    
    def complete_iteration(self, iteration: int, status: str):
        """Mark iteration completion."""
        self.emit_event(
            EventType.ITERATION_COMPLETE,
            iteration=iteration,
            status=status
        )
    
    def track_error(
        self,
        error_type: str,
        message: str,
        agent_name: Optional[str] = None,
        **details
    ):
        """Track error occurrence."""
        self.emit_event(
            EventType.ERROR,
            agent_name=agent_name,
            error_type=error_type,
            message=message,
            **details
        )
    
    def get_statistics(self) -> dict:
        """
        Get workflow statistics.
        
        Returns:
            Dictionary with statistics
        """
        duration = 0
        if self.start_time:
            end = self.end_time or time.time()
            duration = end - self.start_time
        
        return {
            **self.stats,
            "duration_seconds": duration,
            "current_agent": self.current_agent,
            "current_iteration": self.current_iteration,
        }
    
    def get_timeline(self) -> List[dict]:
        """
        Get event timeline.
        
        Returns:
            List of events as dictionaries
        """
        return [event.to_dict() for event in self.events]
    
    def get_agent_activity(self) -> Dict[str, dict]:
        """
        Get activity summary per agent.
        
        Returns:
            Dictionary mapping agent names to activity stats
        """
        activity = {}
        
        for event in self.events:
            if event.agent_name:
                if event.agent_name not in activity:
                    activity[event.agent_name] = {
                        "events": 0,
                        "tool_executions": 0,
                        "errors": 0,
                        "first_seen": event.timestamp,
                        "last_seen": event.timestamp,
                    }
                
                activity[event.agent_name]["events"] += 1
                activity[event.agent_name]["last_seen"] = event.timestamp
                
                if event.event_type == EventType.TOOL_EXECUTION:
                    activity[event.agent_name]["tool_executions"] += 1
                elif event.event_type == EventType.ERROR:
                    activity[event.agent_name]["errors"] += 1
        
        # Calculate duration for each agent
        for agent_name, stats in activity.items():
            stats["duration_seconds"] = stats["last_seen"] - stats["first_seen"]
        
        return activity
    
    def get_summary(self) -> dict:
        """
        Get comprehensive workflow summary.
        
        Returns:
            Dictionary with complete summary
        """
        return {
            "statistics": self.get_statistics(),
            "agent_activity": self.get_agent_activity(),
            "timeline_length": len(self.events),
        }
    
    def reset(self):
        """Reset tracker state."""
        self.events.clear()
        self.callbacks.clear()
        self.start_time = None
        self.end_time = None
        self.current_agent = None
        self.current_iteration = 0
        self.stats = {
            "total_events": 0,
            "agent_transitions": 0,
            "tool_executions": 0,
            "errors": 0,
            "iterations": 0,
        }


# Global tracker instance
_tracker: Optional[ProgressTracker] = None


def get_tracker() -> ProgressTracker:
    """Get or create global progress tracker."""
    global _tracker
    if _tracker is None:
        _tracker = ProgressTracker()
    return _tracker


def reset_tracker():
    """Reset global progress tracker."""
    global _tracker
    _tracker = ProgressTracker()
