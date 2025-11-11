"""
Workflow orchestration using AG2 Swarm pattern.
"""

import time
from typing import Dict, Any, Optional
from autogen import ConversableAgent
from autogen.agentchat import initiate_group_chat
from autogen.agentchat.group.patterns import AutoPattern
from autogen.agentchat.group import ContextVariables
from ..agents import (
    create_assistant_agent,
    create_writer_agent,
    create_critic_agent,
    create_qa_agent,
)
from .handoffs import register_all_handoffs
from ..models.brief import WritingBrief
from ..core.logger import get_logger
from ..core.errors import WorkflowError, MaxIterationsError
from ..core.error_handlers import handle_llm_errors
from ..core.progress_tracker import get_tracker
from ..ui.progress_display import ProgressDisplay
from ..tools.rag_tools import initialize_doc_agent_manager


def initiate_writing_workflow(
    brief: WritingBrief,
    llm_configs: Dict[str, dict],
    max_rounds: int = 40,
    user_proxy: Optional[ConversableAgent] = None,
    show_progress: bool = True
) -> Dict[str, Any]:
    """
    Initiate the writing workflow using swarm orchestration.
    
    Args:
        brief: Writing brief with requirements
        llm_configs: Dictionary of LLM configs for each agent
        max_rounds: Maximum number of conversation rounds
        user_proxy: Optional user proxy agent for human-in-the-loop
        show_progress: Whether to display progress in console
        
    Returns:
        Dict containing final content and workflow metadata
    """
    logger = get_logger()
    start_time = time.time()
    
    # Initialize progress tracking
    tracker = get_tracker()
    tracker.reset()
    
    # Set up progress display
    if show_progress:
        display = ProgressDisplay(verbose=True)
        tracker.register_callback(display.handle_event)
    
    # Track workflow start
    tracker.start_workflow(brief.to_dict())
    
    # Log workflow start
    logger.log_workflow_start(brief.to_dict())
    
    try:
        # Initialize context variables using ContextVariables class
        context_variables = ContextVariables(data={
            # Brief information
            "brief": brief.to_dict(),
            "topic": brief.topic,
            "target_audience": brief.target_audience,
            "tone": brief.tone,
            "length": brief.length,
            
            # Workflow state
            "current_status": "initializing",
            "iteration_count": 0,
            "current_draft": "",
            "has_draft": False,
            "has_feedback": False,
            "qa_completed": False,
            "feedback_severity": "none",
            "qa_status": "pending",
            
            # History
            "feedback_history": [],
            "qa_reports": [],
            
            # Metadata
            "session_start": __import__('datetime').datetime.now().isoformat(),
            "final_status": "in_progress",
        })
        
        # Create agents with different LLM configs
        logger.info("Creating agents...")
        assistant = create_assistant_agent(llm_configs.get("assistant"))
        tracker.start_agent("assistant")
        writer = create_writer_agent(llm_configs.get("writer"))
        critic = create_critic_agent(llm_configs.get("critic"))
        qa = create_qa_agent(llm_configs.get("qa"))
        logger.info("✓ All agents created")
        
        # Register handoffs
        logger.info("Registering handoffs...")
        register_all_handoffs(assistant, writer, critic, qa)
        logger.info("✓ Handoffs registered")

        # Initialize RAG DocAgent manager (on-demand ingestion handled by queries)
        try:
            logger.info("Initializing RAG DocAgent manager...")
            initialize_doc_agent_manager(llm_configs.get("writer"))
            logger.info("✓ RAG manager initialized")
        except Exception as e:
            logger.warning(f"RAG initialization failed: {e}")
    
        # Create user proxy if not provided
        if user_proxy is None:
            user_proxy = ConversableAgent(
                name="user",
                human_input_mode="NEVER",
                llm_config=False,
            )
        
        # Prepare initial message
        initial_message = f"""Please help me create content with the following brief:

Topic: {brief.topic}
Target Audience: {brief.target_audience}
Tone: {brief.tone}
Target Length: {brief.length} words

Requirements:
{_format_requirements(brief.requirements)}

Please coordinate the writing process to produce high-quality content."""
        
        # Create orchestration pattern
        logger.info("Setting up AutoPattern for group chat...")
        pattern = AutoPattern(
            initial_agent=assistant,
            agents=[assistant, writer, critic, qa],
            user_agent=user_proxy,
            context_variables=context_variables,
            group_manager_args={"llm_config": llm_configs.get("assistant")},
        )
        
        # Initiate group chat
        logger.info("Starting group chat...")
        chat_result, final_context, last_agent = initiate_group_chat(
            pattern=pattern,
            messages=initial_message,
            max_rounds=max_rounds,
        )
        
        # Extract final context (already returned from initiate_group_chat)
        # final_context is returned as second element of tuple
        
        # Access context data correctly (ContextVariables object)
        context_data = final_context.data if hasattr(final_context, 'data') else final_context
        
        # Check if max iterations reached
        iterations = context_data.get("iteration_count", 0)
        if iterations >= 5:  # Max iterations from config
            logger.warning("Maximum iterations reached", iterations=iterations)
        
        # Prepare result
        result = {
            "final_content": context_data.get("current_draft", ""),
            "status": context_data.get("final_status", "incomplete"),
            "iterations": iterations,
            "feedback_history": context_data.get("feedback_history", []),
            "qa_reports": context_data.get("qa_reports", []),
            "chat_history": chat_result.chat_history if hasattr(chat_result, 'chat_history') else [],
        }
        
        # Track workflow completion
        tracker.complete_workflow(
            status=result["status"],
            iterations=result["iterations"]
        )
        
        # Display summary if progress enabled
        if show_progress:
            display.display_summary(tracker.get_statistics())
        
        # Log workflow completion
        duration = time.time() - start_time
        logger.log_workflow_complete(
            status=result["status"],
            iterations=result["iterations"],
            duration_seconds=duration
        )
        
        # Add progress statistics to result
        result["progress_stats"] = tracker.get_statistics()
        result["agent_activity"] = tracker.get_agent_activity()
        
        return result
    
    except Exception as e:
        # Track error
        tracker.track_error(
            error_type=type(e).__name__,
            message=str(e),
            agent_name=tracker.current_agent
        )
        
        # Log exception
        duration = time.time() - start_time
        logger.log_exception(
            e,
            context={
                "topic": brief.topic,
                "duration": f"{duration:.2f}s"
            }
        )
        
        # Re-raise as WorkflowError if not already
        if not isinstance(e, WorkflowError):
            raise WorkflowError(
                f"Workflow failed: {str(e)}",
                details={"original_error": type(e).__name__}
            ) from e
        raise


