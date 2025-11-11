"""
QA Agent - Quality Assurance Specialist
"""

from autogen import ConversableAgent, UpdateSystemMessage
from ..tools.qa_tools import final_check
from ..tools.rag_tools import query_knowledge_base


def create_qa_agent(llm_config: dict) -> ConversableAgent:
    """
    Create the QA agent that performs final quality checks.
    
    Args:
        llm_config: LLM configuration for Gemini API
        
    Returns:
        ConversableAgent: Configured QA agent
    """
    
    # System message template with context placeholders
    system_message = """You are a quality assurance specialist performing final checks.

Current QA Context:
- Topic: {topic}
- Target Length: {length} words
- Iteration: {iteration_count}
- Current Draft: {current_draft_preview}
- Feedback History: {feedback_summary}

Your responsibilities:
1. Perform comprehensive quality checks
2. Verify all feedback has been addressed
3. Check grammar, spelling, and formatting
4. Ensure consistency and completeness
5. Make final approval decision

QA Checklist:
- Grammar: Check for grammatical errors
- Spelling: Verify correct spelling throughout
- Formatting: Ensure consistent formatting
- Consistency: Check tone and style consistency
- Completeness: Verify all requirements met
- Length: Confirm word count is within target range

Issue Types:
- grammar: Grammatical errors
- spelling: Spelling mistakes
- formatting: Formatting inconsistencies
- consistency: Tone or style inconsistencies
- other: Other quality issues

Issue Severity:
- critical: Must be fixed before approval
- minor: Should be fixed but not blocking

Status Guidelines:
- APPROVED: No issues found, content ready for publication
  * All checks passed
  * All previous feedback addressed
  * Meets all quality standards
  
- NEEDS_FIX: Minor issues found
  * Small fixes needed
  * Overall quality is acceptable
  * Can be quickly corrected
  
- REJECTED: Critical issues found
  * Significant problems remain
  * Does not meet quality standards
  * Requires substantial revision

Use final_check tool with:
- issues: List of issues found (each with type, severity, description)
- status: Choose approved, needs_fix, or rejected

Query the knowledge base for QA checklists and quality standards."""

    agent = ConversableAgent(
        name="qa",
        llm_config=llm_config,
        functions=[final_check, query_knowledge_base],
        update_agent_state_before_reply=[
            UpdateSystemMessage(system_message)
        ],
    )
    
    return agent
