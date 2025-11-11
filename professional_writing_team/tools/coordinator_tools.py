"""
Coordinator tools for Assistant agent in Professional Writing Team MVP.
"""

import time
from typing import Annotated
from autogen.agentchat.group import ReplyResult, ContextVariables
from ..core.error_handlers import handle_tool_errors
from ..core.logger import get_logger
from ..core.progress_tracker import get_tracker


@handle_tool_errors("coordinate_workflow")
def coordinate_workflow(
    action: Annotated[str, "Action to take: start_writing, request_review, request_qa, request_revision"],
    reason: Annotated[str, "Reason for this action"],
    context_variables: ContextVariables
) -> ReplyResult:
    """
    Coordinate workflow by determining next steps and handoffs.
    
    This tool is used by the Assistant agent to manage the workflow
    and coordinate between different agents.
    
    Args:
        action: The action to take
        reason: Reason for taking this action
        context_variables: Current workflow context
        
    Returns:
        ReplyResult: Result with message and updated context
    """
    start_time = time.time()
    tracker = get_tracker()
    
    valid_actions = ["start_writing", "request_review", "request_qa", "request_revision"]
    
    if action not in valid_actions:
        tracker.track_tool_execution(
            agent_name="assistant",
            tool_name="coordinate_workflow",
            success=False,
            error=f"Invalid action: {action}"
        )
        return ReplyResult(
            message=f"Error: Action must be one of {valid_actions}, got '{action}'",
            context_variables=context_variables
        )
    
    iteration = context_variables.get("iteration_count", 0)
    
    if action == "start_writing":
        context_variables["current_status"] = "writing"
        message = f"""Workflow Coordination (Iteration {iteration}):
Action: START WRITING
Reason: {reason}"""
    
    elif action == "request_review":
        context_variables["current_status"] = "reviewing"
        message = f"""Workflow Coordination (Iteration {iteration}):
Action: REQUEST REVIEW
Reason: {reason}"""
    
    elif action == "request_qa":
        context_variables["current_status"] = "qa_check"
        message = f"""Workflow Coordination (Iteration {iteration}):
Action: REQUEST QA
Reason: {reason}"""
    
    elif action == "request_revision":
        context_variables["current_status"] = "revising"
        message = f"""Workflow Coordination (Iteration {iteration}):
Action: REQUEST REVISION
Reason: {reason}"""
    
    # Track tool execution
    duration_ms = (time.time() - start_time) * 1000
    tracker.track_tool_execution(
        agent_name="assistant",
        tool_name="coordinate_workflow",
        success=True,
        duration_ms=duration_ms
    )
    
    # Track handoff based on action
    target_agent = {
        "start_writing": "writer",
        "request_review": "critic",
        "request_qa": "qa",
        "request_revision": "writer"
    }.get(action, "unknown")
    
    if target_agent != "unknown":
        tracker.track_handoff(
            from_agent="assistant",
            to_agent=target_agent,
            reason=reason
        )
    
    return ReplyResult(
        message=message,
        context_variables=context_variables
    )


@handle_tool_errors("evaluate_feedback")
def evaluate_feedback(
    feedback_severity: Annotated[str, "Severity of the feedback: major, minor, or approved"],
    context_variables: ContextVariables
) -> ReplyResult:
    """
    Evaluate feedback and decide next workflow step.
    
    This tool is used by the Assistant agent to analyze feedback from the Critic
    and determine whether to send the draft back to the Writer or proceed to QA.
    
    Args:
        feedback_severity: Severity level from critic feedback
        context_variables: Current workflow context
        
    Returns:
        ReplyResult: Result with evaluation and recommendation
    """
    start_time = time.time()
    tracker = get_tracker()
    
    iteration = context_variables.get("iteration_count", 0)
    max_iterations = 5  # From config
    
    # Get latest feedback
    feedback_history = context_variables.get("feedback_history", [])
    latest_feedback = feedback_history[-1] if feedback_history else None
    
    if not latest_feedback:
        return ReplyResult(
            message="Error: No feedback found to evaluate",
            context_variables=context_variables
        )
    
    # Check iteration limit
    if iteration >= max_iterations:
        message = f"""Feedback Evaluation:
Severity: {feedback_severity}
Iteration: {iteration}/{max_iterations}

⚠ Maximum iterations reached. Proceeding to QA despite issues.

Recommendation: Proceed to QA for final decision."""
    
    # Evaluate based on severity
    elif feedback_severity == "major":
        critic_feedback = latest_feedback.get("critic_feedback", {})
        weaknesses = critic_feedback.get("weaknesses", [])
        message = f"""Feedback Evaluation:
Severity: MAJOR
Iteration: {iteration}/{max_iterations}
Issues: {len(weaknesses)} major weaknesses identified

The draft requires significant revision.

Recommendation: Send back to Writer for major revision."""
    
    elif feedback_severity == "minor":
        critic_feedback = latest_feedback.get("critic_feedback", {})
        weaknesses = critic_feedback.get("weaknesses", [])
        message = f"""Feedback Evaluation:
Severity: MINOR
Iteration: {iteration}/{max_iterations}
Issues: {len(weaknesses)} minor weaknesses identified

The draft is good with minor issues.

Recommendation: Proceed to QA for final check."""
    
    else:  # approved
        critic_feedback = latest_feedback.get("critic_feedback", {})
        strengths = critic_feedback.get("strengths", [])
        message = f"""Feedback Evaluation:
Severity: APPROVED
Iteration: {iteration}/{max_iterations}
Strengths: {len(strengths)} strengths identified

The draft has been approved by the Critic.

Recommendation: Proceed to QA for final approval."""
    
    # Track tool execution
    duration_ms = (time.time() - start_time) * 1000
    tracker.track_tool_execution(
        agent_name="assistant",
        tool_name="evaluate_feedback",
        success=True,
        duration_ms=duration_ms
    )
    
    return ReplyResult(
        message=message,
        context_variables=context_variables
    )
