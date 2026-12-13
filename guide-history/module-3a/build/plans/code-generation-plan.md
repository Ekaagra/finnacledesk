# Code Generation Plan: Module 3a

## Steps

- [x] **Step 1:** Add the import for `csv` module and `Path` from `pathlib` at the top of `server.py`

- [x] **Step 2:** Create the empty Pydantic input model `GetMyExpenseClaimsInput` as an empty BaseModel (no fields)

- [x] **Step 3:** Write the `get_my_expense_claims` function with:
  - The `@mcp.tool()` decorator
  - The `ctx: Context` parameter
  - A comprehensive docstring for the AI model describing:
    - What the tool returns (employee's own expense claims)
    - That it takes no input
    - Each field and its format (claim_id, employee_id, expense_date as YYYY-MM-DD, vendor, category, amount in rupees as integer, status, decided_by, submitted_on as YYYY-MM-DD)
    - That claims are sorted by expense_date, newest first

- [x] **Step 4:** Inside the function, extract the asker_id using `getattr(ctx.request_context.meta, "asker_id", None)`

- [x] **Step 5:** Add error handling: if asker_id is None, raise RuntimeError with a message mentioning "asker"

- [x] **Step 6:** Add logging statement with `logger.info()` showing the tool was called and by whom

- [x] **Step 7:** Construct the path to the CSV file using `Path(__file__).parent.parent / "data" / "expense_claims.csv"`

- [x] **Step 8:** Read the CSV file using the csv.DictReader, filter rows where employee_id matches asker_id, and collect them into a list

- [x] **Step 9:** Convert the amount field from string to integer for each claim

- [x] **Step 10:** Sort the filtered claims by expense_date in descending order (newest first)

- [x] **Step 11:** Return the result as a JSON string using `json.dumps(claims, ensure_ascii=False)`

- [x] **Step 12:** Run `uv run pytest tests/test_module3a.py` to verify all tests pass

- [x] **Step 13:** Run `uv run tools_check.py --as E017` and verify it lists only EXP-0033

- [x] **Step 14:** Run `uv run tools_check.py --as E012` and verify it lists only E012's claims (EXP-0031, EXP-0027)

- [x] **Step 15:** Run `uv run check.py` to verify all project checks pass
