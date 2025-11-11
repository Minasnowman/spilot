"""
Context injection hooks for Professional Writing Team MVP.
Provides hooks to inject context into agent system messages.
"""

from typing import List, Dict, Any, Optional
from .context_manager import ContextVariables


def inject_context_to_system_message(
    agent,
    messages: List[Dict[str, Any]],
    context_variables: ContextVariables
) -> None:
    """
    Inject current context into agent system message before reply.
    
    This hook is called before an agent generates a reply, allowing us to
    update the system message with current workflow context.
    
    Args:
        agent: The agent that will reply
        messages: List of messages in the conversation
        context_variables: Current workflow context
    """
    # Get base system message template
    if hasattr(agent, '_base_system_message'):
        base_message = agent._base_system_message
    else:
        # Store original system message as base template
        base_message = agent.system_message
        agent._base_system_message = base_message
    
    # Inject context variables into template
    try:
        updated_message = base_message.format(
            brief=format_brief(context_variables),
            iteration_count=context_variables.get("iteration_count", 0),
            current_status=context_variables.get("current_status", "initializing"),
            current_draft=format_draft(context_variables),
            latest_feedback=get_latest_feedback(context_variables),
            feedback_history=format_feedback_history(context_variables)
        )
        
        # Update agent system message
        agent.update_system_message(updated_message)
    except KeyError as e:
        # If template has placeholders we don't have, use base message
        print(f"Warning: Could not inject context - missing key: {e}")


def get_latest_feedback(context_variables: ContextVariables) -> str:
    """
    Get latest feedback from history formatted as string.
    
    Args:
        context_variables: Current workflow context
        
    Returns:
        Formatted string of latest feedback
    """
    latest = context_variables.get_latest_feedback()
    
    if not latest:
        return "No feedback yet"
    
    return f"""
Severity: {latest.get('severity', 'unknown')}
Strengths: {', '.join(latest.get('strengths', []))}
Weaknesses: {', '.join(latest.get('weaknesses', []))}
Suggestions: {', '.join(latest.get('suggestions', []))}
""".strip()


def format_feedback_history(context_variables: ContextVariables) -> str:
    """
    Format feedback history for display in system message.
    
    Args:
        context_variables: Current workflow context
        
    Returns:
        Formatted string of feedback history
    """
    history = context_variables.get("feedback_history", [])
    
    if not history:
        return "No feedback history"
    
    formatted = []
    for item in history:
        iteration = item.get("iteration", 0)
        severity = item.get("critic_feedback", {}).get("severity", "unknown")
        formatted.append(f"Iteration {iteration}: {severity}")
    
    return "\n".join(formatted)


def format_brief(context_variables: ContextVariables) -> str:
    """
    Format brief for display in system message.
    
    Args:
        context_variables: Current workflow context
        
    Returns:
        Formatted string of brief
    """
    brief = context_variables.get("brief", {})
    
    if not brief or not brief.get("topic"):
        return "No brief provided"
    
    requirements = brief.get("requirements", [])
    req_str = "\n  - ".join(requirements) if requirements else "None"
    
    return f"""
Topic: {brief.get('topic', 'N/A')}
Audience: {brief.get('target_audience', 'N/A')}
Tone: {brief.get('tone', 'N/A')}
Length: {brief.get('length', 0)} words
Requirements:
  - {req_str}
""".strip()


def format_draft(context_variables: ContextVariables) -> str:
    """
    Format current draft for display in system message.
    
    Args:
        context_variables: Current workflow context
        
    Returns:
        Formatted string of draft (truncated if too long)
    """
    draft = context_variables.get("current_draft", "")
    
    if not draft:
        return "No draft yet"
    
    # Truncate if too long (keep first 500 chars)
    if len(draft) > 500:
        return draft[:500] + "... (truncated)"
    
    return draft


def update_agent_state_before_reply(agent, messages: List[Dict[str, Any]]) -> None:
    """
    Hook to update agent state before generating a reply.
    
    This is a wrapper that can be registered with AutoGen agents.
    It extracts context_variables from the agent and calls inject_context_to_system_message.
    
    Args:
        agent: The agent that will reply
        messages: List of messages in the conversation
    """
    # Get context variables from agent if available
    if hasattr(agent, 'context_variables'):
        context_variables = agent.context_variables
        inject_context_to_system_message(agent, messages, context_variables)


def register_context_injection_hook(agent, context_variables: ContextVariables) -> None:
    """
    Register context injection hook with an agent.
    
    Args:
        agent: Agent to register hook with
        context_variables: Context variables to inject
    """
    # Store context variables on agent
    agent.context_variables = context_variables
    
    # Register the hook
    if hasattr(agent, 'register_hook'):
        agent.register_hook('update_agent_state_before_reply', update_agent_state_before_reply)
    else:
        # Fallback: add to update_agent_state_before_reply list if it exists
        if not hasattr(agent, 'update_agent_state_before_reply'):
            agent.update_agent_state_before_reply = []
        
        agent.update_agent_state_before_reply.append(update_agent_state_before_reply)
