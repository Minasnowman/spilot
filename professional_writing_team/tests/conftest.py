"""
Pytest configuration and shared fixtures for tests.
"""

import pytest
from unittest.mock import Mock
from professional_writing_team.models.brief import WritingBrief
from professional_writing_team.models.feedback import CriticFeedback
from professional_writing_team.models.qa_report import QAReport, QAIssue


@pytest.fixture
def sample_brief():
    """Fixture for a sample WritingBrief."""
    return WritingBrief(
        topic="AI in Healthcare",
        target_audience="Healthcare professionals",
        tone="professional",
        length=1000,
        requirements=["Include statistics", "Cite sources", "Use examples"]
    )


@pytest.fixture
def sample_feedback_major():
    """Fixture for major severity feedback."""
    return CriticFeedback(
        strengths=["Good introduction"],
        weaknesses=["Poor structure", "Unclear arguments"],
        suggestions=["Reorganize content", "Clarify main points"],
        severity="major"
    )


@pytest.fixture
def sample_feedback_minor():
    """Fixture for minor severity feedback."""
    return CriticFeedback(
        strengths=["Clear structure", "Good examples"],
        weaknesses=["Minor typo in paragraph 3"],
        suggestions=["Fix typo"],
        severity="minor"
    )


@pytest.fixture
def sample_feedback_approved():
    """Fixture for approved feedback."""
    return CriticFeedback(
        strengths=["Excellent content", "Perfect structure", "Great tone"],
        weaknesses=[],
        suggestions=[],
        severity="approved"
    )


@pytest.fixture
def sample_qa_issue_critical():
    """Fixture for critical QA issue."""
    return QAIssue(
        type="grammar",
        severity="critical",
        description="Subject-verb agreement error in main paragraph"
    )


@pytest.fixture
def sample_qa_issue_minor():
    """Fixture for minor QA issue."""
    return QAIssue(
        type="spelling",
        severity="minor",
        description="Typo in conclusion"
    )


@pytest.fixture
def sample_qa_report_approved():
    """Fixture for approved QA report."""
    return QAReport(
        issues=[],
        status="approved"
    )


@pytest.fixture
def sample_qa_report_rejected():
    """Fixture for rejected QA report."""
    return QAReport(
        issues=[
            QAIssue(type="grammar", severity="critical", description="Critical error")
        ],
        status="rejected"
    )


@pytest.fixture
def sample_context_variables():
    """Fixture for sample context variables."""
    return {
        "brief": {
            "topic": "Test Topic",
            "target_audience": "General audience",
            "tone": "casual",
            "length": 500
        },
        "current_status": "initializing",
        "iteration_count": 0,
        "current_draft": "",
        "has_draft": False,
        "has_feedback": False,
        "qa_completed": False,
        "feedback_history": [],
        "qa_reports": []
    }


@pytest.fixture
def sample_llm_configs():
    """Fixture for sample LLM configurations."""
    return {
        "assistant": {"model": "gemini-1.5-flash"},
        "writer": {"model": "gemini-1.5-flash"},
        "critic": {"model": "gemini-1.5-flash"},
        "qa": {"model": "gemini-1.5-flash"}
    }


@pytest.fixture
def mock_doc_agent():
    """Fixture for mocked DocAgent."""
    mock_agent = Mock()
    mock_result = Mock()
    mock_result.process.return_value = "Mocked query result"
    mock_agent.run.return_value = mock_result
    return mock_agent


@pytest.fixture
def mock_swarm_chat_result():
    """Fixture for mocked swarm chat result."""
    mock_result = Mock()
    mock_result.context_variables = {
        "current_draft": "Final content",
        "final_status": "completed",
        "iteration_count": 1,
        "feedback_history": [],
        "qa_reports": [{"status": "approved"}]
    }
    mock_result.chat_history = []
    return mock_result



@pytest.fixture(autouse=True)
def reset_rag_manager():
    """Automatically reset RAG manager before each test."""
    try:
        import professional_writing_team.tools.rag_tools as rag_tools
        rag_tools._doc_agent_manager = None
        yield
        rag_tools._doc_agent_manager = None
    except ImportError:
        # DocAgent experimental feature not available, skip RAG reset
        yield









@pytest.fixture
def mock_progress_tracker():
    """Fixture for mocked progress tracker."""
    with pytest.mock.patch('professional_writing_team.core.progress_tracker.get_tracker') as mock:
        tracker = Mock()
        tracker.track_tool_execution = Mock()
        tracker.start_iteration = Mock()
        tracker.start_agent = Mock()
        tracker.track_handoff = Mock()
        tracker.get_statistics = Mock(return_value={})
        tracker.get_agent_activity = Mock(return_value={})
        mock.return_value = tracker
        yield tracker


@pytest.fixture
def mock_logger():
    """Fixture for mocked logger."""
    with pytest.mock.patch('professional_writing_team.core.logger.get_logger') as mock:
        logger = Mock()
        logger.info = Mock()
        logger.warning = Mock()
        logger.error = Mock()
        logger.log_workflow_start = Mock()
        logger.log_workflow_complete = Mock()
        logger.log_exception = Mock()
        mock.return_value = logger
        yield logger
