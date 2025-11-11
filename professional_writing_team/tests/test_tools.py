"""
Unit tests for tools (save_draft, provide_feedback, final_check, query_knowledge_base).
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from autogen.agentchat.group import ReplyResult
from professional_writing_team.tools.draft_tools import save_draft
from professional_writing_team.tools.feedback_tools import provide_feedback
from professional_writing_team.tools.qa_tools import final_check
from professional_writing_team.tools.rag_tools import (
    query_knowledge_base,
    initialize_doc_agent_manager,
    get_doc_agent_manager,
    ingest_knowledge_base,
    list_knowledge_base_categories
)


class TestSaveDraft:
    """Test cases for save_draft tool."""
    
    def test_save_draft_success(self):
        """Test successfully saving a draft."""
        context = {
            "brief": {"length": 500},
            "iteration_count": 0,
            "current_status": "initial"
        }
        draft = "This is a test draft with enough words to be valid."
        
        result = save_draft(draft, context)
        
        assert isinstance(result, ReplyResult)
        assert context["current_draft"] == draft
        assert context["iteration_count"] == 1
        assert context["current_status"] == "draft_ready"
        assert context["has_draft"] is True
        assert "Draft saved successfully" in result.values
    
    def test_save_draft_empty_content(self):
        """Test saving empty draft returns error."""
        context = {"iteration_count": 0}
        draft = ""
        
        result = save_draft(draft, context)
        
        assert isinstance(result, ReplyResult)
        assert "Error" in result.values
        assert "empty" in result.values.lower()
    
    def test_save_draft_whitespace_only(self):
        """Test saving whitespace-only draft returns error."""
        context = {"iteration_count": 0}
        draft = "   \n\t  "
        
        result = save_draft(draft, context)
        
        assert isinstance(result, ReplyResult)
        assert "Error" in result.values
    
    def test_save_draft_increments_iteration(self):
        """Test that iteration counter increments correctly."""
        context = {"iteration_count": 3}
        draft = "Test draft content"
        
        result = save_draft(draft, context)
        
        assert context["iteration_count"] == 4
        assert "iteration 4" in result.values
    
    def test_save_draft_length_warning_too_long(self):
        """Test length warning when draft is too long."""
        context = {
            "brief": {"length": 100},
            "iteration_count": 0
        }
        # Create draft with 150 words (50% longer than target)
        draft = " ".join(["word"] * 150)
        
        result = save_draft(draft, context)
        
        assert "longer than target" in result.values
        assert "150/100" in result.values
    
    def test_save_draft_length_warning_too_short(self):
        """Test length warning when draft is too short."""
        context = {
            "brief": {"length": 100},
            "iteration_count": 0
        }
        # Create draft with 50 words (50% shorter than target)
        draft = " ".join(["word"] * 50)
        
        result = save_draft(draft, context)
        
        assert "shorter than target" in result.values
        assert "50/100" in result.values
    
    def test_save_draft_no_length_target(self):
        """Test saving draft when no target length specified."""
        context = {
            "brief": {},
            "iteration_count": 0
        }
        draft = "Test draft without length target"
        
        result = save_draft(draft, context)
        
        assert isinstance(result, ReplyResult)
        assert context["has_draft"] is True


class TestProvideFeedback:
    """Test cases for provide_feedback tool."""
    
    def test_provide_feedback_major(self):
        """Test providing major feedback."""
        context = {"iteration_count": 1, "feedback_history": []}
        strengths = ["Good structure"]
        weaknesses = ["Poor grammar", "Unclear arguments"]
        suggestions = ["Fix grammar", "Clarify points"]
        severity = "major"
        
        result = provide_feedback(strengths, weaknesses, suggestions, severity, context)
        
        assert isinstance(result, ReplyResult)
        assert len(context["feedback_history"]) == 1
        assert context["has_feedback"] is True
        assert context["current_status"] == "feedback_ready"
        assert "MAJOR" in result.values
        assert "Major issues found" in result.values
    
    def test_provide_feedback_minor(self):
        """Test providing minor feedback."""
        context = {"iteration_count": 1, "feedback_history": []}
        strengths = ["Good content", "Clear structure"]
        weaknesses = ["Minor typo"]
        suggestions = ["Fix typo"]
        severity = "minor"
        
        result = provide_feedback(strengths, weaknesses, suggestions, severity, context)
        
        assert isinstance(result, ReplyResult)
        assert "MINOR" in result.values
        assert "Minor issues found" in result.values
    
    def test_provide_feedback_approved(self):
        """Test providing approved feedback."""
        context = {"iteration_count": 1, "feedback_history": []}
        strengths = ["Excellent content", "Perfect structure", "Great tone"]
        weaknesses = []
        suggestions = []
        severity = "approved"
        
        result = provide_feedback(strengths, weaknesses, suggestions, severity, context)
        
        assert isinstance(result, ReplyResult)
        assert "APPROVED" in result.values
        assert "Draft approved" in result.values
    
    def test_provide_feedback_invalid_severity(self):
        """Test providing feedback with invalid severity."""
        context = {"iteration_count": 1}
        strengths = ["Good"]
        weaknesses = []
        suggestions = []
        severity = "invalid_severity"
        
        result = provide_feedback(strengths, weaknesses, suggestions, severity, context)
        
        assert "Error" in result.values
        assert "Severity must be one of" in result.values
    
    def test_provide_feedback_empty_content(self):
        """Test providing feedback with no content."""
        context = {"iteration_count": 1}
        strengths = []
        weaknesses = []
        suggestions = []
        severity = "minor"
        
        result = provide_feedback(strengths, weaknesses, suggestions, severity, context)
        
        assert "Error" in result.values
        assert "must contain at least one" in result.values
    
    def test_provide_feedback_history_appended(self):
        """Test that feedback is appended to history."""
        context = {
            "iteration_count": 2,
            "feedback_history": [
                {"iteration": 1, "critic_feedback": {"severity": "major"}}
            ]
        }
        strengths = ["Improved"]
        weaknesses = []
        suggestions = []
        severity = "approved"
        
        result = provide_feedback(strengths, weaknesses, suggestions, severity, context)
        
        assert len(context["feedback_history"]) == 2
        assert context["feedback_history"][1]["iteration"] == 2
        assert context["feedback_history"][1]["critic_feedback"]["severity"] == "approved"
    
    def test_provide_feedback_creates_history(self):
        """Test that feedback history is created if not exists."""
        context = {"iteration_count": 1}
        strengths = ["Good"]
        weaknesses = []
        suggestions = []
        severity = "approved"
        
        result = provide_feedback(strengths, weaknesses, suggestions, severity, context)
        
        assert "feedback_history" in context
        assert len(context["feedback_history"]) == 1


class TestFinalCheck:
    """Test cases for final_check tool."""
    
    def test_final_check_approved(self):
        """Test QA check with approved status."""
        context = {"iteration_count": 1, "qa_reports": []}
        issues = []
        status = "approved"
        
        result = final_check(issues, status, context)
        
        assert isinstance(result, ReplyResult)
        assert len(context["qa_reports"]) == 1
        assert context["qa_completed"] is True
        assert context["current_status"] == "qa_approved"
        assert context["final_status"] == "completed"
        assert "APPROVED" in result.values
    
    def test_final_check_rejected(self):
        """Test QA check with rejected status."""
        context = {"iteration_count": 1, "qa_reports": []}
        issues = [
            {"type": "grammar", "severity": "critical", "description": "Major grammar error"}
        ]
        status = "rejected"
        
        result = final_check(issues, status, context)
        
        assert isinstance(result, ReplyResult)
        assert "REJECTED" in result.values
        assert "critical issues" in result.values.lower()
    
    def test_final_check_needs_fix(self):
        """Test QA check with needs_fix status."""
        context = {"iteration_count": 1, "qa_reports": []}
        issues = [
            {"type": "spelling", "severity": "minor", "description": "Typo in paragraph 2"}
        ]
        status = "needs_fix"
        
        result = final_check(issues, status, context)
        
        assert isinstance(result, ReplyResult)
        assert "NEEDS FIX" in result.values
        assert "minor issues" in result.values.lower()
    
    def test_final_check_invalid_status(self):
        """Test QA check with invalid status."""
        context = {"iteration_count": 1}
        issues = []
        status = "invalid_status"
        
        result = final_check(issues, status, context)
        
        assert "Error" in result.values
        assert "Status must be one of" in result.values
    
    def test_final_check_invalid_issue_type(self):
        """Test QA check with invalid issue type."""
        context = {"iteration_count": 1}
        issues = [
            {"type": "invalid_type", "severity": "minor", "description": "Test"}
        ]
        status = "needs_fix"
        
        result = final_check(issues, status, context)
        
        assert "Error" in result.values
    
    def test_final_check_invalid_issue_severity(self):
        """Test QA check with invalid issue severity."""
        context = {"iteration_count": 1}
        issues = [
            {"type": "grammar", "severity": "invalid", "description": "Test"}
        ]
        status = "needs_fix"
        
        result = final_check(issues, status, context)
        
        assert "Error" in result.values
    
    def test_final_check_approved_with_issues_error(self):
        """Test that approved status with issues returns error."""
        context = {"iteration_count": 1}
        issues = [
            {"type": "grammar", "severity": "minor", "description": "Test"}
        ]
        status = "approved"
        
        result = final_check(issues, status, context)
        
        assert "Error" in result.values
        assert "cannot be 'approved' if issues exist" in result.values
    
    def test_final_check_critical_not_rejected_error(self):
        """Test that critical issues require rejected status."""
        context = {"iteration_count": 1}
        issues = [
            {"type": "grammar", "severity": "critical", "description": "Critical error"}
        ]
        status = "needs_fix"
        
        result = final_check(issues, status, context)
        
        assert "Error" in result.values
        assert "must be 'rejected' if critical issues" in result.values
    
    def test_final_check_multiple_issues(self):
        """Test QA check with multiple issues."""
        context = {"iteration_count": 1, "qa_reports": []}
        issues = [
            {"type": "grammar", "severity": "minor", "description": "Grammar issue"},
            {"type": "spelling", "severity": "minor", "description": "Spelling issue"},
            {"type": "formatting", "severity": "minor", "description": "Format issue"}
        ]
        status = "needs_fix"
        
        result = final_check(issues, status, context)
        
        assert isinstance(result, ReplyResult)
        assert len(context["qa_reports"]) == 1
        assert len(context["qa_reports"][0]["issues"]) == 3
    
    def test_final_check_creates_qa_reports(self):
        """Test that qa_reports is created if not exists."""
        context = {"iteration_count": 1}
        issues = []
        status = "approved"
        
        result = final_check(issues, status, context)
        
        assert "qa_reports" in context
        assert len(context["qa_reports"]) == 1


class TestRAGTools:
    """Test cases for RAG tools."""
    
    def test_query_knowledge_base_not_initialized(self):
        """Test querying knowledge base when not initialized."""
        # Reset global manager
        import professional_writing_team.tools.rag_tools as rag_tools
        rag_tools._doc_agent_manager = None
        
        result = query_knowledge_base("test query", None, {})
        
        # Verify ReplyResult with error
        assert isinstance(result, ReplyResult)
        assert "Error" in result.values
        assert "not initialized" in result.values
    
    @patch('professional_writing_team.tools.rag_tools.DocAgentManager')
    def test_initialize_doc_agent_manager(self, mock_manager_class):
        """Test initializing DocAgent manager."""
        llm_config = {"model": "test"}
        
        initialize_doc_agent_manager(llm_config, "test_path")
        
        mock_manager_class.assert_called_once_with(llm_config, "test_path")
    
    @patch('professional_writing_team.tools.rag_tools.DocAgentManager')
    def test_query_knowledge_base_success(self, mock_manager_class):
        """Test successful knowledge base query."""
        mock_manager = Mock()
        mock_manager.query.return_value = "Test result"
        mock_manager_class.return_value = mock_manager
        
        initialize_doc_agent_manager({"model": "test"})
        result = query_knowledge_base("test query", "style_guide", {})
        
        # Verify ReplyResult
        assert isinstance(result, ReplyResult)
        assert result.values == "Test result"
        assert result.context_variables["last_rag_query"] == "test query"
        assert result.context_variables["last_rag_category"] == "style_guide"
        mock_manager.query.assert_called_once_with("test query", "style_guide")
    
    @patch('professional_writing_team.tools.rag_tools.DocAgentManager')
    def test_query_knowledge_base_no_category(self, mock_manager_class):
        """Test querying knowledge base without category."""
        mock_manager = Mock()
        mock_manager.query.return_value = "Test result"
        mock_manager_class.return_value = mock_manager
        
        initialize_doc_agent_manager({"model": "test"})
        result = query_knowledge_base("test query", None, {})
        
        # Verify ReplyResult
        assert isinstance(result, ReplyResult)
        assert result.values == "Test result"
        assert "last_rag_category" not in result.context_variables  # No category specified
        mock_manager.query.assert_called_once_with("test query", None)
    
    @patch('professional_writing_team.tools.rag_tools.DocAgentManager')
    def test_query_knowledge_base_exception(self, mock_manager_class):
        """Test handling exception during query."""
        mock_manager = Mock()
        mock_manager.query.side_effect = Exception("Test error")
        mock_manager_class.return_value = mock_manager
        
        initialize_doc_agent_manager({"model": "test"})
        result = query_knowledge_base("test query", None, {})
        
        # Verify error in ReplyResult
        assert isinstance(result, ReplyResult)
        assert "Error querying knowledge base" in result.values
    
    @patch('professional_writing_team.tools.rag_tools.DocAgentManager')
    def test_ingest_knowledge_base_all(self, mock_manager_class):
        """Test ingesting all categories."""
        mock_manager = Mock()
        mock_manager.ingest_all_categories.return_value = "Ingested all"
        mock_manager_class.return_value = mock_manager
        
        initialize_doc_agent_manager({"model": "test"})
        result = ingest_knowledge_base(context_variables={})
        
        # Verify ReplyResult
        assert isinstance(result, ReplyResult)
        assert result.values == "Ingested all"
        assert result.context_variables["last_ingestion_status"] == "Ingested all"
        mock_manager.ingest_all_categories.assert_called_once()
    
    @patch('professional_writing_team.tools.rag_tools.DocAgentManager')
    def test_ingest_knowledge_base_category(self, mock_manager_class):
        """Test ingesting specific category."""
        mock_manager = Mock()
        mock_manager.ingest_category.return_value = "Ingested category"
        mock_manager_class.return_value = mock_manager
        
        initialize_doc_agent_manager({"model": "test"})
        result = ingest_knowledge_base("style_guide", context_variables={})
        
        # Verify ReplyResult
        assert isinstance(result, ReplyResult)
        assert result.values == "Ingested category"
        assert result.context_variables["last_ingestion_status"] == "Ingested category"
        mock_manager.ingest_category.assert_called_once_with("style_guide")
    
    @patch('professional_writing_team.tools.rag_tools.DocAgentManager')
    def test_list_knowledge_base_categories(self, mock_manager_class):
        """Test listing knowledge base categories."""
        mock_manager = Mock()
        mock_manager.get_available_categories.return_value = ["style_guide", "writing_guidelines"]
        mock_manager.get_ingested_categories.return_value = ["style_guide"]
        mock_manager_class.return_value = mock_manager
        
        initialize_doc_agent_manager({"model": "test"})
        result = list_knowledge_base_categories(context_variables={})
        
        # Verify ReplyResult
        assert isinstance(result, ReplyResult)
        assert "style_guide" in result.values
        assert "writing_guidelines" in result.values
        assert "✓ Ingested" in result.values
        assert "○ Not ingested" in result.values
        assert result.context_variables["kb_available_categories"] == ["style_guide", "writing_guidelines"]
        assert result.context_variables["kb_ingested_categories"] == ["style_guide"]
    
    def test_get_doc_agent_manager_not_initialized(self):
        """Test getting manager when not initialized."""
        import professional_writing_team.tools.rag_tools as rag_tools
        rag_tools._doc_agent_manager = None
        
        with pytest.raises(RuntimeError, match="not initialized"):
            get_doc_agent_manager()