def _format_requirements(requirements: list) -> str:
    """Format requirements list as numbered items."""
    if not requirements:
        return "- No specific requirements"
    return "\n".join(f"{i}. {req}" for i, req in enumerate(requirements, 1))


def format_context_for_agent(context_variables: dict, agent_name: str) -> dict:
    """
    Format context variables for agent system message injection.
    
    Args:
        context_variables: Current context
        agent_name: Name of the agent
        
    Returns:
        Dict with formatted context for system message
    """
    brief = context_variables.get("brief", {})
    
    # Get latest feedback
    feedback_history = context_variables.get("feedback_history", [])
    if feedback_history:
        latest_feedback = feedback_history[-1].get("critic_feedback", {})
        latest_feedback_str = f"""
Severity: {latest_feedback.get('severity', 'N/A')}
Strengths: {len(latest_feedback.get('strengths', []))}
Weaknesses: {len(latest_feedback.get('weaknesses', []))}
Suggestions: {len(latest_feedback.get('suggestions', []))}"""
    else:
        latest_feedback_str = "No feedback yet"
    
    # Get draft preview
    current_draft = context_variables.get("current_draft", "")
    draft_preview = current_draft[:500] + "..." if len(current_draft) > 500 else current_draft
    
    # Get feedback summary
    feedback_summary = "\n".join([
        f"Iteration {fb.get('iteration', 0)}: {fb.get('critic_feedback', {}).get('severity', 'unknown')}"
        for fb in feedback_history
    ]) if feedback_history else "No feedback history"
    
    return {
        "topic": brief.get("topic", "N/A"),
        "target_audience": brief.get("target_audience", "N/A"),
        "tone": brief.get("tone", "N/A"),
        "length": brief.get("length", 0),
        "current_status": context_variables.get("current_status", "unknown"),
        "iteration_count": context_variables.get("iteration_count", 0),
        "latest_feedback": latest_feedback_str,
        "current_draft_preview": draft_preview,
        "feedback_summary": feedback_summary,
    }
