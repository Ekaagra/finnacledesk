# Code generation plan — Module 5

This plan fills in the four functions in `links.py`. Each step is checked off as it's completed.

## Step 1: Import the required modules
- [x] Add `import hmac` at the top of `links.py`
- [x] Add `import hashlib` at the top of `links.py`

## Step 2: Implement sign()
- [x] Write the `sign()` function body:
  - Convert the payload string to UTF-8 bytes
  - Create an HMAC object using `hmac.new()` with the key, payload bytes, and `hashlib.sha256`
  - Return the hexadecimal digest (64 lowercase hex characters)

## Step 3: Implement make_token()
- [x] Write the `make_token()` function body:
  - Build the payload as `f"{claim_id}.{decision}.{expires_at}"`
  - Call `sign(payload, key)` to get the signature
  - Return `f"{payload}.{signature}"`

## Step 4: Implement check_token()
- [x] Write the `check_token()` function body:
  - Split the token by "." and check for exactly 4 parts
  - If not 4 parts, return `("invalid", "", "")`
  - Extract claim_id, decision, expiry_str, signature from the parts
  - Validate claim_id matches pattern `EXP-\d+` using a regex
  - Validate decision is "approve" or "reject"
  - Validate expiry_str is 1-12 digits
  - Validate signature is exactly 64 hexadecimal characters
  - If any validation fails, return `("invalid", "", "")`
  - Compute the expected signature by calling `sign()` on the first three parts
  - Compare signatures using `hmac.compare_digest(signature, expected_signature)`
  - If signatures don't match, return `("invalid", "", "")`
  - Convert expiry_str to int and check if `now >= expiry`
  - If expired, return `("expired", claim_id, decision)`
  - Otherwise return `("ok", claim_id, decision)`

## Step 5: Implement record_decision()
- [x] Write the `record_decision()` function body:
  - Execute an UPDATE statement: `UPDATE claims SET status = ?, decided_by = ? WHERE claim_id = ? AND status = ?`
  - Parameters: `(new_status, "manager", claim_id, "manager_review")`
  - Get the cursor's `rowcount` after the UPDATE
  - Return `True` if rowcount is 1, `False` otherwise

## Step 6: Run the locked tests
- [x] Run `uv run pytest tests/test_module5.py -v` and verify all tests pass

## Step 7: Run the full test suite
- [x] Run `uv run pytest` and verify all tests pass (including earlier modules)

## Step 8: Run check.py
- [x] Run `uv run check.py` and verify all checks pass
