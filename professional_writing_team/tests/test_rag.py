"""
Integration tests for RAG (Retrieval-Augmented Generation) functionality.
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from pathlib import Path
from professional_writing_team.rag.doc_agent_manager import DocAgentManager
from professional_writing_team.tools.rag_tools import (
    initialize_doc_agent_manager,
    query_knowledge_base,
    ingest_knowledge_base,
    list_knowledge_base_categories,
    get_doc_agent_manager
)


class TestDocAgentManager:
    """Test cases for DocAgentManager."""
    
    @patch('professional_writing_team.rag.doc_agent_manager.DocAgent')
    def test_initialization(self, mock_doc_agent):
        """Test DocAgentManager initialization."""
        llm_config = {"model": "gemini-1.5-flash"}
        
        manager = DocAgentManager(llm_config, "test_kb")
        
        assert manager.llm_config == llm_config
        assert manager.knowledge_base_path == Path("test_kb")
        assert len(manager.doc_agents) == 3
        assert "style_guide" in manager.doc_agents
        assert "writing_guidelines" in manager.doc_agents
        assert "previous_writings" in manager.doc_agents
    
    @patch('professional_writing_team.rag.doc_agent_manager.DocAgent')
    def test_get_available_categories(self, mock_doc_agent):
        """Test getting available categories."""
        manager = DocAgentManager({"model": "test"})
        
        categories = manager.get_available_categories()
        
        assert len(categories) == 3
        assert "style_guide" in categories
        assert "writing_guidelines" in categories
        assert "previous_writings" in categories
    
    @patch('professional_writing_team.rag.doc_agent_manager.DocAgent')
    def test_get_ingested_categories_empty(self, mock_doc_agent):
        """Test getting ingested categories when none ingested."""
        manager = DocAgentManager({"model": "test"})
        
        categories = manager.get_ingested_categories()
        
        assert len(categories) == 0
    
    @patch('professional_writing_team.rag.doc_agent_manager.DocAgent')
    def test_ingest_category_unknown(self, mock_doc_agent):
        """Test ingesting unknown category."""
        manager = DocAgentManager({"model": "test"})
        
        result = manager.ingest_category("unknown_category")
        
        assert "Error" in result
        assert "Unknown category" in result
    
    @patch('professional_writing_team.rag.doc_agent_manager.DocAgent')
    def test_ingest_category_already_ingested(self, mock_doc_agent):
        """Test ingesting already ingested category."""
        manager = DocAgentManager({"model": "test"})
        manager.ingested_categories.add("style_guide")
        
        result = manager.ingest_category("style_guide")
        
        assert "already ingested" in result
    
    @patch('professional_writing_team.rag.doc_agent_manager.DocAgent')
    @patch('pathlib.Path.exists')
    def test_ingest_category_path_not_exists(self, mock_exists, mock_doc_agent):
        """Test ingesting category when path doesn't exist."""
        mock_exists.return_value = False
        manager = DocAgentManager({"model": "test"})
        
        result = manager.ingest_category("style_guide")
        
        assert "Error" in result
        assert "does not exist" in result
    
    @patch('professional_writing_team.rag.doc_agent_manager.DocAgent')
    @patch('pathlib.Path.exists')
    @patch('pathlib.Path.glob')
    def test_ingest_category_no_files(self, mock_glob, mock_exists, mock_doc_agent):
        """Test ingesting category with no markdown files."""
        mock_exists.return_value = True
        mock_glob.return_value = []
        manager = DocAgentManager({"model": "test"})
        
        result = manager.ingest_category("style_guide")
        
        assert "Warning" in result
        assert "No markdown files" in result
    
    @patch('professional_writing_team.rag.doc_agent_manager.DocAgent')
    @patch('pathlib.Path.exists')
    @patch('pathlib.Path.glob')
    def test_ingest_category_success(self, mock_glob, mock_exists, mock_doc_agent):
        """Test successful category ingestion."""
        mock_exists.return_value = True
        mock_file1 = Mock()
        mock_file1.name = "file1.md"
        mock_file1.absolute.return_value = "/path/to/file1.md"
        mock_glob.return_value = [mock_file1]
        
        mock_agent_instance = Mock()
        mock_result = Mock()
        mock_result.process.return_value = "Ingested"
        mock_agent_instance.run.return_value = mock_result
        mock_doc_agent.return_value = mock_agent_instance
        
        manager = DocAgentManager({"model": "test"})
        result = manager.ingest_category("style_guide")
        
        assert "ingestion complete" in result
        assert "✓ Ingested: file1.md" in result
        assert "style_guide" in manager.ingested_categories
    
    @patch('professional_writing_team.rag.doc_agent_manager.DocAgent')
    @patch('pathlib.Path.exists')
    @patch('pathlib.Path.glob')
    def test_ingest_category_with_error(self, mock_glob, mock_exists, mock_doc_agent):
        """Test category ingestion with file error."""
        mock_exists.return_value = True
        mock_file1 = Mock()
        mock_file1.name = "file1.md"
        mock_file1.absolute.return_value = "/path/to/file1.md"
        mock_glob.return_value = [mock_file1]
        
        mock_agent_instance = Mock()
        mock_agent_instance.run.side_effect = Exception("Test error")
        mock_doc_agent.return_value = mock_agent_instance
        
        manager = DocAgentManager({"model": "test"})
        result = manager.ingest_category("style_guide")
        
        assert "✗ Failed to ingest file1.md" in result
    
    @patch('professional_writing_team.rag.doc_agent_manager.DocAgent')
    def test_ingest_all_categories(self, mock_doc_agent):
        """Test ingesting all categories."""
        manager = DocAgentManager({"model": "test"})
        
        with patch.object(manager, 'ingest_category') as mock_ingest:
            mock_ingest.return_value = "Success"
            result = manager.ingest_all_categories()
            
            assert mock_ingest.call_count == 3
            assert "Success" in result
    
    @patch('professional_writing_team.rag.doc_agent_manager.DocAgent')
    def test_query_unknown_category(self, mock_doc_agent):
        """Test querying unknown category."""
        manager = DocAgentManager({"model": "test"})
        
        result = manager.query("test query", category="unknown")
        
        assert "Error" in result
        assert "Unknown category" in result
    
    @patch('professional_writing_team.rag.doc_agent_manager.DocAgent')
    def test_query_auto_ingest(self, mock_doc_agent):
        """Test that query auto-ingests category if not ingested."""
        mock_agent_instance = Mock()
        mock_result = Mock()
        mock_result.process.return_value = "Query result"
        mock_agent_instance.run.return_value = mock_result
        mock_doc_agent.return_value = mock_agent_instance
        
        manager = DocAgentManager({"model": "test"})
        
        with patch.object(manager, 'ingest_category') as mock_ingest:
            mock_ingest.return_value = "Ingested"
            result = manager.query("test query", category="style_guide")
            
            mock_ingest.assert_called_once_with("style_guide")
    
    @patch('professional_writing_team.rag.doc_agent_manager.DocAgent')
    def test_query_specific_category_success(self, mock_doc_agent):
        """Test successful query on specific category."""
        mock_agent_instance = Mock()
        mock_result = Mock()
        mock_result.process.return_value = "Query result"
        mock_agent_instance.run.return_value = mock_result
        mock_doc_agent.return_value = mock_agent_instance
        
        manager = DocAgentManager({"model": "test"})
        manager.ingested_categories.add("style_guide")
        
        result = manager.query("test query", category="style_guide")
        
        assert result == "Query result"
        mock_agent_instance.run.assert_called_once()
    
    @patch('professional_writing_team.rag.doc_agent_manager.DocAgent')
    def test_query_specific_category_error(self, mock_doc_agent):
        """Test query error on specific category."""
        mock_agent_instance = Mock()
        mock_agent_instance.run.side_effect = Exception("Test error")
        mock_doc_agent.return_value = mock_agent_instance
        
        manager = DocAgentManager({"model": "test"})
        manager.ingested_categories.add("style_guide")
        
        result = manager.query("test query", category="style_guide")
        
        assert "Error querying" in result
    
    @patch('professional_writing_team.rag.doc_agent_manager.DocAgent')
    def test_query_all_categories(self, mock_doc_agent):
        """Test querying all categories."""
        mock_agent_instance = Mock()
        mock_result = Mock()
        mock_result.process.return_value = "Query result"
        mock_agent_instance.run.return_value = mock_result
        mock_doc_agent.return_value = mock_agent_instance
        
        manager = DocAgentManager({"model": "test"})
        
        with patch.object(manager, 'ingest_category') as mock_ingest:
            mock_ingest.return_value = "Ingested"
            result = manager.query("test query")
            
            # Should ingest all 3 categories
            assert mock_ingest.call_count == 3
            assert "[From" in result
    
    @patch('professional_writing_team.rag.doc_agent_manager.DocAgent')
    def test_query_all_categories_no_results(self, mock_doc_agent):
        """Test querying all categories with no results."""
        mock_agent_instance = Mock()
        mock_result = Mock()
        mock_result.process.return_value = "no information found"
        mock_agent_instance.run.return_value = mock_result
        mock_doc_agent.return_value = mock_agent_instance
        
        manager = DocAgentManager({"model": "test"})
        manager.ingested_categories = {"style_guide", "writing_guidelines", "previous_writings"}
        
        result = manager.query("test query")
        
        assert "No relevant information found" in result
    
    @patch('professional_writing_team.rag.doc_agent_manager.DocAgent')
    def test_clear_category(self, mock_doc_agent):
        """Test clearing category ingestion status."""
        manager = DocAgentManager({"model": "test"})
        manager.ingested_categories.add("style_guide")
        
        result = manager.clear_category("style_guide")
        
        assert "cleared" in result
        assert "style_guide" not in manager.ingested_categories
    
    @patch('professional_writing_team.rag.doc_agent_manager.DocAgent')
    def test_clear_category_not_ingested(self, mock_doc_agent):
        """Test clearing category that wasn't ingested."""
        manager = DocAgentManager({"model": "test"})
        
        result = manager.clear_category("style_guide")
        
        assert "was not ingested" in result


