# Code generation plan: Module 4

## Steps to implement decide_claim()

- [x] **Step 1:** Parse the expense date from the claim's "expense_date" string to a `datetime.date` object using `date.fromisoformat()`.

- [x] **Step 2:** Build the duplicate detection set by iterating over `earlier_claims`, normalizing each vendor (lowercase, collapse multiple spaces to one), parsing the expense_date string to a date object, and adding the (normalized_vendor, date) tuple to a set.

- [x] **Step 3:** Implement FIN-001 meal limit check. Get the employee's grade from the claim. Look up the grade in `rules["meal_limit"]`. If found, check that `claim["amount"]` is at or under the limit. Record the check with rule_id "FIN-001", name "Meal limit by grade", a "checked" field showing the amount against the limit with rupee formatting, and passed True/False. If the grade is not in the limit dict, record the check as failed with a "checked" message showing the grade has no meal limit.

- [x] **Step 4:** Implement FIN-003 deadline check. Calculate the age in days as `(today - expense_date).days`. Check that the age is at most `rules["max_age_days"]` (30). Record the check with rule_id "FIN-003", name "Expense deadline", a "checked" field showing the expense date and how many days old it is, and passed True/False.

- [x] **Step 5:** Implement FIN-008 duplicate check. Normalize the claim's vendor the same way as in Step 2. Check if the tuple (normalized_vendor, expense_date) is in the duplicate detection set. Record the check with rule_id "FIN-008", name "Duplicate check", a "checked" field showing the vendor and date were checked against earlier claims, and passed True/False.

- [x] **Step 6:** Decide based on the three checks. If FIN-008 failed (duplicate), return decision "refused" with decided_by "FIN-008". Else if FIN-003 failed (late), return decision "refused" with decided_by "FIN-003". Else if all three passed, return decision "approved" with decided_by "AUTO-001". Otherwise (FIN-001 failed or any other issue), return decision "manager_review" with decided_by "".

- [x] **Step 7:** Return the dict with "decision", "decided_by", and "checks" (the list of three check dicts in order FIN-001, FIN-003, FIN-008).


