# Requirements — Module 5: Signed links and "first click wins"

## Goal

The manager decides claims marked for review by opening an Approve or Reject link and pressing Confirm. Each link is signed so it cannot be forged or altered, and only the first decision counts, even if two clicks arrive at the same moment.

## Functional requirements

### FR1: Sign a token with HMAC-SHA256

The `sign()` function takes a payload string and a secret key, and returns the HMAC-SHA256 signature as 64 lowercase hexadecimal characters.

**How tested:** The locked test `test_the_signature_is_hmac_sha256_in_hex` checks that `sign("EXP-0035.approve.1800172800", KEY)` returns the expected hex string, that different inputs produce different signatures, and that all characters are hex digits.

### FR2: Create a signed token

The `make_token()` function takes a claim ID, decision ("approve" or "reject"), expiry timestamp (seconds since 1970), and secret key. It returns a token in the form `claim_id.decision.expiry.signature`, where the signature is the output of `sign()` over the first three parts joined by dots.

**How tested:** The locked test `test_a_good_link_works` calls `make_token("EXP-0035", "approve", LATER, KEY)` and checks the token has three dots and starts with "EXP-0035.approve.".

### FR3: Validate and check a token

The `check_token()` function takes a token, the secret key, and the current timestamp. It returns a tuple `(outcome, claim_id, decision)` where outcome is "ok", "invalid", or "expired":

- **"invalid"** if the token doesn't have exactly four dot-separated parts; if the claim ID doesn't match `EXP-\d+`; if the decision isn't "approve" or "reject"; if the expiry isn't 1-12 digits; if the signature isn't exactly 64 hex characters; or if the signature doesn't match the computed HMAC.
- **"expired"** if the current timestamp is at or after the expiry (now >= expiry).
- **"ok"** if all checks pass.

For "invalid", claim_id and decision are empty strings.

**How tested:** The locked tests `test_a_good_link_works`, `test_a_changed_letter_is_refused`, `test_a_link_signed_with_another_key_is_refused`, `test_a_badly_formed_token_is_refused`, and `test_an_expired_link_is_refused` cover all validation cases.

### FR4: Record the manager's decision exactly once

The `record_decision()` function takes a database connection, claim ID, and new status ("approved" or "rejected"). It runs one UPDATE statement that sets `status` to the new status and `decided_by` to "manager", but only WHERE the claim ID matches AND the status is still "manager_review". The function returns True if the UPDATE changed a row (this click was first), or False if it changed nothing (someone already decided). The function does not commit; the caller owns the transaction.

**How tested:** The locked tests `test_the_first_click_records_the_decision`, `test_a_second_click_changes_nothing`, and `test_a_claim_that_is_not_waiting_is_never_changed` check that the first click records the decision, a second click returns False and changes nothing, and a claim not in "manager_review" is never changed.

## Guardrails

### G1: Signatures cannot be forged

The HMAC-SHA256 signature is computed with a secret key that only the desk holds in `data/approval.key`. Changing any character in the token's claim ID, decision, or expiry breaks the signature, and `check_token()` returns "invalid". The signature is 64 hex characters, and any other length or format is rejected before the HMAC comparison.

**How enforced:** `check_token()` validates the token format and compares signatures using `hmac.compare_digest()`, which takes constant time regardless of how many characters match, so an attacker cannot learn anything about the correct signature by measuring response time.

### G2: Only the first decision is recorded

Two clicks on the same claim, or one click on Approve and another on Reject, cannot both succeed. The UPDATE statement's WHERE clause includes `status = 'manager_review'`, so only a claim still waiting can be decided. The database row count tells whether the UPDATE changed a row: 1 means this click was first; 0 means someone already decided. No separate read-then-write, so two simultaneous clicks cannot both pass.

**How enforced:** One guarded UPDATE in `record_decision()` whose WHERE clause includes `status = 'manager_review'`. The function returns the boolean result based on the row count (`cursor.rowcount`).

### G3: The secret key never leaves the system

The key in `data/approval.key` is never printed, logged, or committed to version control. It is already in `.gitignore`. The key is loaded by `approvals.py` and passed to the functions in `links.py` as a parameter; it never appears in tokens (only the signature does).

**How enforced:** No print or log statements in `links.py`. The workflow's finish stage checks staged files for leaked keys.

## Summary

Four functions in `links.py` implement signed links and "first click wins": `sign()` computes HMAC-SHA256, `make_token()` assembles a token, `check_token()` validates it, and `record_decision()` records the manager's choice only if the claim is still waiting. The locked tests in `tests/test_module5.py` verify all requirements.
