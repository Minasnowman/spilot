"""
CriticFeedback data model for Professional Writing Team MVP.
"""

from dataclasses import dataclass, field, asdict
from typing import List, Dict, Any


@dataclass
class CriticFeedback:
    """
    Data model for critic feedback on content drafts.
    
    Attributes:
        strengths: List of strengths identified in the draft
        weaknesses: List of weaknesses identified in the draft
        suggestions: List of improvement suggestions
        severity: Feedback severity level ("major", "minor", "approved")
    """
    strengths: List[str] = field(default_factory=list)
    weaknesses: List[str] = field(default_factory=list)
    suggestions: List[str] = field(default_factory=list)
    severity: str = "minor"
    
    def validate(self) -> bool:
        """
        Validate the feedback data.
        
        Returns:
            bool: True if valid, False otherwise
        
        Raises:
            ValueError: If validation fails with specific error message
        """
        valid_severities = ["major", "minor", "approved"]
        if self.severity not in valid_severities:
            raise ValueError(
                f"Severity must be one of {valid_severities}, got '{self.severity}'"
            )
        
        # At least one field should have content
        if not any([self.strengths, self.weaknesses, self.suggestions]):
            raise ValueError(
                "Feedback must contain at least one of: strengths, weaknesses, or suggestions"
            )
        
        return True
    
    def is_major(self) -> bool:
        """Check if feedback indicates major issues."""
        return self.severity == "major"
    
    def is_approved(self) -> bool:
        """Check if feedback indicates approval."""
        return self.severity == "approved"
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Convert feedback to dictionary.
        
        Returns:
            Dict containing feedback data
        """
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'CriticFeedback':
        """
        Create CriticFeedback from dictionary.
        
        Args:
            data: Dictionary containing feedback data
            
        Returns:
            CriticFeedback instance
        """
        return cls(
            strengths=data.get("strengths", []),
            weaknesses=data.get("weaknesses", []),
            suggestions=data.get("suggestions", []),
            severity=data.get("severity", "minor")
        )
    
    def __str__(self) -> str:
        """String representation of the feedback."""
        return (
            f"CriticFeedback(severity='{self.severity}', "
            f"strengths={len(self.strengths)}, "
            f"weaknesses={len(self.weaknesses)}, "
            f"suggestions={len(self.suggestions)})"
        )
