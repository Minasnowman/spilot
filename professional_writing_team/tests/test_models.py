"""
Unit tests for data models (WritingBrief, CriticFeedback, QAReport, QAIssue).
"""

import pytest
from professional_writing_team.models.brief import WritingBrief
from professional_writing_team.models.feedback import CriticFeedback
from professional_writing_team.models.qa_report import QAReport, QAIssue


class TestWritingBrief:
    """Test cases for WritingBrief model."""
    
    def test_valid_brief_creation(self):
        """Test creating a valid WritingBrief."""
        brief = WritingBrief(
            topic="AI in Healthcare",
            target_audience="Healthcare professionals",
            tone="professional",
            length=1000,
            requirements=["Include statistics", "Cite sources"]
        )
        assert brief.topic == "AI in Healthcare"
        assert brief.target_audience == "Healthcare professionals"
        assert brief.tone == "professional"
        assert brief.length == 1000
        assert len(brief.requirements) == 2
    
    def test_brief_validation_success(self):
        """Test successful validation of a valid brief."""
        brief = WritingBrief(
            topic="Test Topic",
            target_audience="General audience",
            tone="casual",
            length=500
        )
        assert brief.validate() is True
    
    def test_brief_empty_topic(self):
        """Test validation fails with empty topic."""
        brief = WritingBrief(
            topic="",
            target_audience="General audience",
            tone="casual",
            length=500
        )
        with pytest.raises(ValueError, match="Topic cannot be empty"):
            brief.validate()
    
    def test_brief_empty_audience(self):
        """Test validation fails with empty target audience."""
        brief = WritingBrief(
            topic="Test Topic",
            target_audience="",
            tone="casual",
            length=500
        )
        with pytest.raises(ValueError, match="Target audience cannot be empty"):
            brief.validate()
    
    def test_brief_empty_tone(self):
        """Test validation fails with empty tone."""
        brief = WritingBrief(
            topic="Test Topic",
            target_audience="General audience",
            tone="",
            length=500
        )
        with pytest.raises(ValueError, match="Tone cannot be empty"):
            brief.validate()
    
    def test_brief_zero_length(self):
        """Test validation fails with zero length."""
        brief = WritingBrief(
            topic="Test Topic",
            target_audience="General audience",
            tone="casual",
            length=0
        )
        with pytest.raises(ValueError, match="Length must be greater than 0"):
            brief.validate()
    
    def test_brief_negative_length(self):
        """Test validation fails with negative length."""
        brief = WritingBrief(
            topic="Test Topic",
            target_audience="General audience",
            tone="casual",
            length=-100
        )
        with pytest.raises(ValueError, match="Length must be greater than 0"):
            brief.validate()
    
    def test_brief_excessive_length(self):
        """Test validation fails with length exceeding 10000."""
        brief = WritingBrief(
            topic="Test Topic",
            target_audience="General audience",
            tone="casual",
            length=15000
        )
        with pytest.raises(ValueError, match="Length cannot exceed 10000 words"):
            brief.validate()
    
    def test_brief_to_dict(self):
        """Test converting brief to dictionary."""
        brief = WritingBrief(
            topic="Test Topic",
            target_audience="General audience",
            tone="casual",
            length=500,
            requirements=["Req1", "Req2"]
        )
        brief_dict = brief.to_dict()
        assert brief_dict["topic"] == "Test Topic"
        assert brief_dict["target_audience"] == "General audience"
        assert brief_dict["tone"] == "casual"
        assert brief_dict["length"] == 500
        assert brief_dict["requirements"] == ["Req1", "Req2"]
    
    def test_brief_from_dict(self):
        """Test creating brief from dictionary."""
        data = {
            "topic": "Test Topic",
            "target_audience": "General audience",
            "tone": "casual",
            "length": 500,
            "requirements": ["Req1", "Req2"]
        }
        brief = WritingBrief.from_dict(data)
        assert brief.topic == "Test Topic"
        assert brief.target_audience == "General audience"
        assert brief.tone == "casual"
        assert brief.length == 500
        assert brief.requirements == ["Req1", "Req2"]
    
    def test_brief_from_dict_with_defaults(self):
        """Test creating brief from dictionary with missing fields."""
        data = {
            "topic": "Test Topic",
            "target_audience": "General audience",
            "tone": "casual"
        }
        brief = WritingBrief.from_dict(data)
        assert brief.length == 0
        assert brief.requirements == []
    
    def test_brief_str_representation(self):
        """Test string representation of brief."""
        brief = WritingBrief(
            topic="Test Topic",
            target_audience="General audience",
            tone="casual",
            length=500
        )
        str_repr = str(brief)
        assert "Test Topic" in str_repr
        assert "General audience" in str_repr
        assert "casual" in str_repr
        assert "500" in str_repr


