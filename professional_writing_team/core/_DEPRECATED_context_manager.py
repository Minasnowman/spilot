"""
Context Variables management for Professional Writing Team MVP.
Provides a wrapper for managing workflow state and context.
"""

import json
from datetime import datetime
from typing import Dict, Any, List, Optional
from pathlib import Path


class ContextVariables:
    """
    Wrapper for managing workflow context variables.
    Provides type-safe access and updates to workflow state.
    """
    
    def __init__(self, initial_data: Optional[Dict[str, Any]] = None):
        """
        Initialize context variables.
        
        Args:
            initial_data: Optional initial data dictionary
        """
        self._data: Dict[str, Any] = self._get_default_schema()
        
        if initial_data:
            self._data.update(initial_data)
    
    @staticmethod
    def _get_default_schema() -> Dict[str, Any]:
        """
        Get default context schema.
        
        Returns:
            Dict with default context structure
        """
        return {
            # Brief Information
            "brief": {
                "topic": "",
                "target_audience": "",
                "tone": "",
                "length": 0,
                "requirements": []
            },
            
            # Workflow State
            "current_status": "initializing",
            "iteration_count": 0,
            "current_draft": "",
            
            # Feedback History
            "feedback_history": [],
            
            # QA Reports
            "qa_reports": [],
            
            # Metadata
            "session_start": datetime.now().isoformat(),
            "total_time_elapsed": 0.0,
            "final_status": ""
        }
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        Get value from context.
        
        Args:
            key: Key to retrieve
            default: Default value if key not found
            
        Returns:
            Value associated with key or default
        """
        return self._data.get(key, default)
    
    def set(self, key: str, value: Any) -> None:
        """
        Set value in context.
        
        Args:
            key: Key to set
            value: Value to set
        """
        self._data[key] = value
    
    def update(self, updates: Dict[str, Any]) -> None:
        """
        Update multiple values in context.
        
        Args:
            updates: Dictionary of updates to apply
        """
        self._data.update(updates)
    
    def increment_iteration(self) -> int:
        """
        Increment iteration counter.
        
        Returns:
            New iteration count
        """
        self._data["iteration_count"] += 1
        return self._data["iteration_count"]
    
    def add_feedback(self, feedback: Dict[str, Any]) -> None:
        """
        Add feedback to history.
        
        Args:
            feedback: Feedback dictionary to add
        """
        feedback_entry = {
            "iteration": self._data["iteration_count"],
            "critic_feedback": feedback,
            "timestamp": datetime.now().isoformat()
        }
        self._data["feedback_history"].append(feedback_entry)
    
    def add_qa_report(self, qa_report: Dict[str, Any]) -> None:
        """
        Add QA report to history.
        
        Args:
            qa_report: QA report dictionary to add
        """
        report_entry = {
            "iteration": self._data["iteration_count"],
            **qa_report,
            "timestamp": datetime.now().isoformat()
        }
        self._data["qa_reports"].append(report_entry)
    
    def get_latest_feedback(self) -> Optional[Dict[str, Any]]:
        """
        Get the most recent feedback.
        
        Returns:
            Latest feedback dictionary or None
        """
        feedback_history = self._data.get("feedback_history", [])
        if feedback_history:
            return feedback_history[-1]["critic_feedback"]
        return None
    
    def get_latest_qa_report(self) -> Optional[Dict[str, Any]]:
        """
        Get the most recent QA report.
        
        Returns:
            Latest QA report dictionary or None
        """
        qa_reports = self._data.get("qa_reports", [])
        if qa_reports:
            return qa_reports[-1]
        return None
    
    def validate(self) -> bool:
        """
        Validate context structure.
        
        Returns:
            bool: True if valid, False otherwise
        
        Raises:
            ValueError: If validation fails
        """
        required_keys = [
            "brief", "current_status", "iteration_count",
            "current_draft", "feedback_history", "qa_reports"
        ]
        
        for key in required_keys:
            if key not in self._data:
                raise ValueError(f"Missing required context key: {key}")
        
        # Validate types
        if not isinstance(self._data["brief"], dict):
            raise ValueError("Brief must be a dictionary")
        
        if not isinstance(self._data["iteration_count"], int):
            raise ValueError("Iteration count must be an integer")
        
        if not isinstance(self._data["feedback_history"], list):
            raise ValueError("Feedback history must be a list")
        
        if not isinstance(self._data["qa_reports"], list):
            raise ValueError("QA reports must be a list")
        
        return True
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Convert context to dictionary.
        
        Returns:
            Dictionary representation of context
        """
        return self._data.copy()
    
    def save(self, filepath: Path) -> None:
        """
        Save context to JSON file.
        
        Args:
            filepath: Path to save file
        """
        filepath.parent.mkdir(parents=True, exist_ok=True)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(self._data, f, indent=2, ensure_ascii=False)
    
    @classmethod
    def load(cls, filepath: Path) -> 'ContextVariables':
        """
        Load context from JSON file.
        
        Args:
            filepath: Path to load file
            
        Returns:
            ContextVariables instance
        """
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        return cls(initial_data=data)
    
    def __getitem__(self, key: str) -> Any:
        """Allow dictionary-style access."""
        return self._data[key]
    
    def __setitem__(self, key: str, value: Any) -> None:
        """Allow dictionary-style assignment."""
        self._data[key] = value
    
    def __contains__(self, key: str) -> bool:
        """Allow 'in' operator."""
        return key in self._data
    
    def __str__(self) -> str:
        """String representation."""
        return (
            f"ContextVariables(status='{self._data['current_status']}', "
            f"iteration={self._data['iteration_count']})"
        )
