"""
Handoff configurations for group chat orchestration using AG2 latest API.
"""

from autogen.agentchat.group import (
    AgentTarget,
    OnCondition,
    StringLLMCondition,
    OnContextCondition,
    ExpressionContextCondition,
    ContextExpression,
    RevertToUserTarget,
    TerminateTarget,
)


def register_all_handoffs(assistant, writer, critic, qa):
    """
    Register all handoff configurations using AG2 latest API.
    
    This uses the new agent.handoffs API instead of register_hand_off.
    
    Args:
        assistant: Assistant agent
        writer: Writer agent
        critic: Critic agent
        qa: QA agent
    """
    
    # ===== ASSISTANT AGENT HANDOFFS =====
    # LLM-based conditions for routing
    assistant.handoffs.add_llm_conditions([
        OnCondition(
            target=AgentTarget(writer),
            condition=StringLLMCondition(
                prompt="Route to writer when user requests content creation or revision based on feedback"
            ),
        ),
        OnCondition(
            target=AgentTarget(critic),
            condition=StringLLMCondition(
                prompt="Route to critic when draft is ready for review"
            ),
        ),
        OnCondition(
            target=AgentTarget(qa),
            condition=StringLLMCondition(
                prompt="Route to QA when content needs final quality check"
            ),
        ),
    ])
    
    # Context-based conditions
    assistant.handoffs.add_context_conditions([
        OnContextCondition(
            target=AgentTarget(critic),
            condition=ExpressionContextCondition(
                expression=ContextExpression("${has_draft} == True")
            ),
        ),
        OnContextCondition(
            target=AgentTarget(qa),
            condition=ExpressionContextCondition(
                expression=ContextExpression("${feedback_severity} in ['minor', 'approved']")
            ),
        ),
    ])
    
    # Default after-work behavior
    assistant.handoffs.set_after_work(RevertToUserTarget())
    
    # ===== WRITER AGENT HANDOFFS =====
    writer.handoffs.add_context_conditions([
        OnContextCondition(
            target=AgentTarget(assistant),
            condition=ExpressionContextCondition(
                expression=ContextExpression("${has_draft} == True")
            ),
        ),
    ])
    writer.handoffs.set_after_work(RevertToUserTarget())
    
    # ===== CRITIC AGENT HANDOFFS =====
    critic.handoffs.add_context_conditions([
        OnContextCondition(
            target=AgentTarget(assistant),
            condition=ExpressionContextCondition(
                expression=ContextExpression("${has_feedback} == True")
            ),
        ),
    ])
    critic.handoffs.set_after_work(RevertToUserTarget())
    
    # ===== QA AGENT HANDOFFS =====
    qa.handoffs.add_context_conditions([
        # Terminate if QA approved
        OnContextCondition(
            target=TerminateTarget(),
            condition=ExpressionContextCondition(
                expression=ContextExpression("${qa_status} == 'approved'")
            ),
        ),
        # Return to assistant if issues found
        OnContextCondition(
            target=AgentTarget(assistant),
            condition=ExpressionContextCondition(
                expression=ContextExpression("${qa_status} in ['rejected', 'needs_fix']")
            ),
        ),
    ])
    qa.handoffs.set_after_work(RevertToUserTarget())