class TestCriticFeedback:
    """Test cases for CriticFeedback model."""
    
    def test_valid_feedback_creation(self):
        """Test creating valid CriticFeedback."""
        feedback = CriticFeedback(
            strengths=["Clear structure", "Good examples"],
            weaknesses=["Too verbose"],
            suggestions=["Reduce word count"],
            severity="minor"
        )
        assert len(feedback.strengths) == 2
        assert len(feedback.weaknesses) == 1
        assert len(feedback.suggestions) == 1
        assert feedback.severity == "minor"
    
    def test_feedback_validation_success(self):
        """Test successful validation of valid feedback."""
        feedback = CriticFeedback(
            strengths=["Good content"],
            severity="approved"
        )
        assert feedback.validate() is True
    
    def test_feedback_invalid_severity(self):
        """Test validation fails with invalid severity."""
        feedback = CriticFeedback(
            strengths=["Good content"],
            severity="invalid"
        )
        with pytest.raises(ValueError, match="Severity must be one of"):
            feedback.validate()
    
    def test_feedback_empty_content(self):
        """Test validation fails when all fields are empty."""
        feedback = CriticFeedback(severity="minor")
        with pytest.raises(ValueError, match="must contain at least one"):
            feedback.validate()
    
    def test_feedback_is_major(self):
        """Test is_major method."""
        feedback_major = CriticFeedback(
            weaknesses=["Major issues"],
            severity="major"
        )
        feedback_minor = CriticFeedback(
            weaknesses=["Minor issues"],
            severity="minor"
        )
        assert feedback_major.is_major() is True
        assert feedback_minor.is_major() is False
    
    def test_feedback_is_approved(self):
        """Test is_approved method."""
        feedback_approved = CriticFeedback(
            strengths=["Excellent"],
            severity="approved"
        )
        feedback_minor = CriticFeedback(
            weaknesses=["Minor issues"],
            severity="minor"
        )
        assert feedback_approved.is_approved() is True
        assert feedback_minor.is_approved() is False
    
    def test_feedback_to_dict(self):
        """Test converting feedback to dictionary."""
        feedback = CriticFeedback(
            strengths=["Good"],
            weaknesses=["Bad"],
            suggestions=["Improve"],
            severity="minor"
        )
        feedback_dict = feedback.to_dict()
        assert feedback_dict["strengths"] == ["Good"]
        assert feedback_dict["weaknesses"] == ["Bad"]
        assert feedback_dict["suggestions"] == ["Improve"]
        assert feedback_dict["severity"] == "minor"
    
    def test_feedback_from_dict(self):
        """Test creating feedback from dictionary."""
        data = {
            "strengths": ["Good"],
            "weaknesses": ["Bad"],
            "suggestions": ["Improve"],
            "severity": "major"
        }
        feedback = CriticFeedback.from_dict(data)
        assert feedback.strengths == ["Good"]
        assert feedback.weaknesses == ["Bad"]
        assert feedback.suggestions == ["Improve"]
        assert feedback.severity == "major"
    
    def test_feedback_from_dict_with_defaults(self):
        """Test creating feedback from dictionary with missing fields."""
        data = {"severity": "approved"}
        feedback = CriticFeedback.from_dict(data)
        assert feedback.strengths == []
        assert feedback.weaknesses == []
        assert feedback.suggestions == []
        assert feedback.severity == "approved"
    
    def test_feedback_str_representation(self):
        """Test string representation of feedback."""
        feedback = CriticFeedback(
            strengths=["A", "B"],
            weaknesses=["C"],
            suggestions=["D", "E", "F"],
            severity="minor"
        )
        str_repr = str(feedback)
        assert "minor" in str_repr
        assert "2" in str_repr  # 2 strengths
        assert "1" in str_repr  # 1 weakness
        assert "3" in str_repr  # 3 suggestions


