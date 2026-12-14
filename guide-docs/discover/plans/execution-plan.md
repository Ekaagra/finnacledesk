# Execution plan — Module 5

## Files to change

### 1. `links.py`
Fill in the four empty functions:
- `sign()` — Compute HMAC-SHA256 signature
- `make_token()` — Assemble claim_id.decision.expiry.signature
- `check_token()` — Validate token format, check signature, check expiry
- `record_decision()` — Execute the guarded UPDATE statement

This is the only file we will change.

## Tests to run

### Module 5 tests (locked, don't change)
- `tests/test_module5.py` — All 10 tests in this file must pass

### Full test suite
- `uv run pytest` — All tests from earlier modules must still pass

### Integration tests from success criteria
- `uv run approvals.py list` — Show a waiting claim with links
- `uv run approvals.py decide "<approve link>"` — Record the first decision
- Run the same decide command again — Confirm second click changes nothing
- `uv run check.py` — All code quality checks pass

## What we will not do

- We will not change `approvals.py`, `approval_pages.py`, or `tests/test_module5.py` (all given and locked)
- We will not add any extra test files (the locked tests are sufficient for this module)
- We will not add logging, printing, or any output from the functions in `links.py`
- We will not add any configuration or additional validation beyond what the requirements specify
- We will not modify the token format or signature algorithm (HMAC-SHA256 is specified)

## Order of work

1. Implement `sign()` — the foundation for the signature
2. Implement `make_token()` — assembles the token using sign()
3. Implement `check_token()` — validates format, signature, and expiry
4. Implement `record_decision()` — the guarded UPDATE for "first click wins"
5. Run the locked tests to verify each function
6. Run the full integration tests from the success criteria
