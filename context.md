# Context Variables

Context Variables provide shared memory for your agents, allowing them to maintain state across a conversation and make decisions based on that shared information.  
If tools are the specialized capabilities agents can use, context variables are their collective knowledge base.

---

## Introduction to Context Variables

Context Variables are a structured way to store and share information between agents in a group chat.  
They act as a persistent memory that:

- Maintains state throughout the entire conversation  
- Is accessible to all agents in the group  
- Can be read and updated by any agent or tool  
- Stores data in a key-value format  

---

## The Hospital ER Analogy

Imagine a hospital emergency room:

- The triage nurse records the patient’s symptoms and medical history  
- The patient moves to a specialist — their chart follows them  
- Specialists add their own observations and results  
- Everyone shares one source of truth about the patient  

In this analogy:

| Concept | Real-World Equivalent |
|----------|------------------------|
| Context Variables | Patient chart |
| Agent | Medical professional |
| Updating Context | Adding notes to the chart |
| Accessing Context | Reading previous notes |

---

## The `ContextVariables` Class

Context variables in **AG2** are implemented through the `ContextVariables` class, which provides a dictionary-like interface to store and retrieve values.

```python
from autogen.agentchat.group import ContextVariables

# Create context variables
context = ContextVariables(data={
    "user_name": "Alex",
    "issue_count": 0,
    "previous_issues": []
})
````

---

## Core Functionality

### Creating and Initializing Context Variables

```python
from autogen.agentchat.group import ContextVariables
from autogen.agentchat.group.patterns import AutoPattern

# Initialize context variables
context = ContextVariables(data={
    "user_name": "Alex",
    "issue_count": 0,
    "previous_issues": []
})

# Create pattern with the context variables
pattern = AutoPattern(
    initial_agent=triage_agent,
    agents=[triage_agent, tech_agent, general_agent],
    user_agent=user,
    context_variables=context,
    group_manager_args={"llm_config": llm_config}
)
```

---

### Reading and Writing Context Values

```python
# Reading values
user_name = context.get("user_name")              # "Alex"
non_existent = context.get("non_existent", "default")  # "default"

# Writing values
context.set("issue_count", 1)
context.update({"last_login": "2023-05-01", "premium": True})
```

---

### Dictionary-like Interface

```python
# Dictionary-like operations
user_name = context["user_name"]
context["issue_count"] = 2
del context["temporary_value"]

if "premium" in context:
    print("Premium user")

# Iterate over keys and values
for key, value in context:
    print(f"{key}: {value}")
```

---

## Persistence Across Agent Transitions

Context Variables persist across agent transitions.
They maintain shared state between agents.

Example:

```python
def route_to_tech_support(issue: str, context_variables: ContextVariables) -> ReplyResult:
    """Route an issue to technical support."""
    context_variables["current_issue"] = issue
    context_variables["issue_count"] += 1
    context_variables["previous_issues"].append(issue)

    return ReplyResult(
        message="Routing to technical support...",
        target=AgentTarget(tech_agent),
        context_variables=context_variables
    )
```

---

## How Agents Access Context Variables

> ⚠️ **Context Variables are NOT Automatically Visible to LLMs**

They are separate from prompts and must be explicitly accessed.

### Why This Design?

* **Token efficiency** – avoids injecting large data into every prompt
* **Clean prompts** – prevents unexpected context pollution
* **Explicit control** – you decide what’s visible
* **Security** – sensitive data stays private

---

## Three Access Methods

### 1. Through Tools with Context Parameters

```python
def check_user_history(
    query: str,
    context_variables: ContextVariables
) -> str:
    """Check user's previous issues and provide personalized help."""
    user_name = context_variables.get("user_name", "User")
    issue_count = context_variables.get("issue_count", 0)

    if issue_count > 3:
        return f"I see you've had {issue_count} issues today, {user_name}. Let me escalate this."
    else:
        return f"Let me help you with this issue, {user_name}."
```

---

### 2. Using System Message Templates

```python
from autogen import UpdateSystemMessage

