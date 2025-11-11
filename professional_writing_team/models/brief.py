"""
WritingBrief data model for Professional Writing Team MVP.
"""

from dataclasses import dataclass, field, asdict
from typing import List, Dict, Any


@dataclass
class WritingBrief:
    """
    Data model for writing brief that defines content requirements.
    
    Attributes:
        topic: Main topic or subject of the content
        target_audience: Intended audience for the content
        tone: Desired tone (e.g., "professional", "casual", "technical")
        length: Target word count
        requirements: List of specific requirements or guidelines
    """
    topic: str
    target_audience: str
    tone: str
    length: int
    requirements: List[str] = field(default_factory=list)
    
    def validate(self) -> bool:
        """
        Validate the brief data.
        
        Returns:
            bool: True if valid, False otherwise
        
        Raises:
            ValueError: If validation fails with specific error message
        """
        if not self.topic or not self.topic.strip():
            raise ValueError("Topic cannot be empty")
        
        if not self.target_audience or not self.target_audience.strip():
            raise ValueError("Target audience cannot be empty")
        
        if not self.tone or not self.tone.strip():
            raise ValueError("Tone cannot be empty")
        
        if self.length <= 0:
            raise ValueError("Length must be greater than 0")
        
        if self.length > 10000:
            raise ValueError("Length cannot exceed 10000 words")
        
        return True
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Convert brief to dictionary.
        
        Returns:
            Dict containing brief data
        """
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'WritingBrief':
        """
        Create WritingBrief from dictionary.
        
        Args:
            data: Dictionary containing brief data
            
        Returns:
            WritingBrief instance
        """
        return cls(
            topic=data.get("topic", ""),
            target_audience=data.get("target_audience", ""),
            tone=data.get("tone", ""),
            length=data.get("length", 0),
            requirements=data.get("requirements", [])
        )
    
    def __str__(self) -> str:
        """String representation of the brief."""
        return (
            f"WritingBrief(topic='{self.topic}', "
            f"audience='{self.target_audience}', "
            f"tone='{self.tone}', "
            f"length={self.length} words)"
        )