class TestQAIssue:
    """Test cases for QAIssue model."""
    
    def test_valid_issue_creation(self):
        """Test creating a valid QAIssue."""
        issue = QAIssue(
            type="grammar",
            severity="critical",
            description="Subject-verb agreement error"
        )
        assert issue.type == "grammar"
        assert issue.severity == "critical"
        assert issue.description == "Subject-verb agreement error"
    
    def test_issue_validation_success(self):
        """Test successful validation of valid issue."""
        issue = QAIssue(
            type="spelling",
            severity="minor",
            description="Typo in paragraph 3"
        )
        assert issue.validate() is True
    
    def test_issue_invalid_type(self):
        """Test validation fails with invalid type."""
        issue = QAIssue(
            type="invalid_type",
            severity="minor",
            description="Test"
        )
        with pytest.raises(ValueError, match="Issue type must be one of"):
            issue.validate()
    
    def test_issue_invalid_severity(self):
        """Test validation fails with invalid severity."""
        issue = QAIssue(
            type="grammar",
            severity="invalid",
            description="Test"
        )
        with pytest.raises(ValueError, match="Severity must be one of"):
            issue.validate()
    
    def test_issue_empty_description(self):
        """Test validation fails with empty description."""
        issue = QAIssue(
            type="grammar",
            severity="minor",
            description=""
        )
        with pytest.raises(ValueError, match="Description cannot be empty"):
            issue.validate()
    
    def test_issue_is_critical(self):
        """Test is_critical method."""
        critical_issue = QAIssue(
            type="grammar",
            severity="critical",
            description="Test"
        )
        minor_issue = QAIssue(
            type="grammar",
            severity="minor",
            description="Test"
        )
        assert critical_issue.is_critical() is True
        assert minor_issue.is_critical() is False
    
    def test_issue_to_dict(self):
        """Test converting issue to dictionary."""
        issue = QAIssue(
            type="formatting",
            severity="minor",
            description="Inconsistent spacing"
        )
        issue_dict = issue.to_dict()
        assert issue_dict["type"] == "formatting"
        assert issue_dict["severity"] == "minor"
        assert issue_dict["description"] == "Inconsistent spacing"
    
    def test_issue_from_dict(self):
        """Test creating issue from dictionary."""
        data = {
            "type": "consistency",
            "severity": "critical",
            "description": "Tone inconsistency"
        }
        issue = QAIssue.from_dict(data)
        assert issue.type == "consistency"
        assert issue.severity == "critical"
        assert issue.description == "Tone inconsistency"


