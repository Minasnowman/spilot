"""
Integration tests for workflow orchestration.
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from professional_writing_team.models.brief import WritingBrief
from professional_writing_team.orchestration.workflow import (
    initiate_writing_workflow,
    format_context_for_agent,
    _format_requirements
)
from professional_writing_team.orchestration.handoffs import (
    has_draft_ready,
    has_feedback_ready,
    is_feedback_major,
    is_feedback_minor_or_approved,
    is_qa_approved,
    is_qa_rejected_or_needs_fix,
    register_all_handoffs
)


class TestWorkflowHelpers:
    """Test cases for workflow helper functions."""
    
    def test_format_requirements_empty(self):
        """Test formatting empty requirements list."""
        result = _format_requirements([])
        assert "No specific requirements" in result
    
    def test_format_requirements_with_items(self):
        """Test formatting requirements with items."""
        requirements = ["Include statistics", "Cite sources", "Use examples"]
        result = _format_requirements(requirements)
        assert "1. Include statistics" in result
        assert "2. Cite sources" in result
        assert "3. Use examples" in result
    
    def test_format_context_for_agent_minimal(self):
        """Test formatting context with minimal data."""
        context = {
            "brief": {
                "topic": "AI",
                "target_audience": "Developers",
                "tone": "technical",
                "length": 1000
            },
            "current_status": "drafting",
            "iteration_count": 1
        }
        
        result = format_context_for_agent(context, "writer")
        
        assert result["topic"] == "AI"
        assert result["target_audience"] == "Developers"
        assert result["tone"] == "technical"
        assert result["length"] == 1000
        assert result["current_status"] == "drafting"
        assert result["iteration_count"] == 1
    
    def test_format_context_for_agent_with_feedback(self):
        """Test formatting context with feedback history."""
        context = {
            "brief": {"topic": "AI", "target_audience": "All", "tone": "casual", "length": 500},
            "current_status": "reviewing",
            "iteration_count": 2,
            "feedback_history": [
                {
                    "iteration": 1,
                    "critic_feedback": {
                        "severity": "major",
                        "strengths": ["Good intro"],
                        "weaknesses": ["Poor structure"],
                        "suggestions": ["Reorganize"]
                    }
                }
            ]
        }
        
        result = format_context_for_agent(context, "writer")
        
        assert "major" in result["latest_feedback"]
        assert "Iteration 1: major" in result["feedback_summary"]
    
    def test_format_context_for_agent_with_draft(self):
        """Test formatting context with draft."""
        long_draft = "word " * 200  # Create long draft
        context = {
            "brief": {"topic": "Test", "target_audience": "All", "tone": "casual", "length": 100},
            "current_status": "draft_ready",
            "iteration_count": 1,
            "current_draft": long_draft
        }
        
        result = format_context_for_agent(context, "critic")
        
        assert len(result["current_draft_preview"]) <= 503  # 500 + "..."
        assert "..." in result["current_draft_preview"]


class TestHandoffConditions:
    """Test cases for handoff condition functions."""
    
    def test_has_draft_ready_true(self):
        """Test has_draft_ready when draft exists."""
        mock_agent = Mock()
        mock_agent.get_context.return_value = True
        
        result = has_draft_ready(mock_agent, [])
        
        assert result is True
        mock_agent.get_context.assert_called_once_with("has_draft", False)
    
    def test_has_draft_ready_false(self):
        """Test has_draft_ready when no draft."""
        mock_agent = Mock()
        mock_agent.get_context.return_value = False
        
        result = has_draft_ready(mock_agent, [])
        
        assert result is False
    
    def test_has_feedback_ready_true(self):
        """Test has_feedback_ready when feedback exists."""
        mock_agent = Mock()
        mock_agent.get_context.return_value = True
        
        result = has_feedback_ready(mock_agent, [])
        
        assert result is True
    
    def test_is_feedback_major_true(self):
        """Test is_feedback_major when severity is major."""
        mock_agent = Mock()
        mock_agent.get_context.return_value = [
            {"critic_feedback": {"severity": "major"}}
        ]
        
        result = is_feedback_major(mock_agent, [])
        
        assert result is True
    
    def test_is_feedback_major_false(self):
        """Test is_feedback_major when severity is not major."""
        mock_agent = Mock()
        mock_agent.get_context.return_value = [
            {"critic_feedback": {"severity": "minor"}}
        ]
        
        result = is_feedback_major(mock_agent, [])
        
        assert result is False
    
    def test_is_feedback_major_no_history(self):
        """Test is_feedback_major with no feedback history."""
        mock_agent = Mock()
        mock_agent.get_context.return_value = []
        
        result = is_feedback_major(mock_agent, [])
        
        assert result is False
    
    def test_is_feedback_minor_or_approved_minor(self):
        """Test is_feedback_minor_or_approved with minor severity."""
        mock_agent = Mock()
        mock_agent.get_context.return_value = [
            {"critic_feedback": {"severity": "minor"}}
        ]
        
        result = is_feedback_minor_or_approved(mock_agent, [])
        
        assert result is True
    
    def test_is_feedback_minor_or_approved_approved(self):
        """Test is_feedback_minor_or_approved with approved severity."""
        mock_agent = Mock()
        mock_agent.get_context.return_value = [
            {"critic_feedback": {"severity": "approved"}}
        ]
        
        result = is_feedback_minor_or_approved(mock_agent, [])
        
        assert result is True
    
    def test_is_feedback_minor_or_approved_major(self):
        """Test is_feedback_minor_or_approved with major severity."""
        mock_agent = Mock()
        mock_agent.get_context.return_value = [
            {"critic_feedback": {"severity": "major"}}
        ]
        
        result = is_feedback_minor_or_approved(mock_agent, [])
        
        assert result is False
    
    def test_is_qa_approved_true(self):
        """Test is_qa_approved when status is approved."""
        mock_agent = Mock()
        mock_agent.get_context.return_value = [
            {"status": "approved"}
        ]
        
        result = is_qa_approved(mock_agent, [])
        
        assert result is True
    
    def test_is_qa_approved_false(self):
        """Test is_qa_approved when status is not approved."""
        mock_agent = Mock()
        mock_agent.get_context.return_value = [
            {"status": "rejected"}
        ]
        
        result = is_qa_approved(mock_agent, [])
        
        assert result is False
    
    def test_is_qa_rejected_or_needs_fix_rejected(self):
        """Test is_qa_rejected_or_needs_fix with rejected status."""
        mock_agent = Mock()
        mock_agent.get_context.return_value = [
            {"status": "rejected"}
        ]
        
        result = is_qa_rejected_or_needs_fix(mock_agent, [])
        
        assert result is True
    
    def test_is_qa_rejected_or_needs_fix_needs_fix(self):
        """Test is_qa_rejected_or_needs_fix with needs_fix status."""
        mock_agent = Mock()
        mock_agent.get_context.return_value = [
            {"status": "needs_fix"}
        ]
        
        result = is_qa_rejected_or_needs_fix(mock_agent, [])
        
        assert result is True
    
    def test_is_qa_rejected_or_needs_fix_approved(self):
        """Test is_qa_rejected_or_needs_fix with approved status."""
        mock_agent = Mock()
        mock_agent.get_context.return_value = [
            {"status": "approved"}
        ]
        
        result = is_qa_rejected_or_needs_fix(mock_agent, [])
        
        assert result is False


class TestRegisterHandoffs:
    """Test cases for handoff registration."""
    
    @patch('professional_writing_team.orchestration.handoffs.register_hand_off')
    def test_register_all_handoffs_called(self, mock_register):
        """Test that register_all_handoffs calls register_hand_off for all agents."""
        mock_assistant = Mock()
        mock_writer = Mock()
        mock_critic = Mock()
        mock_qa = Mock()
        
        register_all_handoffs(mock_assistant, mock_writer, mock_critic, mock_qa)
        
        # Should be called 4 times (once for each agent)
        assert mock_register.call_count == 4
    
    @patch('professional_writing_team.orchestration.handoffs.register_hand_off')
    def test_register_all_handoffs_agents(self, mock_register):
        """Test that handoffs are registered for correct agents."""
        mock_assistant = Mock(name="assistant")
        mock_writer = Mock(name="writer")
        mock_critic = Mock(name="critic")
        mock_qa = Mock(name="qa")
        
        register_all_handoffs(mock_assistant, mock_writer, mock_critic, mock_qa)
        
        # Get all agent arguments from calls
        agents_registered = [call[1]['agent'] for call in mock_register.call_args_list]
        
        assert mock_assistant in agents_registered
        assert mock_writer in agents_registered
        assert mock_critic in agents_registered
        assert mock_qa in agents_registered


class TestWorkflowIntegration:
    """Integration tests for complete workflow."""
    
    @patch('professional_writing_team.orchestration.workflow.initiate_swarm_chat')
    @patch('professional_writing_team.orchestration.workflow.create_assistant_agent')
    @patch('professional_writing_team.orchestration.workflow.create_writer_agent')
    @patch('professional_writing_team.orchestration.workflow.create_critic_agent')
    @patch('professional_writing_team.orchestration.workflow.create_qa_agent')
    @patch('professional_writing_team.orchestration.workflow.register_all_handoffs')
    def test_happy_path_workflow(
        self,
        mock_register,
        mock_qa,
        mock_critic,
        mock_writer,
        mock_assistant,
        mock_swarm_chat
    ):
        """Test complete happy path workflow."""
        # Setup mocks
        mock_assistant.return_value = Mock(name="assistant")
        mock_writer.return_value = Mock(name="writer")
        mock_critic.return_value = Mock(name="critic")
        mock_qa.return_value = Mock(name="qa")
        
        # Mock swarm chat result
        mock_result = Mock()
        mock_result.context_variables = {
            "current_draft": "Final content",
            "final_status": "completed",
            "iteration_count": 1,
            "feedback_history": [],
            "qa_reports": [{"status": "approved"}]
        }
        mock_result.chat_history = []
        mock_swarm_chat.return_value = mock_result
        
        # Create brief
        brief = WritingBrief(
            topic="AI in Healthcare",
            target_audience="Healthcare professionals",
            tone="professional",
            length=1000
        )
        
        llm_configs = {
            "assistant": {"model": "gemini-1.5-flash"},
            "writer": {"model": "gemini-1.5-flash"},
            "critic": {"model": "gemini-1.5-flash"},
            "qa": {"model": "gemini-1.5-flash"}
        }
        
        # Execute workflow
        result = initiate_writing_workflow(
            brief=brief,
            llm_configs=llm_configs,
            max_rounds=10,
            show_progress=False
        )
        
        # Verify result
        assert result["final_content"] == "Final content"
        assert result["status"] == "completed"
        assert result["iterations"] == 1
        assert "feedback_history" in result
        assert "qa_reports" in result
    
    @patch('professional_writing_team.orchestration.workflow.initiate_swarm_chat')
    @patch('professional_writing_team.orchestration.workflow.create_assistant_agent')
    @patch('professional_writing_team.orchestration.workflow.create_writer_agent')
    @patch('professional_writing_team.orchestration.workflow.create_critic_agent')
    @patch('professional_writing_team.orchestration.workflow.create_qa_agent')
    @patch('professional_writing_team.orchestration.workflow.register_all_handoffs')
    def test_revision_workflow(
        self,
        mock_register,
        mock_qa,
        mock_critic,
        mock_writer,
        mock_assistant,
        mock_swarm_chat
    ):
        """Test workflow with revision cycle."""
        # Setup mocks
        mock_assistant.return_value = Mock(name="assistant")
        mock_writer.return_value = Mock(name="writer")
        mock_critic.return_value = Mock(name="critic")
        mock_qa.return_value = Mock(name="qa")
        
        # Mock swarm chat result with multiple iterations
        mock_result = Mock()
        mock_result.context_variables = {
            "current_draft": "Revised content",
            "final_status": "completed",
            "iteration_count": 3,
            "feedback_history": [
                {"iteration": 1, "critic_feedback": {"severity": "major"}},
                {"iteration": 2, "critic_feedback": {"severity": "minor"}},
            ],
            "qa_reports": [{"status": "approved"}]
        }
        mock_result.chat_history = []
        mock_swarm_chat.return_value = mock_result
        
        # Create brief
        brief = WritingBrief(
            topic="Test Topic",
            target_audience="General",
            tone="casual",
            length=500
        )
        
        llm_configs = {
            "assistant": {"model": "gemini-1.5-flash"},
            "writer": {"model": "gemini-1.5-flash"},
            "critic": {"model": "gemini-1.5-flash"},
            "qa": {"model": "gemini-1.5-flash"}
        }
        
        # Execute workflow
        result = initiate_writing_workflow(
            brief=brief,
            llm_configs=llm_configs,
            max_rounds=20,
            show_progress=False
        )
        
        # Verify multiple iterations
        assert result["iterations"] == 3
        assert len(result["feedback_history"]) == 2
        assert result["status"] == "completed"
    
    @patch('professional_writing_team.orchestration.workflow.initiate_swarm_chat')
    @patch('professional_writing_team.orchestration.workflow.create_assistant_agent')
    @patch('professional_writing_team.orchestration.workflow.create_writer_agent')
    @patch('professional_writing_team.orchestration.workflow.create_critic_agent')
    @patch('professional_writing_team.orchestration.workflow.create_qa_agent')
    @patch('professional_writing_team.orchestration.workflow.register_all_handoffs')
    def test_workflow_error_handling(
        self,
        mock_register,
        mock_qa,
        mock_critic,
        mock_writer,
        mock_assistant,
        mock_swarm_chat
    ):
        """Test workflow error handling."""
        # Setup mocks
        mock_assistant.return_value = Mock(name="assistant")
        mock_writer.return_value = Mock(name="writer")
        mock_critic.return_value = Mock(name="critic")
        mock_qa.return_value = Mock(name="qa")
        
        # Mock swarm chat to raise exception
        mock_swarm_chat.side_effect = Exception("Test error")
        
        # Create brief
        brief = WritingBrief(
            topic="Test",
            target_audience="All",
            tone="casual",
            length=100
        )
        
        llm_configs = {
            "assistant": {"model": "gemini-1.5-flash"},
            "writer": {"model": "gemini-1.5-flash"},
            "critic": {"model": "gemini-1.5-flash"},
            "qa": {"model": "gemini-1.5-flash"}
        }
        
        # Execute workflow and expect error
        with pytest.raises(Exception):
            initiate_writing_workflow(
                brief=brief,
                llm_configs=llm_configs,
                show_progress=False
            )
