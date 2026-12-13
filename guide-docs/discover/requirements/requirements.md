# Module 4 Requirements: decide_claim()

## Goal

Fill in `decide_claim()` in `claim_rules.py` with three financial rules that decide whether a confirmed expense claim is approved automatically, refused, or sent to a manager for review. The function is pure Python with no AI call, no file access, no database, and no clock, making it easy to test and impossible to fool.

## Functional requirements

**FR-1: Check FIN-001 meal limit by grade**
The function checks that the claim amount is at or under the meal limit for the employee's grade (₹1,500 for grade 1, ₹2,000 for grade 2, ₹2,500 for grade 3). A claim exactly at the limit passes. A claim one rupee over the limit goes to manager review, never to approval. If the grade has no limit on the rule card (empty grade or grade not found), the check fails and the claim goes to manager review.

**FR-2: Check FIN-003 deadline (30 days)**
The function checks that the expense date is at most 30 days before today. A claim exactly 30 days old passes; a claim 31 days old is refused with decided_by "FIN-003". Dates are compared as `datetime.date` objects, never as text.The course date (APP_NOW) must be supplied as a function argument. The function must not read the system clock to determine today's date.

**FR-3: Check FIN-008 duplicate**
The function checks that no earlier claim from this employee has the same vendor and expense date. Vendors match ignoring capitals and extra spaces: "Cafe  Aroma" matches "CAFE AROMA". The function builds a set of normalized (vendor, date) pairs from `earlier_claims` once, so each duplicate check is a single lookup. A duplicate is refused with decided_by "FIN-008". If a claim is both a duplicate and past the deadline, the duplicate rule wins.

**FR-4: Return the decision and all three checks**
The function returns a dict with "decision", "decided_by", and "checks". The decision is "approved" (decided_by "AUTO-001") if all three checks pass, "refused" (decided_by "FIN-008" or "FIN-003") if a duplicate or past deadline, or "manager_review" (decided_by "") otherwise. The checks list always has three entries, in order: FIN-001, FIN-003, FIN-008. Each check is a dict with "rule_id", "name", "checked" (what was compared, in plain words with rupee formatting), and "passed" (boolean).

## Guardrails

**GR-1: No side effects**
`decide_claim()` is a pure function. It reads no files, calls no AI, accesses no database, and uses no clock. Everything it needs arrives as arguments. This makes the function easy to test and ensures the decision logic cannot be manipulated by external input such as receipt text telling the AI to approve the claim.All dates needed for the decision, including the course date, arrive as arguments.

**GR-2: Anything unclear goes to manager review**
If the grade has no meal limit, if the amount is over the limit, or if any input is unexpected, the decision is "manager_review", never "approved". Only a claim that clearly passes all three rules is approved automatically. This ensures a person reviews anything the code cannot confidently decide.

**GR-3: Duplicates and late claims are always refused**
FIN-008 (duplicate) and FIN-003 (deadline) produce a "refused" decision, never "manager_review". These rules are clear: the claim is either a duplicate or not, within 30 days or not. If a claim is both a duplicate and late, FIN-008 wins (the duplicate rule is checked after FIN-003 but takes precedence in the decision).

## How each requirement will be tested

**FR-1 test:** `uv run pytest tests/test_module4.py::test_exactly_at_the_meal_limit_passes` and `::test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval` check the boundary. `::test_the_limit_depends_on_the_grade` checks different grades. `::test_no_known_limit_for_the_grade_goes_to_the_manager` checks an empty grade.

**FR-2 test:** `::test_thirty_days_old_passes` and `::test_thirty_one_days_old_is_refused_by_fin_003` check the deadline boundary.

**FR-3 test:** `::test_a_duplicate_is_refused_by_fin_008` checks duplicate detection with different capitalization and spacing. `::test_same_vendor_on_another_day_is_not_a_duplicate` checks that the date matters. `::test_a_duplicate_wins_over_the_deadline` checks precedence.

**FR-4 test:** `::test_a_claim_that_passes_all_three_rules_is_approved` checks the decision and checks list. `::test_each_check_says_what_was_compared` checks the "checked" field.

**All requirements:** `uv run pytest` runs every test including earlier modules. `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` files a real claim and checks it is approved. `uv run check.py` checks code style and rules.

