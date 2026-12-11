# Module 4: Requirements

## Goal

Implement the `decide_claim()` function in `claim_rules.py` to approve, refuse, or escalate expense claims based on three financial control rules. The function must be pure Python—no AI calls, no file access, no database queries—so it can't be manipulated by prompt injection attacks.

## Functional Requirements

### FR1: Meal Limit Check (FIN-001)
The claim amount must be at or below the meal limit for the employee's grade. Grades 1, 2, and 3 have limits of ₹1,500, ₹2,000, and ₹2,500 respectively.
- **Pass:** amount <= limit for the grade
- **Fail:** amount > limit → manager_review with decided_by ""
- **Unknown grade:** grade not in meal_limit dict or empty string → manager_review with decided_by ""

**Test:** `test_exactly_at_the_meal_limit_passes`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_the_limit_depends_on_the_grade`, `test_no_known_limit_for_the_grade_goes_to_the_manager`

### FR2: Deadline Check (FIN-003)
The expense must be at most 30 calendar days old, calculated from today's date (passed as an argument).
- **Pass:** (today - expense_date).days <= 30
- **Fail:** age > 30 days → refused with decided_by "FIN-003"
- Dates must be compared as `datetime.date` objects, never as strings

**Test:** `test_thirty_days_old_passes`, `test_thirty_one_days_old_is_refused_by_fin_003`

### FR3: Duplicate Check (FIN-008)
The claim is a duplicate if another claim from the same employee has the same vendor and expense_date. Vendor comparison ignores capitalization and extra spaces ("Cafe  Aroma" matches "CAFE AROMA").
- **Pass:** no matching (vendor, date) pair in earlier_claims
- **Fail:** duplicate found → refused with decided_by "FIN-008"
- Implementation must build a set of normalized (vendor, date) pairs once for O(1) lookup

**Test:** `test_a_duplicate_is_refused_by_fin_008`, `test_same_vendor_on_another_day_is_not_a_duplicate`

### FR4: Decision Priority
When multiple rules fail, the decision follows this priority:
1. Duplicate (FIN-008) wins over all other failures
2. Deadline (FIN-003) is second priority
3. Meal limit or unknown grade → manager_review

Only claims passing all three rules are approved with decided_by "AUTO-001".

**Test:** `test_a_duplicate_wins_over_the_deadline`, `test_a_claim_that_passes_all_three_rules_is_approved`

### FR5: Result Structure
Return a dict with:
- `decision`: "approved", "refused", or "manager_review"
- `decided_by`: "AUTO-001" for approved, "FIN-003" or "FIN-008" for refused, "" for manager_review
- `checks`: list of three check dicts in order [FIN-001, FIN-003, FIN-008], each with:
  - `rule_id`: the rule identifier
  - `name`: human-readable rule name
  - `checked`: plain text explaining what was compared (e.g., "₹2,600 against limit of ₹2,500")
  - `passed`: boolean

**Test:** `test_each_check_says_what_was_compared`

## Guardrails

**G1: No external dependencies**  
The function must not call any AI model, read files, query databases, or access the system clock. Everything it needs arrives as arguments. This makes it impossible for an attacker to inject prompts through receipt text.

**Enforcement:** The function signature has no default arguments and accesses no global state. Tests run with mocked data only.

**G2: Conservative escalation**  
Anything not clearly fine goes to manager_review, never to automatic approval. This includes claims over the limit, claims from employees with unknown grades, and any edge cases.

**Enforcement:** Code explicitly checks for grade in meal_limit dict. Any missing data or rule failure that isn't a clear refusal becomes manager_review.

**G3: Deterministic duplicate detection**  
Duplicate checking must be fast and consistent. Build the lookup set once at function start, normalize all vendors the same way, and use set membership for O(1) lookups.

**Enforcement:** Create the set before checking any claim. Vendor normalization uses `str.upper()` and `' '.join(vendor.split())` applied consistently.

## How Requirements Are Tested

- **Unit tests:** `tests/test_module4.py` has 11 locked tests covering all three rules, edge cases, priority order, and result structure
- **Integration test:** File RC-14.png through the ask.py CLI, confirm it approves automatically
- **Regression:** `uv run pytest` must pass all earlier module tests
- **Code quality:** `uv run check.py` validates formatting and type hints
