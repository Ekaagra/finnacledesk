# Execution plan: Module 3b

## Files to change (in order)

### 1. `guard.py`
Fill in `refusal_for(text, asker_id)`:
- Use a regular expression to find staff IDs: the pattern `\b[Ee]\d{3,4}\b` matches E or e followed by 3 or 4 digits as a whole word
- Extract all matching IDs from the text
- If any ID (case-insensitive comparison) is not equal to the asker's ID, return `{"title": "Only your own claims", "reason": "You can only see your own expense claims. Other employees' claims are private."}`
- Otherwise return `None`

### 2. `agent.py`
Fill in `answer(session, text, asker_id)`:
- Import `StateGraph`, `END` and `TypedDict` from `langgraph.graph`
- Define a state TypedDict with fields: `conversation` (list of Content), `ai_calls` (int), `input_tokens` (int), `output_tokens` (int), `total_tokens` (int), `steps` (list), `tool_results` (list), `reply` (str), and keep the session and asker_id available to the steps
- Create two node functions:
  - `model_step(state)`: calls `list_tools(session)` and `call_model(state["conversation"], tools)`, appends the model's Content to the conversation, increments `ai_calls`, adds to token counters, appends an AI step to `steps`, updates `reply` if text was returned, and stores the tool_calls for the routing edge to check
  - `tool_step(state)`: for each tool call in the last model reply, calls `call_tool(session, name, args, asker_id)`, appends a tool step to `steps`, appends `{"name": name, "data": result}` to `tool_results`, then appends `tool_reply(calls_and_results)` to the conversation
- Create a routing function:
  - `route_after_model(state)`: if the last model reply asked for tools AND `ai_calls < MAX_AI_CALLS`, return "tools"; otherwise return END
- Build the graph: add both nodes, set "model" as the entry point, add a conditional edge from "model" that calls `route_after_model`, add an edge from "tools" back to "model"
- Compile and run the graph with initial state: conversation starts with the user's message
- Return the final state's reply, steps, counters and tool_results as a dict

## Tests to write
No new test files. The locked test file `tests/test_module3b.py` already covers:
- Guard pattern matching and refusal logic
- Agent loop with fake model
- Step ordering
- Token counting
- 4-call limit enforcement
- Integration through the chat page route

## What will not be done (keeping to scope)
- Conversation memory across messages (the full build has this)
- Questions back to the user when information is missing (the full build has this)
- A YAML allow-list for safe queries (the full build has this)
- Streaming responses (the desk returns complete responses)
