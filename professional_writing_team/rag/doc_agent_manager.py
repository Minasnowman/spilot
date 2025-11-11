"""
DocAgent Manager for Professional Writing Team MVP.
Manages multiple DocAgents for different knowledge base categories.
"""

import os
from pathlib import Path
from typing import Dict, Optional, List
from autogen.agents.experimental import DocAgent


class DocAgentManager:
    """
    Manages DocAgents for different knowledge base categories.
    Each category has its own DocAgent with a separate collection.
    """
    
    def __init__(self, llm_config: dict, knowledge_base_path: str = "knowledge_base"):
        """
        Initialize DocAgent Manager.
        
        Args:
            llm_config: LLM configuration for DocAgents
            knowledge_base_path: Path to knowledge base directory
        """
        self.llm_config = llm_config
        self.knowledge_base_path = Path(knowledge_base_path)
        self.doc_agents: Dict[str, DocAgent] = {}
        self.ingested_categories: set = set()
        
        # Initialize DocAgents for each category
        self._initialize_doc_agents()
    
    def _initialize_doc_agents(self) -> None:
        """Initialize DocAgents for each knowledge base category."""
        categories = ["style_guide", "writing_guidelines", "previous_writings"]
        
        for category in categories:
            self.doc_agents[category] = DocAgent(
                name=f"{category}_doc_agent",
                llm_config=self.llm_config,
                collection_name=f"writing_team_{category}"
            )
    
    def ingest_category(self, category: str) -> str:
        """
        Ingest all documents from a specific category.
        
        Args:
            category: Category name (style_guide, writing_guidelines, previous_writings)
            
        Returns:
            str: Ingestion result message
        """
        if category not in self.doc_agents:
            return f"Error: Unknown category '{category}'. Available: {list(self.doc_agents.keys())}"
        
        if category in self.ingested_categories:
            return f"Category '{category}' already ingested. Skipping."
        
        category_path = self.knowledge_base_path / category
        
        if not category_path.exists():
            return f"Error: Category path '{category_path}' does not exist"
        
        # Get all markdown files in the category
        md_files = list(category_path.glob("*.md"))
        
        if not md_files:
            return f"Warning: No markdown files found in '{category}'"
        
        # Ingest each file
        doc_agent = self.doc_agents[category]
        ingestion_messages = []
        
        for md_file in md_files:
            try:
                message = f"Please ingest the document at {md_file.absolute()}"
                result = doc_agent.run(message=message, max_turns=1)
                result.process()
                ingestion_messages.append(f"✓ Ingested: {md_file.name}")
            except Exception as e:
                ingestion_messages.append(f"✗ Failed to ingest {md_file.name}: {str(e)}")
        
        self.ingested_categories.add(category)
        
        return f"Category '{category}' ingestion complete:\n" + "\n".join(ingestion_messages)
    
    def ingest_all_categories(self) -> str:
        """
        Ingest all documents from all categories.
        
        Returns:
            str: Combined ingestion results
        """
        results = []
        for category in self.doc_agents.keys():
            result = self.ingest_category(category)
            results.append(result)
        
        return "\n\n".join(results)
    
    def query(self, query: str, category: Optional[str] = None) -> str:
        """
        Query the knowledge base.
        
        Args:
            query: Query string
            category: Optional category to search in. If None, searches all categories.
            
        Returns:
            str: Query results
        """
        if category:
            # Query specific category
            if category not in self.doc_agents:
                return f"Error: Unknown category '{category}'"
            
            if category not in self.ingested_categories:
                # Auto-ingest if not already done
                ingest_result = self.ingest_category(category)
                if "Error" in ingest_result:
                    return ingest_result
            
            doc_agent = self.doc_agents[category]
            try:
                result = doc_agent.run(message=query, max_turns=1)
                return result.process()
            except Exception as e:
                return f"Error querying {category}: {str(e)}"
        
        else:
            # Query all categories and combine results
            all_results = []
            for cat in self.doc_agents.keys():
                if cat not in self.ingested_categories:
                    self.ingest_category(cat)
                
                doc_agent = self.doc_agents[cat]
                try:
                    result = doc_agent.run(message=query, max_turns=1)
                    processed_result = result.process()
                    if processed_result and "no information" not in processed_result.lower():
                        all_results.append(f"[From {cat}]\n{processed_result}")
                except Exception as e:
                    all_results.append(f"[Error in {cat}]: {str(e)}")
            
            if not all_results:
                return "No relevant information found in knowledge base."
            
            return "\n\n".join(all_results)
    
    def get_available_categories(self) -> List[str]:
        """Get list of available categories."""
        return list(self.doc_agents.keys())
    
    def get_ingested_categories(self) -> List[str]:
        """Get list of categories that have been ingested."""
        return list(self.ingested_categories)
    
    def clear_category(self, category: str) -> str:
        """
        Clear ingestion status for a category (for re-ingestion).
        
        Args:
            category: Category to clear
            
        Returns:
            str: Result message
        """
        if category in self.ingested_categories:
            self.ingested_categories.remove(category)
            return f"Category '{category}' cleared. You can re-ingest it now."
        return f"Category '{category}' was not ingested."
