# 🚀 Migration Guide: From Group Chat to Swarm Orchestration

## 🎯 Overview

This guide helps developers understand the differences between AG2's Group Chat and Swarm Orchestration patterns. The Professional Writing Team MVP uses **Swarm Orchestration** exclusively.

---

## 📋 Migration Matrix

| **Feature/Pattern** | **Group Chat** | **Swarm Orchestration** | **Implementation Status** |
|-------------------|----------------|-----------------------|-----------------------|
| **Agent Definition** | `system_message` parameter | `update_agent_state_before_reply` with `UpdateSystemMessage` | ✅ **MIGRATED** |
| **Tool Registration** | `functions=[...]` on agent | `functions=[...]` on agent + `register_hand_off` for dynamic routing | ✅ **MIGRATED** |
| **Tool Return Type** | `ReplyResult(message, target=...)` | `SwarmResult(values=..., context_variables=...)` | ✅ **MIGRATED** |
| **Orchestration** | `initiate_group_chat` with `AutoPattern` | `initiate_swarm_chat` with agents list | ✅ **MIGRATED** |
| **Context Management** | Minimal | Shared `context_variables` dict (native) | ✅ **MIGRATED** |
| **State Persistence** | Handled externally | Automatic via context_variables persistence | ✅ **MIGRATED** |
| **Workflow Iteration** | Manual or sequential | Automatic SwarmOrchestrator | ✅ **MIGRATED** |

---

## 🔄 Example Migrations

### 1. Agent Definition Migration

**Before (Group Chat):**
```python
agent = ConversableAgent(
    name="writer",
    system_message="You are a writer...",
    llm_config=llm_config,
    functions=[save_draft]
)
```

**After (Swarm Orchestration):**
```python
agent = ConversableAgent(
    name="writer",
    llm_config=llm_config,
    update_agent_state_before_reply=[
        UpdateSystemMessage(system_message_template)
    ],
    functions=[save_draft]
)
```

### 2. Tool Function Migration

**Before (Group Chat):**
```python
def save_draft(draft: str) -> ReplyResult:
    return ReplyResult(message="Draft saved")
```

**After (Swarm Orchestration):**
```python
def save_draft(draft: str, context_variables: dict) -> SwarmResult:
    context_variables["iteration_count"] += 1
    return SwarmResult(
        values="Draft saved successfully",
        context_variables=context_variables
    )
```

### 3. Orchestration Migration

**Before (Group Chat):**
```python
pattern = AutoPattern(
    initial_agent=triage_agent,
    agents=[triage_agent, tech_agent, general_agent],
    user_agent=user
)

result, context, last_agent = initiate_group_chat(
    pattern=pattern,
    messages="Starting conversation...",
    max_rounds=5
)
```

**After (Swarm Orchestration):**
```python
result = initiate_swarm_chat(
    initial_agent=assistant,
    agents=[assistant, writer, critic, qa],
    context_variables=context,
    messages="Starting conversation...",
    max_rounds=40,
    after_work=AfterWorkOption.TERMINATE
)
result.context_variables = result.context_variables if hasattr(result, 'context_variables') else context
```

---

## 🎯 Best Practices for Swarm Orchestration

1. **Always pass context_variables to tools**:
   ```python
   def my_tool(param: str, context_variables: dict) -> SwarmResult:
       # ALWAYS include context_variables parameter
       return SwarmResult(
           values=result,
           context_variables=context_variables
       )
   ```

2. **Use UpdateSystemMessage for dynamic content injection**:
   ```python
   agent = ConversableAgent(
       update_agent_state_before_reply=[
           UpdateSystemMessage(template_with_placeholders)
       ]
   )
   ```

3. **Register handoffs for dynamic routing**:
   ```python
   register_hand_off(
       agent=agent,
       hand_to=[
           OnCondition(target=next_agent, condition="..."),
           OnContextCondition(target=next_agent, condition="..."),
       ]
   )
   ```

4. **Return SwarmResult from all tools**:
   ```python
   return SwarmResult(values=message, context_variables=context_variables)
   ```

---

## 🚀 Quick Reference Cheat Sheet

| Pattern | Swarm Orchestration | Group Chat |
|--------|-------------------|----------|
| **Agent Creation** | `update_agent_state_before_reply=[UpdateSystemMessage(...)]` | `system_message="..."` |
| **Tool Registration** | `functions=[tool1, tool2]` + `register_hand_off()` | `functions=[tool1, tool2]` |
| **Tool Return** | `SwarmResult(values=..., context_variables=...)` | `ReplyResult(message=..., target=...)` |
| **Orchestration** | `initiate_swarm_chat(agents=[...]` | `initiate_group_chat(AutoPattern(...)` |
| **Context Access** | `agent.get_context("key", default)` | Shared via context_variables dict |

---

## 🔍 Code Migration Checklist

- [ ] Remove all `system_message` parameters from agent definitions
- [ ] Add `update_agent_state_before_reply=[UpdateSystemMessage]` to all agents
- [ ] Ensure all tools accept `context_variables: dict` parameter
- [ ] Replace all `ReplyResult` returns with `SwarmResult(values=..., context_variables=...)`
- [ ] Register handoffs using `register_hand_off` for dynamic routing
- [ ] Replace `initiate_group_chat` with `initiate_swarm_chat`
- [] Manually include context_variables in tool calls in test code

---

## 📚 Resources

- [swarm-enchance.md](swarm-enhance.md) - Complete Swarm documentation
- [handoff.md](handoff.md) - Handoff mechanisms
- [tools-groupchat.md](tools-groupchat.md) - Tools interface documentation
- [Professional Writing Team MVP](./professional_writing_team/) - Working implementation