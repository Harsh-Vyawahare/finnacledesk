"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

from datetime import date, datetime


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
    # Step 2: Parse expense_date from claim
    expense_date = datetime.strptime(claim["expense_date"], "%Y-%m-%d").date()
    
    # Step 3: Build duplicate detection set
    earlier_pairs = set()
    for earlier in earlier_claims:
        normalized_vendor = ' '.join(earlier["vendor"].split()).upper()
        earlier_date = datetime.strptime(earlier["expense_date"], "%Y-%m-%d").date()
        earlier_pairs.add((normalized_vendor, earlier_date))
    
    # Step 4: FIN-001 meal limit check
    grade = claim["grade"]
    amount = claim["amount"]
    meal_limits = rules["meal_limit"]
    
    if grade in meal_limits:
        limit = meal_limits[grade]
        fin001_passed = amount <= limit
        if amount == int(amount):
            checked_fin001 = f"₹{int(amount):,} against limit of ₹{int(limit):,} for grade {grade}"
        else:
            checked_fin001 = f"₹{amount:,.2f} against limit of ₹{limit:,.2f} for grade {grade}"
    else:
        fin001_passed = False
        if amount == int(amount):
            checked_fin001 = f"₹{int(amount):,}, but no limit found for grade '{grade}'"
        else:
            checked_fin001 = f"₹{amount:,.2f}, but no limit found for grade '{grade}'"
    
    check_fin001 = {
        "rule_id": "FIN-001",
        "name": "Meal expense limit",
        "checked": checked_fin001,
        "passed": fin001_passed
    }
    
    # Step 5: FIN-003 deadline check
    age_days = (today - expense_date).days
    max_age_days = rules["max_age_days"]
    fin003_passed = age_days <= max_age_days
    
    checked_fin003 = f"{age_days} days old, limit is {max_age_days} days"
    
    check_fin003 = {
        "rule_id": "FIN-003",
        "name": "Claim submission deadline",
        "checked": checked_fin003,
        "passed": fin003_passed
    }
    
    # Step 6: FIN-008 duplicate check
    current_vendor_normalized = ' '.join(claim["vendor"].split()).upper()
    current_pair = (current_vendor_normalized, expense_date)
    fin008_passed = current_pair not in earlier_pairs
    
    checked_fin008 = f"{claim['vendor']} on {claim['expense_date']}"
    
    check_fin008 = {
        "rule_id": "FIN-008",
        "name": "Duplicate claim",
        "checked": checked_fin008,
        "passed": fin008_passed
    }
    
    # Step 7: Determine decision and decided_by using priority rules
    if not fin008_passed:
        decision = "refused"
        decided_by = "FIN-008"
    elif not fin003_passed:
        decision = "refused"
        decided_by = "FIN-003"
    elif not fin001_passed:
        decision = "manager_review"
        decided_by = ""
    else:
        decision = "approved"
        decided_by = "AUTO-001"
    
    # Step 8: Build and return result
    checks = [check_fin001, check_fin003, check_fin008]
    
    return {
        "decision": decision,
        "decided_by": decided_by,
        "checks": checks
    }
