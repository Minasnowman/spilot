"""
Progress display for console output.
"""

import sys
from typing import Optional
from ..core.progress_tracker import WorkflowEvent, EventType


class ProgressDisplay:
    """
    Display workflow progress in console.
    
    Features:
    - Real-time event display
    - Colored output
    - Progress indicators
    - Summary statistics
    """
    
    # ANSI color codes
    COLORS = {
        'BLUE': '\033[94m',
        'GREEN': '\033[92m',
        'YELLOW': '\033[93m',
        'RED': '\033[91m',
        'MAGENTA': '\033[95m',
        'CYAN': '\033[96m',
        'BOLD': '\033[1m',
        'RESET': '\033[0m',
    }
    
    # Emoji/symbols
    SYMBOLS = {
        'start': '▶',
        'complete': '✓',
        'error': '✗',
        'handoff': '→',
        'tool': '⚙',
        'iteration': '↻',
    }
    
    def __init__(self, verbose: bool = True):
        self.verbose = verbose
        self.last_agent: Optional[str] = None
    
    def handle_event(self, event: WorkflowEvent):
        """
        Handle a workflow event and display it.
        
        Args:
            event: WorkflowEvent to display
        """
        if not self.verbose:
            return
        
        if event.event_type == EventType.WORKFLOW_START:
            self._display_workflow_start(event)
        elif event.event_type == EventType.WORKFLOW_COMPLETE:
            self._display_workflow_complete(event)
        elif event.event_type == EventType.AGENT_START:
            self._display_agent_start(event)
        elif event.event_type == EventType.TOOL_EXECUTION:
            self._display_tool_execution(event)
        elif event.event_type == EventType.HANDOFF:
            self._display_handoff(event)
        elif event.event_type == EventType.ITERATION_START:
            self._display_iteration_start(event)
        elif event.event_type == EventType.ERROR:
            self._display_error(event)
    
    def _display_workflow_start(self, event: WorkflowEvent):
        """Display workflow start."""
        topic = event.details.get('topic', 'N/A')
        length = event.details.get('length', 0)
        tone = event.details.get('tone', 'N/A')
        
        print(f"\n{self._color('BOLD')}{self._color('BLUE')}{self.SYMBOLS['start']} Starting Writing Workflow{self._color('RESET')}")
        print(f"  Topic: {topic}")
        print(f"  Length: {length} words")
        print(f"  Tone: {tone}")
        print()
    
    def _display_workflow_complete(self, event: WorkflowEvent):
        """Display workflow completion."""
        status = event.details.get('status', 'unknown')
        iterations = event.details.get('iterations', 0)
        duration = event.details.get('duration_seconds', 0)
        
        status_color = 'GREEN' if status == 'completed' else 'YELLOW'
        
        print(f"\n{self._color('BOLD')}{self._color(status_color)}{self.SYMBOLS['complete']} Workflow Complete{self._color('RESET')}")
        print(f"  Status: {status}")
        print(f"  Iterations: {iterations}")
        print(f"  Duration: {duration:.2f}s")
        print()
    
    def _display_agent_start(self, event: WorkflowEvent):
        """Display agent start."""
        agent_name = event.agent_name or 'unknown'
        
        # Only display if different from last agent
        if agent_name != self.last_agent:
            self.last_agent = agent_name
            agent_color = self._get_agent_color(agent_name)
            print(f"{self._color(agent_color)}{self.SYMBOLS['start']} {agent_name.upper()} is working...{self._color('RESET')}")
    
    def _display_tool_execution(self, event: WorkflowEvent):
        """Display tool execution."""
        tool_name = event.tool_name or 'unknown'
        agent_name = event.agent_name or 'unknown'
        success = event.details.get('success', False)
        duration_ms = event.details.get('duration_ms')
        
        status_symbol = self.SYMBOLS['complete'] if success else self.SYMBOLS['error']
        status_color = 'GREEN' if success else 'RED'
        
        duration_str = f" ({duration_ms:.0f}ms)" if duration_ms else ""
        print(f"  {self._color(status_color)}{self.SYMBOLS['tool']} {tool_name}{duration_str}{self._color('RESET')}")
        
        if not success and event.details.get('error'):
            print(f"    {self._color('RED')}Error: {event.details['error']}{self._color('RESET')}")
    
    def _display_handoff(self, event: WorkflowEvent):
        """Display handoff."""
        from_agent = event.details.get('from_agent', 'unknown')
        to_agent = event.details.get('to_agent', 'unknown')
        reason = event.details.get('reason', 'N/A')
        
        print(f"  {self._color('CYAN')}{self.SYMBOLS['handoff']} Handoff: {from_agent} → {to_agent}{self._color('RESET')}")
        if reason and reason != 'N/A':
            print(f"    Reason: {reason}")
    
    def _display_iteration_start(self, event: WorkflowEvent):
        """Display iteration start."""
        iteration = event.details.get('iteration', 0)
        print(f"\n{self._color('MAGENTA')}{self.SYMBOLS['iteration']} Iteration {iteration}{self._color('RESET')}")
    
    def _display_error(self, event: WorkflowEvent):
        """Display error."""
        error_type = event.details.get('error_type', 'unknown')
        message = event.details.get('message', 'N/A')
        agent_name = event.agent_name
        
        agent_str = f" ({agent_name})" if agent_name else ""
        print(f"  {self._color('RED')}{self.SYMBOLS['error']} Error{agent_str}: {error_type}{self._color('RESET')}")
        print(f"    {message}")
    
    def display_summary(self, stats: dict):
        """
        Display workflow summary.
        
        Args:
            stats: Statistics dictionary from ProgressTracker
        """
        print(f"\n{self._color('BOLD')}Workflow Summary{self._color('RESET')}")
        print(f"  Total Events: {stats.get('total_events', 0)}")
        print(f"  Agent Transitions: {stats.get('agent_transitions', 0)}")
        print(f"  Tool Executions: {stats.get('tool_executions', 0)}")
        print(f"  Iterations: {stats.get('iterations', 0)}")
        print(f"  Errors: {stats.get('errors', 0)}")
        print(f"  Duration: {stats.get('duration_seconds', 0):.2f}s")
        
        if stats.get('current_agent'):
            print(f"  Final Agent: {stats['current_agent']}")
        print()
    
    def _color(self, color_name: str) -> str:
        """Get ANSI color code."""
        return self.COLORS.get(color_name, '')
    
    def _get_agent_color(self, agent_name: str) -> str:
        """Get color for agent."""
        colors = {
            'assistant': 'BLUE',
            'writer': 'GREEN',
            'critic': 'YELLOW',
            'qa': 'MAGENTA',
        }
        return colors.get(agent_name.lower(), 'CYAN')