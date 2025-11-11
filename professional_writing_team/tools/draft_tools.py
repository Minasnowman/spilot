"""
Draft management tools for Professional Writing Team MVP.
"""

import time
from typing import Annotated
from autogen.agentchat.group import ReplyResult, ContextVariables
from ..core.error_handlers import handle_tool_errors
from ..core.logger import get_logger
from ..core.progress_tracker import get_tracker


@handle_tool_errors("save_draft")
def save_draft(
    draft: Annotated[str, "The draft content to save"],
    context_variables: ContextVariables
) -> ReplyResult:
    """
    Save draft to context and update workflow state.
    
    This tool is used by the Writer agent to save the created or revised draft.
    It updates the context with the new draft, increments the iteration counter,
    and updates the workflow status.
    
    Args:
        draft: The draft content to save
        context_variables: Current workflow context
        
    Returns:
        ReplyResult: Result with message and updated context
    """
    start_time = time.time()
    tracker = get_tracker()
    
    # Validate draft
    if not draft or not draft.strip():
        tracker.track_tool_execution(
            agent_name="writer",
            tool_name="save_draft",
            success=False,
            error="Draft cannot be empty"
        )
        return ReplyResult(
            message="Error: Draft cannot be empty",
            context_variables=context_variables
        )
    
    # Check draft length
    brief = context_variables.get("brief", {})
    target_length = brief.get("length", 0)
    draft_word_count = len(draft.split())
    
    # Save draft to context
    context_variables["current_draft"] = draft
    # Maintain a short preview for system messages (<=500 chars)
    context_variables["current_draft_preview"] = (
        (draft[:500] + "...") if len(draft) > 500 else draft
    )
    
    # Increment iteration counter
    iteration = context_variables.get("iteration_count", 0) + 1
    context_variables["iteration_count"] = iteration
    
    # Update workflow status
    context_variables["current_status"] = "draft_ready"
    context_variables["has_draft"] = True
    
    # Prepare response message
    length_info = ""
    if target_length > 0:
        length_diff = draft_word_count - target_length
        if abs(length_diff) > target_length * 0.2:  # More than 20% difference
            if length_diff > 0:
                length_info = f"\nNote: Draft is {length_diff} words longer than target ({draft_word_count}/{target_length} words)"
            else:
                length_info = f"\nNote: Draft is {abs(length_diff)} words shorter than target ({draft_word_count}/{target_length} words)"
        else:
            length_info = f"\nDraft length: {draft_word_count} words (target: {target_length} words)"
    
    message = f"Draft saved successfully (iteration {iteration}){length_info}"
    
    # Track tool execution
    duration_ms = (time.time() - start_time) * 1000
    tracker.track_tool_execution(
        agent_name="writer",
        tool_name="save_draft",
        success=True,
        duration_ms=duration_ms
    )
    
    # Track iteration
    tracker.start_iteration(iteration)
    
    return ReplyResult(
        message=message,
        context_variables=context_variables
    )
