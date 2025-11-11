# Deprecated Files Notice

## Files Deprecated

The following files have been deprecated and should NOT be used:

1. `_DEPRECATED_context_manager.py` (formerly `context_manager.py`)
2. `_DEPRECATED_hooks.py` (formerly `hooks.py`)

## Reason for Deprecation

These files implement patterns that are **NOT part of the AG2 Swarm Pattern** as documented in the official AG2 documentation (`swarm-enchance.md`).

### Incorrect Patterns Identified:

1. **Custom ContextVariables Class** (`_DEPRECATED_context_manager.py`)
   - Created a custom wrapper class for context variables
   - **Swarm Pattern uses plain `dict`**, not custom classes
   - This adds unnecessary complexity and doesn't follow documentation

2. **Custom Context Injection Hooks** (`_DEPRECATED_hooks.py`)
   - Implemented custom functions: `inject_context_to_system_message`, `register_context_injection_hook`
   - **These functions do NOT exist in AG2 Swarm documentation**
   - Swarm Pattern uses direct `UpdateSystemMessage(template)` without custom wrappers

## Correct Pattern (Swarm)

### Context Variables
```python
# CORRECT - Plain dict
context_variables = {
    "topic": "AI in Healthcare",
    "iteration_count": 0,
    "has_draft": False,
}

# Used directly in initiate_swarm_chat
chat_result = initiate_swarm_chat(
    initial_agent=agent,
    agents=[...],
    context_variables=context_variables,  # Plain dict
    messages="...",
)
```

### System Message Updates
```python
# CORRECT - Direct UpdateSystemMessage
agent = ConversableAgent(
    name="agent_name",
    llm_config=llm_config,
    functions=[...],
    update_agent_state_before_reply=[
        UpdateSystemMessage(system_message_template)  # Direct, no custom wrappers
    ],
)
```

## Current Implementation Status

✅ **Correct implementations:**
- `orchestration/workflow.py` - Uses plain `dict` for context
- `agents/*.py` - Now fixed to use correct pattern (no duplicate system_message)
- `tools/*.py` - Returns `SwarmResult` with plain `dict` context
- `orchestration/handoffs.py` - Uses correct handoff patterns

❌ **These deprecated files are NOT used anywhere in the codebase**

## References

- Official AG2 Swarm Documentation: `swarm-enchance.md`
- Swarm Example: Lines 232-401 in `swarm-enchance.md`
- Context Variables in Swarm: Plain `dict` (line 78, 396)
- UpdateSystemMessage: Lines 234-236, 271-273

## Date Deprecated

November 10, 2025

## Action Required

**DO NOT import or use these files.** They have been kept for reference only and marked with `_DEPRECATED_` prefix to prevent accidental usage.
