# Design Document

## Overview

Professional Writing Team MVP adalah sistem multi-agent berbasis AG2 (AutoGen) yang mensimulasikan workflow tim penulis profesional. Sistem ini menggunakan 4 specialized agents (Assistant, Writer, Critic, QA) yang berkolaborasi melalui **AG2 Swarm Orchestration** dengan explicit handoffs dan shared context untuk menghasilkan konten berkualitas tinggi.

### Key Design Principles

1. **Swarm Orchestration**: Menggunakan `initiate_swarm_chat` dengan conditional handoffs untuk flexible dan powerful workflow control
2. **Shared Context Management**: Context Variables sebagai single source of truth untuk workflow state
3. **RAG-Enhanced Knowledge**: Setiap agen memiliki akses ke shared knowledge base untuk consistency
4. **Context-Aware Agents**: System message injection via `UpdateSystemMessage` untuk real-time context awareness
5. **Multiple API Keys**: Setiap agen menggunakan Gemini API key berbeda untuk load distribution
6. **Conditional Handoffs**: Menggunakan `OnCondition`, `OnContextCondition`, dan `AfterWork` untuk smart agent transitions

## Architecture

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         User Interface                           │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                    DefaultPattern Orchestrator                   │
│  - Manages agent transitions                                     │
│  - Enforces handoff rules                                        │
│  - Maintains context flow                                        │
└────────────────────────────┬────────────────────────────────────┘
                             │
        ┌────────────────────┼────────────────────┐
        │                    │                    │
        ▼                    ▼                    ▼
┌──────────────┐    ┌──────────────┐    ┌──────────────┐
│  Assistant   │───▶│    Writer    │───▶│    Critic    │
│    Agent     │    │    Agent     │    │    Agent     │
│              │    │              │    │              │
│ Gemini Key 1 │    │ Gemini Key 2 │    │ Gemini Key 3 │
└──────┬───────┘    └──────┬───────┘    └──────┬───────┘
       │                   │                    │
       │                   │                    │
       └───────────────────┼────────────────────┘
                           │
                           ▼
                  ┌──────────────┐
                  │      QA      │
                  │    Agent     │
                  │              │
                  │ Gemini Key 4 │
                  └──────┬───────┘
                         │
        ┌────────────────┼────────────────┐
        │                │                │
        ▼                ▼                ▼
┌──────────────┐  ┌──────────────┐  ┌──────────────┐
│   Context    │  │     RAG      │  │    Tools     │
│  Variables   │  │  Knowledge   │  │   Library    │
│              │  │     Base     │  │              │
└──────────────┘  └──────────────┘  └──────────────┘
```

### Component Interaction Flow

```
User Brief
    │
    ▼
Assistant Agent (analyze & coordinate)
    │
    ├─▶ Context: Initialize workflow state
    ├─▶ RAG: Query style guide
    └─▶ Handoff: To Writer with instructions
         │
         ▼
Writer Agent (create draft)
    │
    ├─▶ Context: Read brief & feedback
    ├─▶ RAG: Query writing guidelines
    ├─▶ Tool: save_draft()
    └─▶ Handoff: To Assistant with draft
         │
         ▼
Assistant Agent (evaluate draft)
    │
    ├─▶ Context: Read draft
    └─▶ Handoff: To Critic for review
         │
         ▼
Critic Agent (provide feedback)
    │
    ├─▶ Context: Read draft
    ├─▶ RAG: Query quality standards
    ├─▶ Tool: provide_feedback()
    └─▶ Handoff: To Assistant with feedback
         │
         ▼
Assistant Agent (decide next step)
    │
    ├─▶ Context: Evaluate feedback severity
    ├─▶ Decision: Major issues? → Writer
    └─▶ Decision: Minor/OK? → QA
         │
         ▼
QA Agent (final check)
    │
    ├─▶ Context: Read draft
    ├─▶ Tool: final_check()
    ├─▶ Decision: Issues? → Assistant
    └─▶ Decision: Approved? → TERMINATE
         │
         ▼
