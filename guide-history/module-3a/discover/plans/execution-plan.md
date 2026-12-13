# Execution Plan: Module 3a

## Files to change

### 1. `finnacle_mcp_server/server.py`
Add the `get_my_expense_claims` tool after the existing `search_handbook` tool. This includes:
- An empty Pydantic input model (no fields)
- The `@mcp.tool()` decorated function
- Logic to read the asker from `ctx.request_context.meta.asker_id`
- Logic to load and filter `data/expense_claims.csv`
- Sorting by `expense_date`, newest first
- JSON serialization of the result

## Tests to run

1. `uv run pytest tests/test_module3a.py` - All seven tests in the locked test file
2. `uv run tools_check.py --as E017` - Manual check that E017 sees only EXP-0033
3. `uv run tools_check.py --as E012` - Manual check that E012 sees only their claims
4. `uv run check.py` - Project-wide checks

## What we will NOT do

- Change `mcp_runtime.py`, `handler.py`, or any existing files except `server.py`
- Change the locked test file `tests/test_module3a.py`
- Add agent logic to decide when to call the tool (that's module 3b)
- Add database support or caching (CSV is sufficient for this module)
- Validate the CSV structure or handle malformed CSV data beyond basic error handling
- Add authentication or authorization beyond the asker_id check

## Work estimate

This is one unit of work: add one tool function with CSV reading logic to an existing MCP server.
