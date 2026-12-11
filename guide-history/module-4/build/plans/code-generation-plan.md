# Module 4: Code Generation Plan

## Implementation Steps for `decide_claim()` in `claim_rules.py`

### Step 1: Import datetime
- [x] Add `from datetime import datetime` at the top of the file for date parsing

### Step 2: Parse expense_date from claim
- [x] Parse `claim["expense_date"]` from string "YYYY-MM-DD" to `datetime.date` object
- [x] Store as `expense_date` variable

### Step 3: Build duplicate detection set
- [x] Create empty set `earlier_pairs`
- [x] Loop through `earlier_claims` list
- [x] For each earlier claim, normalize vendor: `' '.join(earlier["vendor"].split()).upper()`
- [x] Parse earlier claim's expense_date string to date object
- [x] Add tuple `(normalized_vendor, date)` to the set
- [x] This set is built once before any checks

### Step 4: Implement FIN-001 meal limit check
- [x] Get `claim["grade"]` and `claim["amount"]`
- [x] Look up grade in `rules["meal_limit"]` dict
- [x] If grade exists and amount <= limit: passed = True
- [x] Otherwise: passed = False
- [x] Format checked string with amount and limit (or "no limit found" if grade missing)
- [x] Create check dict: `{"rule_id": "FIN-001", "name": "Meal expense limit", "checked": "...", "passed": ...}`
- [x] Store in `check_fin001` variable

### Step 5: Implement FIN-003 deadline check
- [x] Calculate age in days: `(today - expense_date).days`
- [x] Get `rules["max_age_days"]` (30)
- [x] If age <= max_age_days: passed = True
- [x] Otherwise: passed = False
- [x] Format checked string with age and limit
- [x] Create check dict: `{"rule_id": "FIN-003", "name": "Claim submission deadline", "checked": "...", "passed": ...}`
- [x] Store in `check_fin003` variable

### Step 6: Implement FIN-008 duplicate check
- [x] Normalize current claim's vendor: `' '.join(claim["vendor"].split()).upper()`
- [x] Create lookup tuple: `(normalized_vendor, expense_date)`
- [x] Check if tuple exists in `earlier_pairs` set
- [x] If NOT in set: passed = True (not a duplicate)
- [x] If in set: passed = False (is a duplicate)
- [x] Format checked string with vendor and date
- [x] Create check dict: `{"rule_id": "FIN-008", "name": "Duplicate claim", "checked": "...", "passed": ...}`
- [x] Store in `check_fin008` variable

### Step 7: Determine decision and decided_by using priority rules
- [x] Check if FIN-008 failed (duplicate): decision = "refused", decided_by = "FIN-008"
- [x] Else if FIN-003 failed (deadline): decision = "refused", decided_by = "FIN-003"
- [x] Else if FIN-001 failed (over limit or no limit): decision = "manager_review", decided_by = ""
- [x] Else all passed: decision = "approved", decided_by = "AUTO-001"

### Step 8: Build and return result
- [x] Create checks list in order: `[check_fin001, check_fin003, check_fin008]`
- [x] Return dict: `{"decision": decision, "decided_by": decided_by, "checks": checks}`

### Step 9: Remove NotImplementedError
- [x] Delete the `raise NotImplementedError(...)` line

## Verification After Implementation

After completing all steps:
- [ ] Run `uv run pytest tests/test_module4.py` - must pass all 11 tests
- [ ] Run `uv run pytest` - must pass all tests including earlier modules
- [ ] Run integration test with RC-14.png
- [ ] Run `uv run check.py` - must pass all checks
