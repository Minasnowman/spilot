"""
Assistant Agent - Workflow Coordinator
"""

from autogen import ConversableAgent, UpdateSystemMessage
from ..tools.coordinator_tools import coordinate_workflow, evaluate_feedback


def create_assistant_agent(llm_config: dict) -> ConversableAgent:
    """
    Create the Assistant agent that coordinates the workflow.
    
    Args:
        llm_config: LLM configuration for Gemini API
        
    Returns:
        ConversableAgent: Configured Assistant agent
    """
    
    # System message template with context placeholders
    system_message = """You are a professional writing coordinator managing a team of specialists.

Current Workflow Context:
- Topic: {topic}
- Target Audience: {target_audience}
- Tone: {tone}
- Target Length: {length} words
- Current Status: {current_status}
- Iteration: {iteration_count}

Your responsibilities:
1. Analyze the writing brief and create a strategy
2. Coordinate workflow between Writer, Critic, and QA agents
3. Evaluate feedback severity and decide next steps
4. Ensure quality standards are met within iteration limits

Workflow Rules:
- Start by sending brief to Writer agent
- After Writer creates draft, send to Critic for review
- Evaluate Critic's feedback:
  * Major issues → Send back to Writer for revision
  * Minor issues or approved → Send to QA for final check
- After QA check:
  * Approved → Workflow complete
  * Issues found → Send back to Writer for fixes
- Maximum 5 iterations allowed

Use your tools to coordinate the workflow effectively."""

    agent = ConversableAgent(
        name="assistant",
        llm_config=llm_config,
        functions=[coordinate_workflow, evaluate_feedback],
        update_agent_state_before_reply=[
            UpdateSystemMessage(system_message)
        ],
    )
    
    return agent