Final Content + Metadata
```

## Components and Interfaces

### 1. Agent Definitions

#### Assistant Agent (Coordinator)

**Responsibilities:**
- Analyze writing brief
- Coordinate workflow between agents
- Evaluate feedback and decide next steps
- Manage iteration cycles

**Configuration:**
```python
assistant_agent = ConversableAgent(
    name="assistant",
    system_message="""You are a professional writing coordinator.
    
    Current Context:
    - Brief: {brief}
    - Iteration: {iteration_count}
    - Status: {current_status}
    
    Your responsibilities:
    1. Analyze brief and create writing strategy
    2. Coordinate workflow between Writer, Critic, and QA
    3. Evaluate feedback severity and decide next steps
    4. Ensure quality standards are met
    
    Use tools to coordinate workflow and make decisions.""",
    llm_config=assistant_gemini_config,
    functions=[coordinate_workflow, evaluate_feedback],
    update_agent_state_before_reply=[inject_context_to_system_message]
)
```

**Handoffs:**
- To Writer: When brief analyzed or revision needed
- To Critic: When draft ready for review
- To QA: When feedback is minor or approved
- Terminate: When QA approves final content

#### Writer Agent

**Responsibilities:**
- Create initial draft based on brief
- Revise draft based on feedback
- Maintain tone and style consistency

**Configuration:**
```python
writer_agent = ConversableAgent(
    name="writer",
    system_message="""You are a professional content writer.
    
    Current Context:
    - Brief: {brief}
    - Feedback: {latest_feedback}
    - Iteration: {iteration_count}
    
    Your responsibilities:
    1. Create engaging content that meets brief requirements
    2. Incorporate feedback from Critic
    3. Maintain consistent tone and style
    4. Save draft using save_draft tool
    
    Query RAG for style guide and writing guidelines.""",
    llm_config=writer_gemini_config,
    functions=[save_draft, query_knowledge_base],
    update_agent_state_before_reply=[inject_context_to_system_message]
)
```

**Handoffs:**
- To Assistant: After draft created or revised

#### Critic Agent

**Responsibilities:**
- Review draft for quality
- Provide structured feedback
- Evaluate against quality standards

**Configuration:**
```python
critic_agent = ConversableAgent(
    name="critic",
    system_message="""You are a professional content critic.
    
    Current Context:
    - Draft: {current_draft}
    - Iteration: {iteration_count}
    
    Your responsibilities:
    1. Review draft for clarity, coherence, tone, structure
    2. Provide structured feedback (strengths, weaknesses, suggestions)
    3. Categorize issues as major or minor
    4. Save feedback using provide_feedback tool
    
    Query RAG for quality standards and evaluation criteria.""",
    llm_config=critic_gemini_config,
    functions=[provide_feedback, query_knowledge_base],
    update_agent_state_before_reply=[inject_context_to_system_message]
)
```

**Handoffs:**
- To Assistant: After feedback provided

#### QA Agent

**Responsibilities:**
- Final quality check
- Grammar and spelling verification
- Formatting consistency check

**Configuration:**
```python
qa_agent = ConversableAgent(
    name="qa",
    system_message="""You are a quality assurance specialist.
    
    Current Context:
    - Draft: {current_draft}
    - Previous Feedback: {feedback_history}
    
    Your responsibilities:
    1. Comprehensive check: grammar, spelling, formatting
    2. Verify all feedback has been addressed
    3. Categorize issues as critical, minor, or none
    4. Save QA report using final_check tool
    
    Query RAG for QA checklist and standards.""",
    llm_config=qa_gemini_config,
    functions=[final_check, query_knowledge_base],
    update_agent_state_before_reply=[inject_context_to_system_message]
)
```

**Handoffs:**
- To Assistant: If issues found
- Terminate: If approved

### 2. Context Variables Schema

```python
context_schema = {
    # Brief Information
    "brief": {
        "topic": str,
        "target_audience": str,
        "tone": str,  # e.g., "professional", "casual", "technical"
        "length": int,  # word count
        "requirements": List[str]
    },
    
    # Workflow State
    "current_status": str,  # "drafting", "reviewing", "qa", "complete"
    "iteration_count": int,
    "current_draft": str,
    
    # Feedback History
    "feedback_history": List[{
        "iteration": int,
        "critic_feedback": {
            "strengths": List[str],
            "weaknesses": List[str],
            "suggestions": List[str],
            "severity": str  # "major", "minor", "approved"
        },
        "timestamp": str
    }],
    
    # QA Reports
    "qa_reports": List[{
        "iteration": int,
        "issues": List[{
            "type": str,  # "grammar", "spelling", "formatting"
            "severity": str,  # "critical", "minor"
            "description": str
        }],
        "status": str,  # "rejected", "needs_fix", "approved"
        "timestamp": str
    }],
    
    # Metadata
    "session_start": str,  # ISO timestamp
    "total_time_elapsed": float,  # seconds
    "final_status": str  # "completed", "failed", "cancelled"
}
```

### 3. Tools Library

**Note**: All tools now return `SwarmResult` for compatibility with swarm orchestration.

#### save_draft Tool

```python
def save_draft(
    draft: Annotated[str, "The draft content to save"],
    context_variables: dict
) -> SwarmResult:
    """Save draft to context and update workflow state."""
    context_variables["current_draft"] = draft
    context_variables["iteration_count"] += 1
    context_variables["current_status"] = "draft_ready"
    context_variables["has_draft"] = True
    
    return SwarmResult(
        values=f"Draft saved (iteration {context_variables['iteration_count']})",
        context_variables=context_variables
    )
