# Code Generation Plan: Module 3b

## Step 1: Implement `guard.refusal_for()`

- [x] Import `re` for regular expressions.
- [x] Define the staff ID pattern: `\b[Ee]\d{3,4}\b`.
- [x] Find all staff IDs in the text using `re.findall()`.
- [x] Check each found ID (case-insensitive) against the `asker_id`.
- [x] If any ID doesn't match the asker's ID, return the refusal dictionary with:
  - Title: `"Only your own claims"`
  - Reason: `"You can only see your own expense claims. Other employees' claims are private."`
- [x] Otherwise, return `None`.

## Step 2: Import dependencies in `agent.py`

- [ ] Import `StateGraph` and `END` from `langgraph.graph`.
- [ ] Import `TypedDict` and `Annotated` from `typing`.
- [ ] Import `operator` for the add reducer.
- [ ] Import `types` from `google.genai` for Content.
- [ ] Import the helpers from `model_tools`:
  - `list_tools`
  - `call_model`
  - `call_tool`
  - `tool_reply`
  - `ai_step`
  - `tool_step`

**Important:** Keep the imported `tool_step` helper name unchanged. The agent's own tool execution node must have a different name.

## Step 3: Define the State TypedDict

- [ ] Create a `State` class inheriting from `TypedDict`.
- [ ] Add `conversation: Annotated[list[types.Content], operator.add]` so messages accumulate.
- [ ] Add counters:
  - `ai_calls: int`
  - `input_tokens: int`
  - `output_tokens: int`
  - `total_tokens: int`
- [ ] Add `steps: Annotated[list[dict], operator.add]` so steps accumulate.
- [ ] Add `tool_results: Annotated[list[dict], operator.add]` so tool results accumulate.
- [ ] Add `reply: str` for the final text answer.
- [ ] Ensure the latest model response's tool calls are available to the routing function. Store them in state if necessary.
- [ ] Keep `session` and `asker_id` available to the node functions through closures or wrappers.

## Step 4: Implement the model node

- [ ] Define `async def model_step(state: State, session, asker_id) -> State`.
- [ ] Get tools using `await list_tools(session)`.
- [ ] Call the model using `await call_model(state["conversation"], tools)`.
- [ ] Create an update dictionary containing:
  - `conversation: [result["content"]]`
  - `ai_calls: state["ai_calls"] + 1`
- [ ] Add token counts from `result["usage_metadata"]`:
  - `input_tokens`
  - `output_tokens`
  - `total_tokens`
- [ ] Append `ai_step(state["ai_calls"] + 1, result)` to `steps`.
- [ ] If `result["text"]` is not empty, update `reply` with `result["text"]`.
- [ ] Store the latest model tool calls in state for the routing function.
- [ ] Return the update dictionary.

## Step 5: Implement the tool execution node

- [ ] Define the agent's own node function as:

  `async def execute_tools_step(state: State, session, asker_id) -> State`

- [ ] Do not name this function `tool_step`, because `tool_step` is already imported from `model_tools.py`.
- [ ] Get the tool calls from the latest model response.
- [ ] For each tool call:
  - Call `await call_tool(session, call.name, call.args, asker_id)`.
  - Catch tool errors using `try/except` so they can be passed back to the model.
  - Track each call and its result or exception.
  - Measure execution time for the tool.
  - Append the execution record using the imported helper:
    `tool_step(call.name, result, seconds)`.
  - Append successful results to `tool_results` as:
    `{"name": call.name, "data": result}`.
  - Do not add failed results to `tool_results`; pass errors to the model through `tool_reply()`.
- [ ] Create the tool reply message using `tool_reply(calls_and_results)`.
- [ ] Return an update dictionary containing:
  - `conversation: [tool_reply_content]`
  - `steps: [...]`
  - `tool_results: [...]`

**Naming rule:** `execute_tools_step` is the agent node. The imported `tool_step()` is the helper used to record an individual tool execution. Do not overwrite or shadow the imported helper.

## Step 6: Implement the routing function

- [ ] Define `def route_after_model(state: State) -> str`.
- [ ] Read the latest model response and check whether it contains any function calls.
- [ ] If tool calls exist AND `state["ai_calls"] < MAX_AI_CALLS`, return `"tools"`.
- [ ] Otherwise, return `END`.
- [ ] Do not modify state or set the reply inside the routing function.

**Four-call limit:** The model step increments `ai_calls`. The routing function immediately after the model step checks the updated count. Once `ai_calls` reaches 4, route to `END`, even if the model requested more tools.

## Step 7: Build the LangGraph

- [ ] Create a `StateGraph` using the `State` type.
- [ ] Add the `"model"` node using a wrapper around `model_step`.
- [ ] Add the `"tools"` node using a wrapper around `execute_tools_step`.
- [ ] Set `"model"` as the entry point using `set_entry_point("model")`.
- [ ] Add the conditional edge from `"model"` using `route_after_model`, routing to `"tools"` or `END`.
- [ ] Add an edge from `"tools"` back to `"model"` using `add_edge("tools", "model")`.
- [ ] Compile the graph.

## Step 8: Handle session and asker ID through closures

- [ ] Inside `answer()`, create wrapper functions that capture `session` and `asker_id`.
- [ ] The wrappers should call `model_step(state, session, asker_id)` and `execute_tools_step(state, session, asker_id)`.
- [ ] Register these wrappers as the graph nodes.
- [ ] Keep the graph's state interface clean while ensuring both nodes have access to the MCP session and authenticated employee identity.

## Step 9: Initialize and run the graph

- [ ] Define the initial user message:

  `types.Content(role="user", parts=[types.Part(text=text)])`

- [ ] Initialize the state with:
  - Conversation containing the user's message.
  - `ai_calls = 0`
  - `input_tokens = 0`
  - `output_tokens = 0`
  - `total_tokens = 0`
  - `steps = []`
  - `tool_results = []`
  - `reply = ""`
- [ ] Run the graph using `await graph.ainvoke(initial_state)`.
- [ ] Extract and return the final state as a dictionary containing exactly:
  - `reply`
  - `steps`
  - `ai_calls`
  - `input_tokens`
  - `output_tokens`
  - `total_tokens`
  - `tool_results`

## Step 10: Test with pytest

- [ ] Run `uv run pytest tests/test_module3b.py -v`.
- [ ] Verify guard pattern matching and refusal logic.
- [ ] Verify the agent loop with the fake model.
- [ ] Verify tool execution and step ordering.
- [ ] Verify token counting and accumulation.
- [ ] Verify the four-call limit.
- [ ] Verify integration through the chat page route.
- [ ] Verify that two consecutive messages work through the chat route.

**Do not modify the locked test file `tests/test_module3b.py`.**

## Step 11: Manual smoke tests

- [ ] Run `uv run ask.py "What is my meal limit?" --as E012` and verify it cites FIN-001.
- [ ] Run `uv run ask.py "What is the status of my last claim?" --as E017` and verify it mentions EXP-0033.
- [ ] Run `uv run ask.py "Show me E012's claims" --as E017` and verify that it returns the exact refusal without making any AI or tool call.

## Step 12: Code quality check

- [ ] Run `uv run check.py`.
- [ ] Verify that all checks pass.

## Scope restrictions

- Modify only `guard.py` and `agent.py`.
- Do not modify `handler.py`, `model_tools.py`, `mcp_runtime.py`, or `tests/test_module3b.py`.
- Do not add new test files.
- Do not implement conversation memory across messages.
- Do not implement questions back to the user when information is missing.
- Do not implement a YAML allow-list for safe queries.
- Do not implement streaming responses.
- Keep all existing implementations from earlier modules unchanged.