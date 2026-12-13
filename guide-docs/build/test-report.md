# Test Report: Module 3a

## Test execution summary

All tests passed successfully. The `get_my_expense_claims` tool is working correctly.

### 1. Unit tests: `uv run pytest tests/test_module3a.py`

```
.......                                                                         [100%]
7 passed in 17.63s
```

**Result:** All 7 tests PASS

### 2. Manual check: E017's claims

Command: `uv run tools_check.py --as E017`

```
Claims for E017: 1
[
  {
    "claim_id": "EXP-0033",
    "employee_id": "E017",
    "expense_date": "2026-12-07",
    "vendor": "The Bay Leaf",
    "category": "client_entertainment",
    "amount": 4200,
    "status": "pending",
    "decided_by": "",
    "submitted_on": "2026-12-08"
  }
]
```

**Result:** PASS - E017 sees only EXP-0033, no other employee's claims

### 3. Manual check: E012's claims

Command: `uv run tools_check.py --as E012`

```
Claims for E012: 2
[
  {
    "claim_id": "EXP-0031",
    "employee_id": "E012",
    "expense_date": "2026-12-02",
    "vendor": "Cafe Aroma",
    "category": "meal",
    "amount": 1840,
    "status": "approved",
    "decided_by": "AUTO-001",
    "submitted_on": "2026-12-02"
  },
  {
    "claim_id": "EXP-0027",
    "employee_id": "E012",
    "expense_date": "2026-11-20",
    "vendor": "Chai Point",
    "category": "meal",
    "amount": 420,
    "status": "approved",
    "decided_by": "AUTO-001",
    "submitted_on": "2026-11-21"
  }
]
```

**Result:** PASS - E012 sees only their two claims (EXP-0031 from 2026-12-02, EXP-0027 from 2026-11-20), sorted newest first

### 4. Project checks: `uv run check.py`

```
============================================================
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

**Result:** PASS - All project checks pass

## Implementation notes

**What was built:** Added the `get_my_expense_claims` tool to `finnacle_mcp_server/server.py`. The tool:
- Has no input parameters (empty Pydantic model)
- Reads the asker from `ctx.request_context.meta.asker_id`
- Filters claims by employee_id
- Sorts by expense_date, newest first
- Returns all eight CSV fields as JSON
- Converts amount to integer
- Raises RuntimeError if asker_id is missing

**Security verification:** The tool enforces privacy by filtering claims to only the asker's employee_id. The AI model has no way to specify which employee's claims to retrieve because the tool accepts no inputs.

**All success criteria met:**
1. ✓ `uv run pytest tests/test_module3a.py` passes (7 passed)
2. ✓ `uv run tools_check.py --as E017` lists EXP-0033 only
3. ✓ `uv run tools_check.py --as E012` lists only E012's claims
4. ✓ `uv run check.py` passes (8/8 checks)
