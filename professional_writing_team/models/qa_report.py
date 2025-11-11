"""
QA Report data models for Professional Writing Team MVP.
"""

from dataclasses import dataclass, field, asdict
from typing import List, Dict, Any


@dataclass
class QAIssue:
    """
    Data model for a single QA issue.
    
    Attributes:
        type: Type of issue ("grammar", "spelling", "formatting", "consistency")
        severity: Issue severity ("critical", "minor")
        description: Detailed description of the issue
    """
    type: str
    severity: str
    description: str
    
    def validate(self) -> bool:
        """
        Validate the QA issue data.
        
        Returns:
            bool: True if valid, False otherwise
        
        Raises:
            ValueError: If validation fails with specific error message
        """
        valid_types = ["grammar", "spelling", "formatting", "consistency", "other"]
        if self.type not in valid_types:
            raise ValueError(
                f"Issue type must be one of {valid_types}, got '{self.type}'"
            )
        
        valid_severities = ["critical", "minor"]
        if self.severity not in valid_severities:
            raise ValueError(
                f"Severity must be one of {valid_severities}, got '{self.severity}'"
            )
        
        if not self.description or not self.description.strip():
            raise ValueError("Description cannot be empty")
        
        return True
    
    def is_critical(self) -> bool:
        """Check if issue is critical."""
        return self.severity == "critical"
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert issue to dictionary."""
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'QAIssue':
        """Create QAIssue from dictionary."""
        return cls(
            type=data.get("type", "other"),
            severity=data.get("severity", "minor"),
            description=data.get("description", "")
        )
    
    def __str__(self) -> str:
        """String representation of the issue."""
        return f"QAIssue({self.severity} {self.type}: {self.description[:50]}...)"


@dataclass
class QAReport:
    """
    Data model for QA report containing all issues found.
    
    Attributes:
        issues: List of QA issues found
        status: Overall QA status ("rejected", "needs_fix", "approved")
    """
    issues: List[QAIssue] = field(default_factory=list)
    status: str = "approved"
    
    def validate(self) -> bool:
        """
        Validate the QA report data.
        
        Returns:
            bool: True if valid, False otherwise
        
        Raises:
            ValueError: If validation fails with specific error message
        """
        valid_statuses = ["rejected", "needs_fix", "approved"]
        if self.status not in valid_statuses:
            raise ValueError(
                f"Status must be one of {valid_statuses}, got '{self.status}'"
            )
        
        # Validate all issues
        for issue in self.issues:
            issue.validate()
        
        # Status should match issues
        if self.status == "approved" and self.issues:
            raise ValueError("Status cannot be 'approved' if issues exist")
        
        critical_issues = [i for i in self.issues if i.is_critical()]
        if self.status != "rejected" and critical_issues:
            raise ValueError("Status must be 'rejected' if critical issues exist")
        
        return True
    
    def has_critical_issues(self) -> bool:
        """Check if report contains critical issues."""
        return any(issue.is_critical() for issue in self.issues)
    
    def is_approved(self) -> bool:
        """Check if report indicates approval."""
        return self.status == "approved"
    
    def get_issues_by_type(self, issue_type: str) -> List[QAIssue]:
        """Get all issues of a specific type."""
        return [issue for issue in self.issues if issue.type == issue_type]
    
    def get_critical_issues(self) -> List[QAIssue]:
        """Get all critical issues."""
        return [issue for issue in self.issues if issue.is_critical()]
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Convert report to dictionary.
        
        Returns:
            Dict containing report data
        """
        return {
            "issues": [issue.to_dict() for issue in self.issues],
            "status": self.status
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'QAReport':
        """
        Create QAReport from dictionary.
        
        Args:
            data: Dictionary containing report data
            
        Returns:
            QAReport instance
        """
        issues_data = data.get("issues", [])
        issues = [QAIssue.from_dict(issue_data) for issue_data in issues_data]
        
        return cls(
            issues=issues,
            status=data.get("status", "approved")
        )
    
    def __str__(self) -> str:
        """String representation of the report."""
        critical_count = len(self.get_critical_issues())
        return (
            f"QAReport(status='{self.status}', "
            f"total_issues={len(self.issues)}, "
            f"critical={critical_count})"
        )
