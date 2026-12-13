# Requirements verification questions

## Question 1: What should the "checked" field say for each rule?

The tests require each check to have a "checked" field showing what was compared, but the exact format isn't specified.

**Options:**
- A. Brief text: "2501 against limit 2500" for FIN-001, "2026-11-08 against deadline" for FIN-003, "Cafe Aroma, 2026-12-07 against earlier claims" for FIN-008
- B. Detailed text: "amount ₹2,501 against meal limit ₹2,500 for grade 3" for FIN-001, "expense date 2026-11-08 is 31 days old, deadline is 30 days" for FIN-003, "vendor 'Cafe Aroma' on 2026-12-07 found in earlier claims" for FIN-008
- C. Very brief: "2501 vs 2500", "31 days vs 30", "duplicate found"
- D. Other (please describe)

**Recommended:** A — brief but clear, shows the actual values without excessive detail.

[Answer]: D – Other.

Use clear descriptions in plain words, showing the actual values compared. Format amounts as whole rupees with commas.

Examples:

FIN-001: "₹2,501 against the grade 3 meal limit of ₹2,500."

FIN-003: "Expense date 2026-11-08 is 31 days before the course date 2026-12-09."

FIN-008: "Vendor Cafe Aroma on 2026-12-07 checked against earlier claims."

An amount exactly at the meal limit passes. An amount one rupee over goes to manager_review, never approval.

## Question 2: When a grade has no meal limit, should the check record what was attempted?

If the grade is "" or "4" (not in the rule card), should the check say "grade has no limit" or "grade '' not found in rules"?

**Options:**
- A. Record the grade: "grade '' has no meal limit" or "grade '4' has no meal limit"
- B. Generic message: "meal limit unknown for this employee"
- C. Show the amount anyway: "2000 against unknown limit"
- D. Other (please describe)

**Recommended:** A — shows exactly what failed, useful for debugging.

[Answer]:A

## Question 3: Should the checks list include a "name" field for each rule?

The tests don't check for it, but the docstring mentions it. The desk's own guardrails in `claim_decision.py` add names like "A meal receipt" and "Receipt text is information only".

**Options:**
- A. Yes, add a name: "FIN-001" gets "Meal limit by grade", "FIN-003" gets "Expense deadline", "FIN-008" gets "Duplicate check"
- B. Yes, but keep it very short: "Meal limit", "Deadline", "Duplicate"
- C. No, the rule_id is enough
- D. Other (please describe)

**Recommended:** A — consistent with the existing pattern in `claim_decision.py`, makes the checks easier to read.

[Answer]:A

## Assumptions

1. **Vendor normalization is case-insensitive and space-collapsed:** "Cafe  Aroma", "CAFE AROMA", and "cafe aroma" are all the same vendor.

2. **The expense_date in earlier_claims is a string in YYYY-MM-DD format,** matching what the claim has. I'll parse it to a date object for comparison.

3. **The checks are always in the order FIN-001, FIN-003, FIN-008,** as the docstring specifies and the tests expect.

4. **A claim exactly 30 days old passes FIN-003,** but 31 days fails. The test `test_thirty_days_old_passes` with expense date 2026-11-09 and today 2026-12-09 is 30 days (the docstring says "at most max_age_days").

5. **The function always returns all three checks,** even if an earlier check failed. The tests check the checks list, and the desk needs to show what was evaluated.

6. **If a duplicate is found, FIN-008 decides the refusal,** even if the claim also fails FIN-003. The test `test_a_duplicate_wins_over_the_deadline` confirms this: a duplicate that's 38 days old is refused with "FIN-008", not "FIN-003".

