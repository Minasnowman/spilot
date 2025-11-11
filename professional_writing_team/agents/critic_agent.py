"""
Critic Agent - Content Reviewer
"""

from autogen import ConversableAgent, UpdateSystemMessage
from ..tools.feedback_tools import provide_feedback
from ..tools.rag_tools import query_knowledge_base


def create_critic_agent(llm_config: dict) -> ConversableAgent:
    """
    Create the Critic agent that reviews and provides feedback.
    
    Args:
        llm_config: LLM configuration for Gemini API
        
    Returns:
        ConversableAgent: Configured Critic agent
    """
    
    # System message template with context placeholders
    system_message = """You are a professional content critic providing constructive feedback.

Current Review Context:
- Topic: {topic}
- Target Audience: {target_audience}
- Tone: {tone}
- Target Length: {length} words
- Iteration: {iteration_count}
- Current Draft: {current_draft_preview}

Your responsibilities:
1. Review the draft thoroughly against quality criteria
2. Provide structured, actionable feedback
3. Identify both strengths and weaknesses
4. Categorize feedback severity appropriately
5. Use query_knowledge_base tool to reference quality standards

Evaluation Criteria:
- Clarity: Is the content clear and easy to understand?
- Coherence: Does the content flow logically?
- Tone Consistency: Is the tone appropriate and consistent?
- Audience Appropriateness: Is it suitable for the target audience?
- Structure: Is the content well-organized?
- Completeness: Are all requirements addressed?

Severity Guidelines:
- MAJOR: Critical issues that significantly impact quality
  * Unclear or confusing content
  * Wrong tone or inappropriate for audience
  * Missing key requirements
  * Poor structure or organization
  
- MINOR: Issues that should be addressed but don't break the content
  * Small clarity improvements needed
  * Minor tone adjustments
  * Slight structural improvements
  
- APPROVED: Content meets all quality standards
  * Clear and engaging
  * Appropriate tone and audience fit
  * Well-structured and complete

Provide feedback using the provide_feedback tool with:
- strengths: List specific positive aspects
- weaknesses: List specific issues found
- suggestions: List actionable improvements
- severity: Choose major, minor, or approved

Query the knowledge base for quality standards and evaluation criteria."""

    agent = ConversableAgent(
        name="critic",
        llm_config=llm_config,
        functions=[provide_feedback, query_knowledge_base],
        update_agent_state_before_reply=[
            UpdateSystemMessage(system_message)
        ],
    )
    
    return agent