class TestRAGToolsIntegration:
    """Integration tests for RAG tools."""
    
    def setup_method(self):
        """Reset global manager before each test."""
        import professional_writing_team.tools.rag_tools as rag_tools
        rag_tools._doc_agent_manager = None
    
    @patch('professional_writing_team.tools.rag_tools.DocAgentManager')
    def test_initialize_and_query(self, mock_manager_class):
        """Test initializing manager and querying."""
        mock_manager = Mock()
        mock_manager.query.return_value = "Test result"
        mock_manager_class.return_value = mock_manager
        
        llm_config = {"model": "gemini-1.5-flash"}
        initialize_doc_agent_manager(llm_config, "test_kb")
        
        result = query_knowledge_base("test query", "style_guide", {})
        
        # Verify SwarmResult structure
        assert hasattr(result, 'values')
        assert hasattr(result, 'context_variables')
        assert result.values == "Test result"
        assert result.context_variables["last_rag_query"] == "test query"
        assert result.context_variables["last_rag_result"] == "Test result"
        assert result.context_variables["last_rag_category"] == "style_guide"
        mock_manager.query.assert_called_once_with("test query", "style_guide")
    
    @patch('professional_writing_team.tools.rag_tools.DocAgentManager')
    def test_ingest_and_list(self, mock_manager_class):
        """Test ingesting and listing categories."""
        mock_manager = Mock()
        mock_manager.ingest_all_categories.return_value = "Ingested all"
        mock_manager.get_available_categories.return_value = ["style_guide", "writing_guidelines"]
        mock_manager.get_ingested_categories.return_value = ["style_guide"]
        mock_manager_class.return_value = mock_manager
        
        llm_config = {"model": "gemini-1.5-flash"}
        initialize_doc_agent_manager(llm_config)
        
        # Ingest
        ingest_result = ingest_knowledge_base(context_variables={})
        assert hasattr(ingest_result, 'values')
        assert ingest_result.values == "Ingested all"
        assert ingest_result.context_variables["last_ingestion_status"] == "Ingested all"
        
        # List
        list_result = list_knowledge_base_categories(context_variables={})
        assert hasattr(list_result, 'values')
        assert "style_guide" in list_result.values
        assert "✓ Ingested" in list_result.values
        assert "○ Not ingested" in list_result.values
        assert list_result.context_variables["kb_available_categories"] == ["style_guide", "writing_guidelines"]
        assert list_result.context_variables["kb_ingested_categories"] == ["style_guide"]
    
    @patch('professional_writing_team.tools.rag_tools.DocAgentManager')
    def test_query_with_context_injection(self, mock_manager_class):
        """Test that RAG results can be used for context injection."""
        mock_manager = Mock()
        mock_manager.query.return_value = "Style guide: Use professional tone"
        mock_manager_class.return_value = mock_manager
        
        llm_config = {"model": "gemini-1.5-flash"}
        initialize_doc_agent_manager(llm_config)
        
        # Query for style guide
        result = query_knowledge_base("What tone should I use?", "style_guide", {})
        
        # Verify SwarmResult and context injection
        assert hasattr(result, 'values')
        assert hasattr(result, 'context_variables')
        assert "professional tone" in result.values
        assert result.values  # Should have content for context injection
        assert result.context_variables["last_rag_result"] == "Style guide: Use professional tone"
    
    @patch('professional_writing_team.tools.rag_tools.DocAgentManager')
    def test_multiple_category_queries(self, mock_manager_class):
        """Test querying multiple categories."""
        mock_manager = Mock()
        
        def query_side_effect(query, category=None):
            if category == "style_guide":
                return "Style guide result"
            elif category == "writing_guidelines":
                return "Writing guidelines result"
            else:
                return "All categories result"
        
        mock_manager.query.side_effect = query_side_effect
        mock_manager_class.return_value = mock_manager
        
        llm_config = {"model": "gemini-1.5-flash"}
        initialize_doc_agent_manager(llm_config)
        
        # Query different categories
        result1 = query_knowledge_base("test", "style_guide", {})
        result2 = query_knowledge_base("test", "writing_guidelines", {})
        result3 = query_knowledge_base("test", None, {})
        
        # Verify SwarmResult values
        assert result1.values == "Style guide result"
        assert result2.values == "Writing guidelines result"
        assert result3.values == "All categories result"
        # Verify context tracking
        assert result1.context_variables["last_rag_category"] == "style_guide"
        assert result2.context_variables["last_rag_category"] == "writing_guidelines"
    
    @patch('professional_writing_team.tools.rag_tools.DocAgentManager')
    def test_rag_error_handling(self, mock_manager_class):
        """Test RAG error handling."""
        mock_manager = Mock()
        mock_manager.query.side_effect = Exception("RAG error")
        mock_manager_class.return_value = mock_manager
        
        llm_config = {"model": "gemini-1.5-flash"}
        initialize_doc_agent_manager(llm_config)
        
        result = query_knowledge_base("test query", None, {})
        
        # Verify error is wrapped in SwarmResult
        assert hasattr(result, 'values')
        assert "Error querying knowledge base" in result.values