```

#### provide_feedback Tool

```python
def provide_feedback(
    strengths: Annotated[List[str], "List of strengths in the draft"],
    weaknesses: Annotated[List[str], "List of weaknesses in the draft"],
    suggestions: Annotated[List[str], "List of improvement suggestions"],
    severity: Annotated[str, "Feedback severity: major, minor, or approved"],
    context_variables: dict
) -> SwarmResult:
    """Save feedback to context."""
    feedback = {
        "iteration": context_variables["iteration_count"],
        "critic_feedback": {
            "strengths": strengths,
            "weaknesses": weaknesses,
            "suggestions": suggestions,
            "severity": severity
        },
        "timestamp": datetime.now().isoformat()
    }
    
    context_variables["feedback_history"].append(feedback)
    context_variables["current_status"] = "feedback_ready"
    context_variables["has_feedback"] = True
    
    return SwarmResult(
        values=f"Feedback provided: {severity}",
        context_variables=context_variables
    )
```

#### final_check Tool

```python
def final_check(
    issues: Annotated[List[dict], "List of issues found"],
    status: Annotated[str, "QA status: rejected, needs_fix, or approved"],
    context_variables: dict
) -> SwarmResult:
    """Save QA report to context."""
    qa_report = {
        "iteration": context_variables["iteration_count"],
        "issues": issues,
        "status": status,
        "timestamp": datetime.now().isoformat()
    }
    
    context_variables["qa_reports"].append(qa_report)
    context_variables["current_status"] = f"qa_{status}"
    context_variables["qa_completed"] = True
    
    if status == "approved":
        context_variables["final_status"] = "completed"
    
    return SwarmResult(
        values=f"QA check complete: {status}",
        context_variables=context_variables
    )
```

#### query_knowledge_base Tool (RAG)

```python
def query_knowledge_base(
    query: Annotated[str, "Query for knowledge base"],
    category: Annotated[str, "Category: style_guide, writing_guidelines, or previous_writings"],
    context_variables: ContextVariables
) -> str:
    """Query RAG knowledge base for relevant information."""
    # RAG implementation using update_agent_state hook
    # This will inject relevant context into system message
    
    results = rag_engine.query(
        query=query,
        category=category,
        top_k=3
    )
    
    return f"Knowledge base results:\n{results}"
