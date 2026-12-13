# Requirements: Module 3a - Employee Expense Claims Tool

## Goal
Add a secure MCP tool `get_my_expense_claims` that returns an employee's own expense claims. The tool enforces data privacy: an employee can only see their own claims, never another employee's data, regardless of how the AI model phrases the request.

## Functional Requirements

### FR1: Tool declaration and discovery
The tool `get_my_expense_claims` must be registered in the MCP server so the AI model can discover and call it.

**Test:** The test `test_the_tool_exists()` checks that the tool appears in the server's tool list.

### FR2: Zero-input interface
The tool accepts no inputs. The Pydantic input model has no fields, so the AI model has no way to specify which employee's claims to retrieve.

**Test:** The test `test_the_tool_takes_no_inputs()` verifies the input schema has no properties.

### FR3: Secure asker identification
The tool reads who is asking from `ctx.request_context.meta.asker_id`, which the desk's runtime sets. The AI model never sees or sets this value.

**Test:** The test `test_a_call_with_no_asker_is_refused()` calls the tool without meta and expects an error mentioning "asker".

### FR4: Privacy enforcement
The tool returns only the claims where `employee_id` matches the asker. An employee never sees another employee's claims.

**Test:** The test `test_an_employee_sees_only_their_own_claims()` checks that E017 sees only EXP-0033, and `test_claims_come_newest_first()` verifies E012 sees only their two claims.

### FR5: Sorted by date
Claims are sorted by `expense_date`, newest first, so an employee sees their most recent expenses at the top.

**Test:** The test `test_claims_come_newest_first()` expects E012's claims in order EXP-0031 (2026-12-02) then EXP-0027 (2026-11-20).

### FR6: Complete claim data
Each claim includes all eight fields from the CSV: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, `submitted_on`. Dates are in YYYY-MM-DD format. Amounts are integers in rupees.

**Test:** The test `test_each_claim_has_the_described_fields()` checks all eight fields and that `expense_date` is formatted as "2026-12-07".

### FR7: Empty result for unknown employees
If the asker's employee_id is not in expense_claims.csv, the tool returns an empty JSON list, not an error.

**Test:** The test `test_an_unknown_employee_gets_no_claims()` expects E999 to get `[]`.

### FR8: AI model documentation
The tool's docstring describes what it returns, each field's format, and that it takes no input, so the AI model knows when and how to call it.

**Test:** Manual review of the docstring against this requirement.

## Guardrails

### G1: No secrets in logs
The tool logs only to stderr using Python's `logging` module, never with `print()`. Standard output is reserved for MCP protocol messages; a single print would break the connection.

**How enforced:** The code uses `logger.info()` or `logger.error()`, never `print()`.

**Test:** Code review and successful test runs (a broken MCP connection would cause all tests to fail).

### G2: No cross-employee data leakage
The tool filters claims by `asker_id` from the request meta. It never reads an employee ID from the tool's arguments, because the AI model writes those arguments and could be tricked by a prompt injection.

**How enforced:** The input model has no fields. The asker is read from `ctx.request_context.meta`, which the AI model cannot access.

**Test:** The test `test_an_employee_sees_only_their_own_claims()` verifies E017 sees only their claim, not E012's or E014's.

### G3: Fail securely when asker is missing
If `asker_id` is missing from the request meta (a configuration error), the tool raises an error rather than returning all claims or an empty list.

**How enforced:** The code checks `asker_id` and raises a RuntimeError with a clear message if it is None.

**Test:** The test `test_a_call_with_no_asker_is_refused()` calls the tool without meta and expects `isError` to be True, with "asker" in the error message.