agent = ConversableAgent(
    name="support_agent",
    system_message="You are a helpful support agent.",
    update_agent_state_before_reply=[
        UpdateSystemMessage(
            "You are helping {user_name} (Premium: {is_premium}). "
            "They have reported {issue_count} issues in this session."
        )
    ]
)
```

---

### 3. Creating Context Summary Tools

```python
def get_session_summary(context_variables: ContextVariables) -> str:
    """Get a summary of the current support session."""
    summary = f"""
    Session Summary:
    - User: {context_variables.get('user_name', 'Unknown')}
    - Session Duration: {calculate_duration(context_variables.get('session_start'))}
    - Issues Reported: {context_variables.get('issue_count', 0)}
    - Current Status: {context_variables.get('status', 'Active')}
    - Last Action: {context_variables.get('last_action', 'None')}
    """
    return summary
```

---

## Best Practices

| Use Case               | Recommended Method |
| ---------------------- | ------------------ |
| Dynamic operations     | Tools              |
| Persistent awareness   | System Messages    |
| Complex state tracking | Summaries          |
| Conditional routing    | Handoffs           |

**Tips:**

* Keep templates concise
* Document your context structure
* Use summaries for large context data

---

## Context Variables in Handoffs

Handoffs use context to control conversation flow automatically.

### Context-Based Handoffs (OnContextCondition)

```python
from autogen.agentchat.group import (
    OnContextCondition, ExpressionContextCondition,
    StringContextCondition, AgentTarget, ContextExpression
)

# Simple condition
agent.handoffs.add_context_condition(
    OnContextCondition(
        target=AgentTarget(order_mgmt_agent),
        condition=StringContextCondition(variable_name="logged_in")
    )
)

# Complex expression
agent.handoffs.add_context_condition(
    OnContextCondition(
        target=AgentTarget(advanced_support),
        condition=ExpressionContextCondition(
            ContextExpression("${issue_count} >= 3 and ${is_premium} == True")
        )
    )
)
```

These are evaluated **without any LLM involvement**.

---

### LLM-Based Handoffs with Context (OnCondition)

```python
from autogen.agentchat.group import OnCondition, ContextStrLLMCondition, ContextStr

agent.handoffs.add_llm_condition(
    OnCondition(
        target=AgentTarget(tech_support),
        condition=ContextStrLLMCondition(
            ContextStr("Transfer to tech support if user mentions issues. "
                      "Current user: {user_name}, Issue count: {issue_count}")
        )
    )
)
```

AG2 substitutes real context values into the prompt (e.g., `Current user: John, Issue count: 3`).

---

### Conditional Availability

```python
OnCondition(
    target=AgentTarget(auth_agent),
    condition=StringLLMCondition("Transfer to authentication if user needs to log in"),
    available=StringAvailableCondition(context_variable="requires_login")
)
```

---

## How It All Works Together

* Context conditions (`OnContextCondition`) run first
* LLM conditions (`OnCondition`) use real substituted values
* Availability filters restrict routes dynamically
* Context stays separate from history

---

## Extending the Triage Example with Context Variables

Here’s how to enhance the **triage system** with context tracking and personalized support.

```python
from typing import Annotated
from datetime import datetime
from autogen import ConversableAgent, LLMConfig, UpdateSystemMessage
from autogen.agentchat import initiate_group_chat
from autogen.agentchat.group.patterns import AutoPattern
from autogen.agentchat.group import ReplyResult, AgentNameTarget, ContextVariables
from dotenv import load_dotenv
import os
load_dotenv()

# Initialize context
support_context = ContextVariables(data={
    "session_start": datetime.now().isoformat(),
    "query_history": [],
    "solutions_provided": [],
    "query_count": 0,
    "solution_count": 0
})
```

(→ Full code continues as in your example.)

---

## Example Output

When executed, you’ll see logs showing how context variables evolve during the workflow.

> 💡 **Tip:** Search for
> `context_variables.to_dict()=`
> in the output to observe state changes.

---

## Key Takeaways

**Understanding Context Variables in AG2**

* Context variables are separate from chat history
* Accessed via Tools, System Messages, or Handoffs
* Enable adaptive, context-aware multi-agent interactions

---

## Next Steps

In the next section, you’ll explore **Handoffs and Transitions**, where you’ll learn:

* How agents explicitly transfer control
* How context drives dynamic routing
* How to create conditional workflows
* How tools, context, and handoffs combine for orchestration

```

---


