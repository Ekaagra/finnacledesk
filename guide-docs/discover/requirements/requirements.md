# Requirements: Module 3b - Guard and Agent

## Goal
Add a guard that blocks questions about other employees' data before any AI call, and an agent loop that calls the AI model and tools up to 4 times, then returns an answer with the steps that happened.

## Functional requirements

### FR1: Guard blocks other employees' IDs
The guard checks the message text for staff IDs. A staff ID is the letter E (upper or lower case) followed by exactly 3 or 4 digits, as a whole word (for example E012, e012, E0123, e0123). If the message contains a staff ID other than the asker's own, the guard returns a refusal with title "Only your own claims" and reason "You can only see your own expense claims. Other employees' claims are private." The refusal does not name the ID that was found.

**Test:** `guard.refusal_for("Show me E012's claims", "E017")` returns a dict with those title and reason. `guard.refusal_for("Show me E017's claims", "E017")` and `guard.refusal_for("What is my meal limit?", "E017")` return None.

### FR2: Agent runs a model-tool loop up to 4 AI calls
The agent is a LangGraph StateGraph with two steps (nodes): a model step that calls Gemini, and a tool step that calls the requested MCP tools. The model step increments the AI call counter each time it runs. After the model step, a routing edge checks: if the model asked for tools AND fewer than 4 AI calls have been made, route to the tool step; otherwise end. After the tool step, the edge always routes back to the model step.

**Test:** A fake model that asks for tools 100 times makes at most 4 AI calls before the agent stops. The agent's returned `ai_calls` is 4 or fewer.

### FR3: Agent returns reply, steps, counters and tool results
The agent returns a dict with:
- `reply`: the model's final text, or "" if it stopped at the limit without a text answer
- `steps`: a list of dicts describing what happened, in order (each AI call and each tool call)
- `ai_calls`: how many times the model was called
- `input_tokens`, `output_tokens`, `total_tokens`: summed across all AI calls
- `tool_results`: a list of `{"name": tool name, "data": result}` for each tool that ran

**Test:** After one message that calls a tool once, the result has `reply` with text, `steps` with kinds `["ai", "tool", "ai"]`, `ai_calls == 2`, token counts that add up, and `tool_results` with one entry for `get_my_expense_claims`.

### FR4: Steps are in the order they happened
Each step in the returned list appears in the order it was executed: AI call, then tool calls for that turn, then the next AI call, and so on.

**Test:** The kinds in `steps` after one tool call are `["ai", "tool", "ai"]`, not `["ai", "ai", "tool"]`.

## Guardrails (enforced in code)

### GR1: Refused messages never reach the AI model
When the guard refuses a message, `handler.py` returns immediately. The agent is not called, so the model and tools are never invoked. This prevents any information about another employee from reaching the AI or being logged in a trace.

**Enforced by:** `handler.py` line 72 checks the guard's result and returns before line 76 calls the agent.

**Test:** A message "Show me E012's claims" from E017 returns a refusal response. The fake model's call counter stays at 0, and the response's steps list has only one entry with `kind == "refusal"`.

### GR2: Agent stops after at most 4 AI calls
The routing edge after the model step checks the AI call counter. If it has reached 4, the edge ends the graph, even if the model asked for more tools. This prevents a confused or stuck model from spending money or time in an endless loop.

**Enforced by:** The routing edge's conditional: `if state["ai_calls"] < MAX_AI_CALLS and tool_calls_requested: route to tools; else: END`.

**Test:** A fake model that never stops asking for tools causes at most 4 AI calls. The returned `ai_calls` is at most 4.

## How each requirement will be tested

- **Unit tests** in `tests/test_module3b.py` (locked, cannot change): test the guard's pattern matching, the agent's loop with a fake model, the step order, token counting, and the 4-call limit.
- **Integration test** through the chat page's route: two messages in a row, each opening its own MCP connection, to confirm the agent works in the real server environment.
- **Manual smoke tests** with `ask.py`: check that a handbook question cites a rule, an expense question mentions the right claim ID, and a question about another employee's claims is refused with no AI or tool call in its steps.
- **Code quality check** with `uv run check.py`: confirms no hardcoded keys, correct Python style, and that the pinned library versions are used.