class TestRAGWithAgents:
    """Test RAG integration with agents."""
    
    @patch('professional_writing_team.tools.rag_tools.DocAgentManager')
    def test_writer_agent_rag_query(self, mock_manager_class):
        """Test Writer agent querying RAG for writing guidelines."""
        mock_manager = Mock()
        mock_manager.query.return_value = "Use clear, concise language"
        mock_manager_class.return_value = mock_manager
        
        llm_config = {"model": "gemini-1.5-flash"}
        initialize_doc_agent_manager(llm_config)
        
        # Simulate Writer agent querying for guidelines
        result = query_knowledge_base(
            "What are the best practices for writing?",
            "writing_guidelines",
            {}
        )
        
        # Verify SwarmResult
        assert hasattr(result, 'values')
        assert "clear, concise" in result.values
        assert result.context_variables["last_rag_category"] == "writing_guidelines"
    
    @patch('professional_writing_team.tools.rag_tools.DocAgentManager')
    def test_critic_agent_rag_query(self, mock_manager_class):
        """Test Critic agent querying RAG for quality standards."""
        mock_manager = Mock()
        mock_manager.query.return_value = "Check for clarity, coherence, and tone"
        mock_manager_class.return_value = mock_manager
        
        llm_config = {"model": "gemini-1.5-flash"}
        initialize_doc_agent_manager(llm_config)
        
        # Simulate Critic agent querying for standards
        result = query_knowledge_base(
            "What should I check in the review?",
            "writing_guidelines",
            {}
        )
        
        # Verify SwarmResult
        assert hasattr(result, 'values')
        assert "clarity" in result.values
        assert "coherence" in result.values
        assert result.context_variables["last_rag_result"] == "Check for clarity, coherence, and tone"
    
    @patch('professional_writing_team.tools.rag_tools.DocAgentManager')
    def test_qa_agent_rag_query(self, mock_manager_class):
        """Test QA agent querying RAG for QA checklist."""
        mock_manager = Mock()
        mock_manager.query.return_value = "Check grammar, spelling, formatting"
        mock_manager_class.return_value = mock_manager
        
        llm_config = {"model": "gemini-1.5-flash"}
        initialize_doc_agent_manager(llm_config)
        
        # Simulate QA agent querying for checklist
        result = query_knowledge_base(
            "What should I check in QA?",
            "writing_guidelines",
            {}
        )
        
        # Verify SwarmResult
        assert hasattr(result, 'values')
        assert "grammar" in result.values
        assert "spelling" in result.values
        assert result.context_variables["last_rag_query"] == "What should I check in QA?"
