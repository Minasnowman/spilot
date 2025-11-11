"""
QA (Quality Assurance) tools for Professional Writing Team MVP.
"""

import time
from typing import Annotated, List, Dict
from autogen.agentchat.group import ReplyResult, ContextVariables
from ..models.qa_report import QAIssue, QAReport
from ..core.error_handlers import handle_tool_errors
from ..core.logger import get_logger
from ..core.progress_tracker import get_tracker


@handle_tool_errors("final_check")
def final_check(
    issues: Annotated[List[Dict[str, str]], "List of issues found (each with type, severity, description)"],
    status: Annotated[str, "QA status: rejected, needs_fix, or approved"],
    context_variables: ContextVariables
) -> ReplyResult:
    """
    Save QA report to context and determine workflow completion.
    
    This tool is used by the QA agent to perform final quality checks.
    It validates issues, saves the QA report, and determines if the workflow
    should terminate (approved) or continue (issues found).
    
    Args:
        issues: List of issue dictionaries with type, severity, and description
        status: Overall QA status ("rejected", "needs_fix", "approved")
        context_variables: Current workflow context
        
    Returns:
        ReplyResult: Result with message and updated context
    """
    start_time = time.time()
    tracker = get_tracker()
    
    # Validate status
    valid_statuses = ["rejected", "needs_fix", "approved"]
    if status not in valid_statuses:
        tracker.track_tool_execution(
            agent_name="qa",
            tool_name="final_check",
            success=False,
            error=f"Invalid status: {status}"
        )
        return ReplyResult(
            message=f"Error: Status must be one of {valid_statuses}, got '{status}'",
            context_variables=context_variables
        )
    
    # Create QA issue objects
    qa_issues = []
    try:
        for issue_data in issues:
            issue = QAIssue(
                type=issue_data.get("type", "other"),
                severity=issue_data.get("severity", "minor"),
                description=issue_data.get("description", "")
            )
            issue.validate()
            qa_issues.append(issue)
    except (ValueError, KeyError) as e:
        tracker.track_tool_execution(
            agent_name="qa",
            tool_name="final_check",
            success=False,
            error=str(e)
        )
        return ReplyResult(
            message=f"Error: Invalid issue data - {str(e)}",
            context_variables=context_variables
        )
    
    # Create QA report
    try:
        qa_report = QAReport(issues=qa_issues, status=status)
        qa_report.validate()
    except ValueError as e:
        tracker.track_tool_execution(
            agent_name="qa",
            tool_name="final_check",
            success=False,
            error=str(e)
        )
        return ReplyResult(
            message=f"Error: Invalid QA report - {str(e)}",
            context_variables=context_variables
        )
    
    # Save QA report to context
    if "qa_reports" not in context_variables:
        context_variables["qa_reports"] = []
    
    qa_report_entry = {
        "iteration": context_variables.get("iteration_count", 0),
        "issues": [issue.to_dict() for issue in qa_issues],
        "status": status,
        "timestamp": __import__('datetime').datetime.now().isoformat()
    }
    context_variables["qa_reports"].append(qa_report_entry)
    
    # Update workflow status
    context_variables["current_status"] = f"qa_{status}"
    context_variables["qa_completed"] = True
    
    # Prepare response based on status
    critical_issues = qa_report.get_critical_issues()
    
    if status == "approved":
        context_variables["final_status"] = "completed"
        message = f"""QA Check Complete - APPROVED ✓

Total issues found: {len(qa_issues)}
Critical issues: {len(critical_issues)}

The content has passed all quality checks and is ready for publication."""
    
    elif status == "rejected":
        message = f"""QA Check Complete - REJECTED ✗

Total issues found: {len(qa_issues)}
Critical issues: {len(critical_issues)}

The content has critical issues and must be revised."""
    
    else:  # needs_fix
        message = f"""QA Check Complete - NEEDS FIX ⚠

Total issues found: {len(qa_issues)}
Critical issues: {len(critical_issues)}

The content has minor issues that should be addressed."""
    
    # Track tool execution
    duration_ms = (time.time() - start_time) * 1000
    tracker.track_tool_execution(
        agent_name="qa",
        tool_name="final_check",
        success=True,
        duration_ms=duration_ms
    )
    
    return ReplyResult(
        message=message,
        context_variables=context_variables
    )
