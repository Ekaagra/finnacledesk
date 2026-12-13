# Execution plan: Module 4

## Files to change

**`claim_rules.py`** (the only file changing)
Fill in `decide_claim()` with the three rules: FIN-001 meal limit by grade, FIN-003 deadline, FIN-008 duplicate. The function will:
1. Parse the expense date from the claim to a `datetime.date` object
2. Build a set of normalized (vendor, date) pairs from `earlier_claims` for fast duplicate lookup
3. Run the three checks in order, recording each result
4. Decide based on the checks: approved if all pass, refused if duplicate or late, manager_review otherwise
5. Return the decision dict with all three checks

## Tests to run

**`tests/test_module4.py`** (locked, no changes)
All 11 tests in this file must pass. They cover:
- Meal limit boundaries (exactly at limit passes, one rupee over goes to manager)
- Different grades and unknown grades
- Deadline boundaries (30 days passes, 31 days refused)
- Duplicate detection with different capitalization and spacing
- Precedence (duplicate wins over deadline)
- The structure of the returned checks

**All earlier tests**
`uv run pytest` must pass every test from Modules 1, 2, 3a, and 3b.

**Manual filing test**
`uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` must file a claim and approve it with AUTO-001.

**Code quality**
`uv run check.py` must pass every line.

## What I will not do

- I will not change any other file beyond `claim_rules.py`
- I will not modify the locked test file `tests/test_module4.py`
- I will not add AI calls, file reads, database access, or clock reads to `decide_claim()`
- I will not build any extra features beyond the three rules required

