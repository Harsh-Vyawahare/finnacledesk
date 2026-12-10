# Module 4: Execution Plan

## Files to Change

### 1. `claim_rules.py` (modify)
Fill in the `decide_claim()` function with the three business rules. This is the only application file that changes in this module.

**Changes:**
- Import `datetime` for date parsing and comparison
- Build a set of normalized (vendor, date) pairs from earlier_claims for duplicate detection
- Implement FIN-001: check claim amount against meal_limit for the employee's grade
- Implement FIN-003: calculate claim age and check against max_age_days (30)
- Implement FIN-008: check if (normalized vendor, expense_date) exists in the duplicate set
- Determine decision and decided_by based on which rules passed/failed and their priority
- Build the checks list with all three checks in order: FIN-001, FIN-003, FIN-008
- Return the result dict

## Tests to Run

### Unit tests
- `uv run pytest tests/test_module4.py` - all 11 locked tests must pass
- `uv run pytest` - all tests including earlier modules must pass

### Integration test
- `uv run ask.py --receipt receipts/RC-14.png --as E012` - read receipt RC-14
- `uv run ask.py "Yes, file it" --as E012` - confirm and file, should show "Approved automatically (AUTO-001)"

### Code quality
- `uv run check.py` - all validation checks must pass

## What We Will Not Do

- **No changes to test files:** The locked test file `tests/test_module4.py` stays as-is
- **No changes to given files:** `claim_decision.py`, `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, and `handler.py` remain unchanged
- **No additional features:** No logging, no validation beyond the three rules, no additional guardrails (those are in claim_decision.py)
- **No extra test file:** The 11 locked tests are comprehensive; we won't add our own tests unless something unexpected comes up

## Implementation Notes

**Vendor normalization approach:** Use `' '.join(vendor.split()).upper()` to collapse multiple spaces and convert to uppercase in a single expression.

**Date parsing:** Use `datetime.datetime.strptime(expense_date, "%Y-%m-%d").date()` to convert string dates to date objects.

**Age calculation:** `(today - expense_date).days` gives the age in calendar days as an integer.

**Check priority for decision:** Evaluate all three rules, but when setting decision/decided_by, check in this order:
1. If FIN-008 failed → refused, "FIN-008"
2. Else if FIN-003 failed → refused, "FIN-003"
3. Else if FIN-001 failed → manager_review, ""
4. Else all passed → approved, "AUTO-001"

**Formatting amounts in checks:** Use f-string with comma separator: `f"₹{amount:,.0f}"` for whole numbers.
