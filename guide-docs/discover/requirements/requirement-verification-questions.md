# Requirements verification questions — Module 5

Please answer each question by filling in the `[Answer]:` line. Each has options A through D, plus "Other" if you'd like to describe something different.

---

## Question 1: Token expiry check timing

When checking if a link has expired, should the check treat a token whose expiry time exactly equals the current timestamp as expired or still valid?

A. Expired (now >= expiry_time)  
B. Still valid (now > expiry_time)  
C. Let the test decide  
D. Other (please describe)

**Recommended: A** — The docstring says "at or after the expiry", and the test `test_an_expired_link_is_refused` checks that a token with expiry equal to now is treated as expired.

[Answer]: A

---

## Question 2: Claim ID pattern validation

Should `check_token()` validate that the claim_id matches the pattern `EXP-\d+`, or just check that it exists as a non-empty field?

A. Validate the pattern EXP-\d+ (one or more digits after EXP-)  
B. Just check it's not empty  
C. No validation needed; approvals.py handles this  
D. Other (please describe)

**Recommended: A** — The docstring says "claim IDs look like EXP-0035" and the test file uses this pattern. Validating the pattern makes invalid tokens fail early.

[Answer]: A

---

## Question 3: Decision field validation

Should `check_token()` validate that the decision field is exactly "approve" or "reject", or accept any non-empty string?

A. Must be exactly "approve" or "reject"  
B. Accept any non-empty string  
C. No validation needed  
D. Other (please describe)

**Recommended: A** — The docstring says "the decision is approve or reject", and approvals.py only uses these two values. Any other value indicates a forged or corrupted token.

[Answer]: A

---

## Question 4: Expiry timestamp range

Should `check_token()` validate that the expiry timestamp is a reasonable value (e.g., 10-12 digits representing seconds since 1970), or accept any sequence of digits?

A. Validate it's 1-12 digits (as the docstring says)  
B. Accept any length of digits  
C. No validation needed beyond "is it digits"  
D. Other (please describe)

**Recommended: A** — The docstring explicitly says "the expiry is digits" with the pattern showing 1-12 digits. This catches malformed tokens.

[Answer]: A

---

## Question 5: Signature length and format

Should `check_token()` check that the signature is exactly 64 hexadecimal characters before comparing it, or just attempt the comparison?

A. Check it's exactly 64 hex characters first  
B. Just attempt the comparison (hmac.compare_digest will handle mismatches)  
C. Check length only, not hex format  
D. Other (please describe)

**Recommended: A** — The docstring says "the signature is 64 hex characters", and checking format first makes invalid tokens fail without doing unnecessary HMAC computation.

[Answer]: A

---

## Assumptions

Based on the given files and tests, I'm assuming:

1. **The secret key is always 32 bytes** — The test uses `KEY = b"k" * 32`, and `approvals.py` creates 32-byte keys with `secrets.token_bytes(32)`.

2. **Token parts are separated by exactly three dots** — The token format is `claim_id.decision.expiry.signature`, so splitting on "." should give exactly 4 parts.

3. **HMAC signature uses SHA256** — The module description and test name both specify HMAC-SHA256.

4. **The UPDATE statement uses exact status match** — The rule says the WHERE clause must include `status = 'manager_review'`, meaning only claims in that exact state can be decided.

5. **record_decision() returns a boolean** — The docstring says "Return True if this click was first", and the tests check `assert record_decision(...) is True/False`.

6. **Case sensitivity** — The decision values "approve" and "reject" are lowercase, and claim IDs like "EXP-0035" use uppercase EXP. We'll match these exactly.

Please review the questions and assumptions. If anything looks wrong or needs clarification, let me know before I write the requirements document.
