"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

from datetime import date


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    # Step 1: Parse the expense date from the claim
    expense_date = date.fromisoformat(claim["expense_date"])
    
    # Step 2: Build the duplicate detection set
    duplicate_set = set()
    for earlier in earlier_claims:
        normalized_vendor = " ".join(earlier["vendor"].lower().split())
        earlier_date = date.fromisoformat(earlier["expense_date"])
        duplicate_set.add((normalized_vendor, earlier_date))
    
    # Prepare to collect checks
    checks = []
    
    # Step 3: FIN-001 meal limit check
    grade = claim["grade"]
    amount = claim["amount"]
    meal_limits = rules["meal_limit"]
    
    if grade in meal_limits:
        limit = meal_limits[grade]
        passed_fin001 = amount <= limit
        checked_msg = f"₹{amount:,.0f} against the grade {grade} meal limit of ₹{limit:,.0f}."
    else:
        passed_fin001 = False
        checked_msg = f"grade '{grade}' has no meal limit."
    
    checks.append({
        "rule_id": "FIN-001",
        "name": "Meal limit by grade",
        "checked": checked_msg,
        "passed": passed_fin001
    })
    
    # Step 4: FIN-003 deadline check
    max_age_days = rules["max_age_days"]
    age_days = (today - expense_date).days
    passed_fin003 = age_days <= max_age_days
    
    checked_msg = f"Expense date {expense_date} is {age_days} days before the course date {today}."
    
    checks.append({
        "rule_id": "FIN-003",
        "name": "Expense deadline",
        "checked": checked_msg,
        "passed": passed_fin003
    })
    
    # Step 5: FIN-008 duplicate check
    normalized_claim_vendor = " ".join(claim["vendor"].lower().split())
    is_duplicate = (normalized_claim_vendor, expense_date) in duplicate_set
    passed_fin008 = not is_duplicate
    
    checked_msg = f"Vendor {claim['vendor']} on {expense_date} checked against earlier claims."
    
    checks.append({
        "rule_id": "FIN-008",
        "name": "Duplicate check",
        "checked": checked_msg,
        "passed": passed_fin008
    })
    
    # Step 6: Decide based on the checks
    if not passed_fin008:
        decision = "refused"
        decided_by = "FIN-008"
    elif not passed_fin003:
        decision = "refused"
        decided_by = "FIN-003"
    elif passed_fin001 and passed_fin003 and passed_fin008:
        decision = "approved"
        decided_by = "AUTO-001"
    else:
        decision = "manager_review"
        decided_by = ""
    
    # Step 7: Return the result
    return {
        "decision": decision,
        "decided_by": decided_by,
        "checks": checks
    }