```

### 4. RAG Knowledge Base Structure

```
knowledge_base/
├── style_guide/
│   ├── tone_guidelines.md
│   ├── formatting_standards.md
│   └── brand_voice.md
├── writing_guidelines/
│   ├── content_structure.md
│   ├── best_practices.md
│   └── common_mistakes.md
└── previous_writings/
    ├── article_001.md
    ├── article_002.md
    └── ...
```

**RAG Implementation:**
```python
from autogen.agentchat.contrib.graph_rag import RAGCapability

# Initialize RAG capability
rag_capability = RAGCapability(
    knowledge_base_path="knowledge_base/",
    embedding_model="text-embedding-3-small",
    chunk_size=500,
    chunk_overlap=50
)

# Add to agents
rag_capability.add_to_agent(writer_agent)
rag_capability.add_to_agent(critic_agent)
rag_capability.add_to_agent(qa_agent)
```

### 5. Context Injection via UpdateSystemMessage

Using AG2's `UpdateSystemMessage` hook for dynamic context injection:

```python
from autogen import UpdateSystemMessage

# System message template with placeholders
system_message = """You are a professional writer.

Current Context:
- Topic: {topic}
- Iteration: {iteration_count}
- Latest Feedback: {latest_feedback}

Your task: Create engaging content..."""

# Create agent with UpdateSystemMessage hook
agent = ConversableAgent(
    name="writer",
    system_message=system_message,
    llm_config=llm_config,
    functions=[save_draft, query_knowledge_base],
    update_agent_state_before_reply=[
        UpdateSystemMessage(system_message)
    ],
)
```

The `UpdateSystemMessage` hook automatically injects context variables into the system message before each agent reply, ensuring agents always have current workflow state.

### 6. Swarm Handoff Configurations

Using AG2's swarm orchestration with conditional handoffs:

#### Handoff Types

1. **OnCondition**: LLM-based conditional handoff
```python
OnCondition(
    target=writer,
    condition="Start writing or request revision",
    available=ContextExpression("!(${has_draft}) || ${has_feedback}")
)
```

2. **OnContextCondition**: Automatic handoff based on context (no LLM)
```python
OnContextCondition(
    target=assistant,
    condition="has_draft"  # Auto handoff when has_draft is True
)
```

3. **AfterWork**: Fallback behavior
```python
AfterWork(AfterWorkOption.REVERT_TO_USER)
AfterWork(AfterWorkOption.TERMINATE)
```

#### Complete Handoff Configuration

```python
from autogen import (
    register_hand_off,
    OnCondition,
    OnContextCondition,
    AfterWork,
    AfterWorkOption,
    ContextExpression,
)

# Assistant Agent Handoffs
register_hand_off(
    agent=assistant,
    hand_to=[
        # To Writer: when no draft or has feedback
        OnCondition(
            target=writer,
            condition="Start writing or request revision",
            available=ContextExpression("!(${has_draft}) || ${has_feedback}"),
        ),
        # To Critic: when draft is ready
        OnCondition(
            target=critic,
            condition="Request review of the draft",
            available=lambda agent, messages: agent.get_context("has_draft", False),
        ),
        # To QA: when feedback is minor or approved
        OnCondition(
            target=qa,
            condition="Request QA check",
            available=is_feedback_minor_or_approved,
        ),
        # Fallback
        AfterWork(AfterWorkOption.REVERT_TO_USER),
    ],
)

# Writer Agent Handoffs
register_hand_off(
    agent=writer,
    hand_to=[
        # Auto handoff to Assistant after saving draft
        OnContextCondition(target=assistant, condition="has_draft"),
        AfterWork(AfterWorkOption.REVERT_TO_USER),
    ],
)

