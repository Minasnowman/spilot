"""
RAG tools for querying knowledge base using DocAgent.
"""

from typing import Annotated, Optional
from autogen.agentchat.group import ReplyResult, ContextVariables
from ..rag.doc_agent_manager import DocAgentManager


# Global DocAgent manager instance (will be initialized when needed)
_doc_agent_manager: Optional[DocAgentManager] = None


def initialize_doc_agent_manager(llm_config: dict, knowledge_base_path: str = "professional_writing_team/knowledge_base") -> None:
    """
    Initialize the global DocAgent manager.
    
    Args:
        llm_config: LLM configuration
        knowledge_base_path: Path to knowledge base directory
    """
    global _doc_agent_manager
    _doc_agent_manager = DocAgentManager(llm_config, knowledge_base_path)


def get_doc_agent_manager() -> DocAgentManager:
    """
    Get the global DocAgent manager instance.
    
    Returns:
        DocAgentManager instance
        
    Raises:
        RuntimeError: If manager not initialized
    """
    if _doc_agent_manager is None:
        raise RuntimeError(
            "DocAgent manager not initialized. "
            "Call initialize_doc_agent_manager() first."
        )
    return _doc_agent_manager


def query_knowledge_base(
    query: Annotated[str, "Query for knowledge base"],
    category: Annotated[Optional[str], "Category: style_guide, writing_guidelines, previous_writings, or None for all"] = None,
    context_variables: Annotated[ContextVariables, "Context variables for swarm orchestration"] = None
) -> ReplyResult:
    """
    Query RAG knowledge base for relevant information.
    
    This tool allows agents to search through the knowledge base for:
    - Style guides and tone guidelines
    - Writing best practices and content structure
    - Previous writing examples
    
    Args:
        query: The question or search query
        category: Optional category to search in. If None, searches all categories.
        context_variables: Context variables passed from swarm orchestration
        
    Returns:
        ReplyResult: Result containing query response and context variables
    """
    # context_variables is required by AG2 Swarm pattern; orchestrator will pass it in.
    try:
        manager = get_doc_agent_manager()
        result_str = manager.query(query, category)
        
        # Store RAG result in context for potential use by other agents
        updated_context = context_variables.copy()
        updated_context["last_rag_query"] = query
        updated_context["last_rag_result"] = result_str
        if category:
            updated_context["last_rag_category"] = category
        
        return ReplyResult(
            message=result_str,
            context_variables=updated_context
        )
    except RuntimeError as e:
        error_msg = f"Error: {str(e)}"
        return ReplyResult(
            message=error_msg,
            context_variables=context_variables
        )
    except Exception as e:
        error_msg = f"Error querying knowledge base: {str(e)}"
        return ReplyResult(
            message=error_msg,
            context_variables=context_variables
        )


def ingest_knowledge_base(
    category: Annotated[Optional[str], "Category to ingest, or None for all"],
    context_variables: Annotated[ContextVariables, "Context variables for swarm orchestration"] = None
) -> ReplyResult:
    """
    Ingest documents into the knowledge base.
    
    This is typically called during initialization to load all documents.
    
    Args:
        category: Optional category to ingest. If None, ingests all categories.
        context_variables: Context variables passed from swarm orchestration
        
    Returns:
        ReplyResult: Result containing ingestion status and context variables
    """
    # context_variables is required by AG2 Swarm pattern; orchestrator will pass it in.
    try:
        manager = get_doc_agent_manager()
        
        if category:
            result_str = manager.ingest_category(category)
        else:
            result_str = manager.ingest_all_categories()
        
        # Update context with ingestion status
        updated_context = context_variables.copy()
        updated_context["last_ingestion_status"] = result_str
        
        return ReplyResult(
            message=result_str,
            context_variables=updated_context
        )
    except RuntimeError as e:
        error_msg = f"Error: {str(e)}"
        return ReplyResult(
            message=error_msg,
            context_variables=context_variables
        )
    except Exception as e:
        error_msg = f"Error ingesting knowledge base: {str(e)}"
        return ReplyResult(
            message=error_msg,
            context_variables=context_variables
        )


def list_knowledge_base_categories(
    context_variables: Annotated[ContextVariables, "Context variables for swarm orchestration"] = None
) -> ReplyResult:
    """
    List available knowledge base categories.
    
    Args:
        context_variables: Context variables passed from swarm orchestration
    
    Returns:
        ReplyResult: Result containing category list and context variables
    """
    # context_variables is required by AG2 Swarm pattern; orchestrator will pass it in.
    try:
        manager = get_doc_agent_manager()
        available = manager.get_available_categories()
        ingested = manager.get_ingested_categories()
        
        result = "Available Knowledge Base Categories:\n"
        for cat in available:
            status = "✓ Ingested" if cat in ingested else "○ Not ingested"
            result += f"  - {cat}: {status}\n"
        
        # Store categories info in context
        updated_context = context_variables.copy()
        updated_context["kb_available_categories"] = list(available)
        updated_context["kb_ingested_categories"] = list(ingested)
        
        return ReplyResult(
            message=result,
            context_variables=updated_context
        )
    except RuntimeError as e:
        error_msg = f"Error: {str(e)}"
        return ReplyResult(
            message=error_msg,
            context_variables=context_variables
        )
    except Exception as e:
        error_msg = f"Error listing categories: {str(e)}"
        return ReplyResult(
            message=error_msg,
            context_variables=context_variables
        )
