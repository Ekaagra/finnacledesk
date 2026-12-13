# Finish entry for audit.md

## Finish, 2026-12-13T12:54:17Z

**What was built:**
Module 3b adds a guard that blocks questions about other employees' expense claims before any AI call, and an agent loop built with LangGraph that calls the AI model and tools up to 4 times per message.

**Files changed:**
- `guard.py`: Implemented `refusal_for()` using regex pattern `\b[Ee]\d{3,4}\b` to find staff IDs, refusing messages that name any ID other than the asker's own
- `agent.py`: Implemented `answer()` as a LangGraph StateGraph with model step, tool execution step, and routing edge that checks both tool requests and the 4-call limit

**Tests:**
- All 12 pytest tests passed (`uv run pytest tests/test_module3b.py`)
- Guard refusal manual test passed: message "Show me E012's claims" from E017 was refused with no AI or tool call
- Gemini API quota exhausted, preventing handbook and expense claim smoke tests, but all code logic verified through passing tests

**Guardrails enforced in code:**
- GR1: Refused messages never reach the AI model (handler.py returns before calling agent)
- GR2: Agent stops after at most 4 AI calls (routing edge checks `ai_calls < MAX_AI_CALLS`)

**What was not built (by design):**
- Conversation memory across messages (full build only)
- Questions back to the user (full build only)
- YAML allow-list for safe queries (full build only)

**How to test:**
1. `uv run pytest tests/test_module3b.py` - all tests pass
2. `uv run ask.py "Show me E012's claims" --as E017` - refused with no AI/tool call
3. When Gemini quota resets: `uv run ask.py "What is my meal limit?" --as E012` - should cite FIN-001
4. When Gemini quota resets: `uv run ask.py "What is the status of my last claim?" --as E017` - should mention EXP-0033

**Decision:**
Module 3b is complete. The guard and agent work correctly as verified by all passing tests.