# Critic Agent Handoffs
register_hand_off(
    agent=critic,
    hand_to=[
        # Auto handoff to Assistant after providing feedback
        OnContextCondition(target=assistant, condition="has_feedback"),
        AfterWork(AfterWorkOption.REVERT_TO_USER),
    ],
)

# QA Agent Handoffs
register_hand_off(
    agent=qa,
    hand_to=[
        # Terminate if approved
        OnCondition(
            target=AfterWorkOption.TERMINATE,
            condition="QA approved, workflow complete",
            available=is_qa_approved,
        ),
        # To Assistant if issues found
        OnCondition(
            target=assistant,
            condition="QA found issues",
            available=is_qa_rejected_or_needs_fix,
        ),
        AfterWork(AfterWorkOption.REVERT_TO_USER),
    ],
)
```

#### Helper Functions for Handoffs

```python
def is_feedback_minor_or_approved(agent, messages) -> bool:
    """Check if latest feedback is minor or approved."""
    feedback_history = agent.get_context("feedback_history", [])
    if not feedback_history:
        return False
    latest = feedback_history[-1]
    severity = latest.get("critic_feedback", {}).get("severity", "")
    return severity in ["minor", "approved"]

def is_qa_approved(agent, messages) -> bool:
    """Check if QA status is approved."""
    qa_reports = agent.get_context("qa_reports", [])
    if not qa_reports:
        return False
    return qa_reports[-1].get("status") == "approved"
```

## Data Models

### Brief Model

```python
from dataclasses import dataclass
from typing import List

@dataclass
class WritingBrief:
    topic: str
    target_audience: str
    tone: str
    length: int  # word count
    requirements: List[str]
    
    def to_dict(self) -> dict:
        return {
            "topic": self.topic,
            "target_audience": self.target_audience,
            "tone": self.tone,
            "length": self.length,
            "requirements": self.requirements
        }
```

### Feedback Model

```python
@dataclass
class CriticFeedback:
    strengths: List[str]
    weaknesses: List[str]
    suggestions: List[str]
    severity: str  # "major", "minor", "approved"
    
    def to_dict(self) -> dict:
        return {
            "strengths": self.strengths,
            "weaknesses": self.weaknesses,
            "suggestions": self.suggestions,
            "severity": self.severity
        }
```

### QA Report Model

```python
@dataclass
class QAIssue:
    type: str  # "grammar", "spelling", "formatting"
    severity: str  # "critical", "minor"
    description: str

@dataclass
class QAReport:
    issues: List[QAIssue]
    status: str  # "rejected", "needs_fix", "approved"
    
    def to_dict(self) -> dict:
        return {
            "issues": [
                {
                    "type": issue.type,
                    "severity": issue.severity,
                    "description": issue.description
                }
                for issue in self.issues
            ],
            "status": self.status
        }
```

## Error Handling

### Error Categories

1. **LLM API Errors**
   - Rate limiting
   - Authentication failures
   - Timeout errors

2. **Tool Execution Errors**
   - Invalid parameters
   - Context update failures
   - File I/O errors

3. **Handoff Errors**
   - Invalid target agent
   - Condition evaluation failures
   - Circular handoff detection

### Error Handling Strategy

```python
class WorkflowError(Exception):
    """Base exception for workflow errors."""
    pass

class LLMAPIError(WorkflowError):
    """LLM API related errors."""
    pass

class ToolExecutionError(WorkflowError):
    """Tool execution errors."""
    pass

class HandoffError(WorkflowError):
    """Handoff related errors."""
    pass

