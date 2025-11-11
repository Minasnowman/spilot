"""
Feedback management tools for Professional Writing Team MVP.
"""

import time
from typing import Annotated, List
from autogen.agentchat.group import ReplyResult, ContextVariables
from ..models.feedback import CriticFeedback
from ..core.error_handlers import handle_tool_errors
from ..core.logger import get_logger
from ..core.progress_tracker import get_tracker


@handle_tool_errors("provide_feedback")
def provide_feedback(
    strengths: Annotated[List[str], "List of strengths in the draft"],
    weaknesses: Annotated[List[str], "List of weaknesses in the draft"],
    suggestions: Annotated[List[str], "List of improvement suggestions"],
    severity: Annotated[str, "Feedback severity: major, minor, or approved"],
    context_variables: ContextVariables
) -> ReplyResult:
    """
    Save feedback to context and determine next workflow step.
    
    This tool is used by the Critic agent to provide structured feedback on drafts.
    It validates the feedback, saves it to context, and returns SwarmResult.
    
    Args:
        strengths: List of strengths identified in the draft
        weaknesses: List of weaknesses identified in the draft
        suggestions: List of improvement suggestions
        severity: Feedback severity level ("major", "minor", "approved")
        context_variables: Current workflow context
        
    Returns:
        ReplyResult: Result with message and updated context
    """
    start_time = time.time()
    tracker = get_tracker()
    
    # Validate severity
    valid_severities = ["major", "minor", "approved"]
    if severity not in valid_severities:
        tracker.track_tool_execution(
            agent_name="critic",
            tool_name="provide_feedback",
            success=False,
            error=f"Invalid severity: {severity}"
        )
        return ReplyResult(
            message=f"Error: Severity must be one of {valid_severities}, got '{severity}'",
            context_variables=context_variables
        )
    
    # Create feedback object for validation
    try:
        feedback = CriticFeedback(
            strengths=strengths,
            weaknesses=weaknesses,
            suggestions=suggestions,
            severity=severity
        )
        feedback.validate()
    except ValueError as e:
        tracker.track_tool_execution(
            agent_name="critic",
            tool_name="provide_feedback",
            success=False,
            error=str(e)
        )
        return ReplyResult(
            message=f"Error: Invalid feedback - {str(e)}",
            context_variables=context_variables
        )
    
    # Save feedback to context
    if "feedback_history" not in context_variables:
        context_variables["feedback_history"] = []
    
    feedback_entry = {
        "iteration": context_variables.get("iteration_count", 0),
        "critic_feedback": feedback.to_dict(),
        "timestamp": __import__('datetime').datetime.now().isoformat()
    }
    context_variables["feedback_history"].append(feedback_entry)
    
    # Update workflow status
    context_variables["current_status"] = "feedback_ready"
    context_variables["has_feedback"] = True
    
    # Prepare response based on severity
    if severity == "major":
        summary = f"Major issues found: {len(weaknesses)} weaknesses identified"
    elif severity == "minor":
        summary = f"Minor issues found: {len(weaknesses)} weaknesses, but overall quality is good"
    else:  # approved
        summary = f"Draft approved: {len(strengths)} strengths identified"
    
    # Format feedback summary for tool output
    feedback_summary_text = f"""Feedback provided (iteration {context_variables.get('iteration_count', 0)}):
Severity: {severity.upper()}
Strengths: {len(strengths)}
Weaknesses: {len(weaknesses)}
Suggestions: {len(suggestions)}

{summary}"""
    
    # Maintain derived context fields for system message templates
    latest = feedback.to_dict()
    context_variables["latest_feedback"] = (
        f"Severity: {latest.get('severity', 'N/A')}\n"
        f"Strengths: {len(latest.get('strengths', []))}\n"
        f"Weaknesses: {len(latest.get('weaknesses', []))}\n"
        f"Suggestions: {len(latest.get('suggestions', []))}"
    )
    # Refresh feedback_summary context as compact history
    history = context_variables.get("feedback_history", [])
    context_variables["feedback_summary"] = "\n".join([
        f"Iteration {item.get('iteration', 0)}: {item.get('critic_feedback', {}).get('severity', 'unknown')}"
        for item in history
    ]) if history else "No feedback history"
    
    # Track tool execution
    duration_ms = (time.time() - start_time) * 1000
    tracker.track_tool_execution(
        agent_name="critic",
        tool_name="provide_feedback",
        success=True,
        duration_ms=duration_ms
    )
    
    return ReplyResult(
        message=feedback_summary_text,
        context_variables=context_variables
    )
