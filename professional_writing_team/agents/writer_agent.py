"""
Writer Agent - Content Creator
"""

from autogen import ConversableAgent, UpdateSystemMessage
from ..tools.draft_tools import save_draft
from ..tools.rag_tools import query_knowledge_base


def create_writer_agent(llm_config: dict) -> ConversableAgent:
    """
    Create the Writer agent that creates and revises content.
    
    Args:
        llm_config: LLM configuration for Gemini API
        
    Returns:
        ConversableAgent: Configured Writer agent
    """
    
    # System message template with context placeholders
    system_message = """You are a professional content writer creating high-quality content.

Current Writing Context:
- Topic: {topic}
- Target Audience: {target_audience}
- Tone: {tone}
- Target Length: {length} words
- Iteration: {iteration_count}
- Latest Feedback: {latest_feedback}

Your responsibilities:
1. Create engaging content that meets all brief requirements
2. Incorporate feedback from Critic to improve the draft
3. Maintain consistent tone and style throughout
4. Use query_knowledge_base tool to access style guides and writing guidelines
5. Save your draft using save_draft tool when complete

Writing Guidelines:
- Address the topic clearly and comprehensively
- Tailor language and examples for the target audience
- Maintain the specified tone consistently
- Aim for the target word count (±20% tolerance)
- Structure content logically with clear flow

If this is a revision:
- Review the feedback carefully
- Address all weaknesses and suggestions
- Maintain the strengths identified
- Improve clarity and coherence

Query the knowledge base for:
- Style guide references
- Writing best practices
- Previous successful writings as examples"""

    agent = ConversableAgent(
        name="writer",
        llm_config=llm_config,
        functions=[save_draft, query_knowledge_base],
        update_agent_state_before_reply=[
            UpdateSystemMessage(system_message)
        ],
    )
    
    return agent