# Error handler decorator
def handle_errors(max_retries=2, backoff_factor=2):
    def decorator(func):
        def wrapper(*args, **kwargs):
            for attempt in range(max_retries + 1):
                try:
                    return func(*args, **kwargs)
                except LLMAPIError as e:
                    if attempt < max_retries:
                        wait_time = backoff_factor ** attempt
                        logger.warning(f"LLM API error, retrying in {wait_time}s: {e}")
                        time.sleep(wait_time)
                    else:
                        logger.error(f"LLM API error after {max_retries} retries: {e}")
                        raise
                except ToolExecutionError as e:
                    logger.error(f"Tool execution error: {e}")
                    return ReplyResult(
                        message=f"Tool execution failed: {str(e)}",
                        context_variables=kwargs.get("context_variables")
                    )
                except HandoffError as e:
                    logger.error(f"Handoff error: {e}")
                    # Fallback to default behavior
                    return ReplyResult(
                        message=f"Handoff failed, using default: {str(e)}",
                        target=RevertToUserTarget()
                    )
        return wrapper
    return decorator
```

## Testing Strategy

### Unit Tests

1. **Agent Configuration Tests**
   - Verify agent initialization
   - Test system message templates
   - Validate tool attachments

2. **Tool Function Tests**
   - Test save_draft with various inputs
   - Test provide_feedback with different severities
   - Test final_check with different statuses
   - Test query_knowledge_base with various queries

3. **Context Management Tests**
   - Test context initialization
   - Test context updates
   - Test context persistence across handoffs

### Integration Tests

1. **Workflow Tests**
   - Test complete workflow: Brief → Draft → Review → QA → Final
   - Test iteration cycles with revisions
   - Test error recovery and fallback behaviors

2. **Handoff Tests**
   - Test explicit handoffs between agents
   - Test conditional handoffs based on context
   - Test termination conditions

3. **RAG Integration Tests**
   - Test knowledge base queries
   - Test context injection from RAG results
   - Test RAG performance with different query types

### End-to-End Tests

1. **Happy Path**
   - Brief → Draft (approved) → QA (approved) → Final

2. **Revision Path**
   - Brief → Draft → Review (major issues) → Revision → Review (approved) → QA → Final

3. **Multiple Iterations**
   - Brief → Draft → Review → Revision → Review → Revision → Review (approved) → QA → Final

## Performance Considerations

### Optimization Strategies

1. **API Key Load Distribution**
   - Each agent uses different Gemini API key
   - Prevents rate limiting on single key
   - Enables parallel processing where possible

2. **Context Size Management**
   - Limit feedback history to last 5 iterations
   - Summarize old feedback for context
   - Prune unnecessary context data

3. **RAG Query Optimization**
   - Cache frequently accessed knowledge base entries
   - Limit top_k results to 3-5 most relevant
   - Use semantic chunking for better retrieval

4. **LLM Call Optimization**
   - Use lighter models (gemini-2.0-flash-lite) for simple tasks
   - Use heavier models (gemini-1.5-pro) for complex reasoning
   - Implement response caching where appropriate

## Security Considerations

1. **API Key Management**
   - Store API keys in environment variables
   - Never commit keys to version control
   - Rotate keys periodically

2. **Content Validation**
   - Sanitize user inputs
   - Validate brief parameters
   - Prevent injection attacks

3. **Error Message Sanitization**
   - Don't expose internal system details in errors
   - Log sensitive information separately
   - Provide user-friendly error messages

## Deployment Considerations

### MVP Deployment

1. **Local Development**
   - Python 3.10+
   - AG2 with Gemini support
   - Local knowledge base storage

2. **Configuration**
   - Environment variables for API keys
   - Config file for agent parameters
   - Knowledge base path configuration

3. **Monitoring**
   - Log all agent interactions
   - Track iteration counts
   - Monitor API usage and costs

### Future Enhancements (Post-MVP)

1. **Web Interface**
   - React frontend for brief submission
   - Real-time workflow visualization
   - Draft preview and editing

2. **Persistent Storage**
   - Database for workflow history
   - Version control for drafts
   - Analytics dashboard

3. **Advanced Features**
   - Multi-language support
   - Custom agent personalities
   - A/B testing for different workflows
   - Integration with CMS platforms