class TestQAReport:
    """Test cases for QAReport model."""
    
    def test_valid_report_creation(self):
        """Test creating a valid QAReport."""
        issues = [
            QAIssue(type="grammar", severity="minor", description="Test 1"),
            QAIssue(type="spelling", severity="minor", description="Test 2")
        ]
        report = QAReport(issues=issues, status="needs_fix")
        assert len(report.issues) == 2
        assert report.status == "needs_fix"
    
    def test_report_validation_success(self):
        """Test successful validation of valid report."""
        issues = [
            QAIssue(type="grammar", severity="minor", description="Test")
        ]
        report = QAReport(issues=issues, status="needs_fix")
        assert report.validate() is True
    
    def test_report_approved_with_no_issues(self):
        """Test approved report with no issues."""
        report = QAReport(issues=[], status="approved")
        assert report.validate() is True
    
    def test_report_invalid_status(self):
        """Test validation fails with invalid status."""
        report = QAReport(status="invalid")
        with pytest.raises(ValueError, match="Status must be one of"):
            report.validate()
    
    def test_report_approved_with_issues(self):
        """Test validation fails when approved but has issues."""
        issues = [
            QAIssue(type="grammar", severity="minor", description="Test")
        ]
        report = QAReport(issues=issues, status="approved")
        with pytest.raises(ValueError, match="cannot be 'approved' if issues exist"):
            report.validate()
    
    def test_report_critical_issues_not_rejected(self):
        """Test validation fails when critical issues exist but not rejected."""
        issues = [
            QAIssue(type="grammar", severity="critical", description="Test")
        ]
        report = QAReport(issues=issues, status="needs_fix")
        with pytest.raises(ValueError, match="must be 'rejected' if critical issues"):
            report.validate()
    
    def test_report_has_critical_issues(self):
        """Test has_critical_issues method."""
        critical_report = QAReport(
            issues=[
                QAIssue(type="grammar", severity="critical", description="Test")
            ],
            status="rejected"
        )
        minor_report = QAReport(
            issues=[
                QAIssue(type="grammar", severity="minor", description="Test")
            ],
            status="needs_fix"
        )
        assert critical_report.has_critical_issues() is True
        assert minor_report.has_critical_issues() is False
    
    def test_report_is_approved(self):
        """Test is_approved method."""
        approved_report = QAReport(status="approved")
        rejected_report = QAReport(
            issues=[
                QAIssue(type="grammar", severity="critical", description="Test")
            ],
            status="rejected"
        )
        assert approved_report.is_approved() is True
        assert rejected_report.is_approved() is False
    
    def test_report_get_issues_by_type(self):
        """Test get_issues_by_type method."""
        issues = [
            QAIssue(type="grammar", severity="minor", description="Test 1"),
            QAIssue(type="spelling", severity="minor", description="Test 2"),
            QAIssue(type="grammar", severity="minor", description="Test 3")
        ]
        report = QAReport(issues=issues, status="needs_fix")
        grammar_issues = report.get_issues_by_type("grammar")
        assert len(grammar_issues) == 2
        assert all(issue.type == "grammar" for issue in grammar_issues)
    
    def test_report_get_critical_issues(self):
        """Test get_critical_issues method."""
        issues = [
            QAIssue(type="grammar", severity="critical", description="Test 1"),
            QAIssue(type="spelling", severity="minor", description="Test 2"),
            QAIssue(type="formatting", severity="critical", description="Test 3")
        ]
        report = QAReport(issues=issues, status="rejected")
        critical_issues = report.get_critical_issues()
        assert len(critical_issues) == 2
        assert all(issue.is_critical() for issue in critical_issues)
    
    def test_report_to_dict(self):
        """Test converting report to dictionary."""
        issues = [
            QAIssue(type="grammar", severity="minor", description="Test")
        ]
        report = QAReport(issues=issues, status="needs_fix")
        report_dict = report.to_dict()
        assert report_dict["status"] == "needs_fix"
        assert len(report_dict["issues"]) == 1
        assert report_dict["issues"][0]["type"] == "grammar"
    
    def test_report_from_dict(self):
        """Test creating report from dictionary."""
        data = {
            "issues": [
                {"type": "grammar", "severity": "minor", "description": "Test 1"},
                {"type": "spelling", "severity": "critical", "description": "Test 2"}
            ],
            "status": "rejected"
        }
        report = QAReport.from_dict(data)
        assert len(report.issues) == 2
        assert report.status == "rejected"
        assert report.issues[0].type == "grammar"
        assert report.issues[1].severity == "critical"
    
    def test_report_from_dict_with_defaults(self):
        """Test creating report from dictionary with missing fields."""
        data = {}
        report = QAReport.from_dict(data)
        assert report.issues == []
        assert report.status == "approved"
    
    def test_report_str_representation(self):
        """Test string representation of report."""
        issues = [
            QAIssue(type="grammar", severity="critical", description="Test 1"),
            QAIssue(type="spelling", severity="minor", description="Test 2")
        ]
        report = QAReport(issues=issues, status="rejected")
        str_repr = str(report)
        assert "rejected" in str_repr
        assert "2" in str_repr  # total issues
        assert "1" in str_repr  # critical count
