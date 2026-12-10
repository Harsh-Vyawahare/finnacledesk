# Module 3a - Testing Instructions

## Implementation Complete

The `get_my_expense_claims` tool has been implemented in `finnacle_mcp_server/server.py`.

## Please Run These Tests

To verify the implementation, please run the following commands in your terminal:

### 1. Run All Unit Tests
```powershell
uv run pytest tests/test_module3a.py -v
```

**Expected Output:** All 7 tests should PASS
- test_the_tool_exists
- test_an_employee_sees_only_their_own_claims  
- test_claims_come_newest_first
- test_each_claim_has_the_described_fields
- test_the_tool_takes_no_inputs
- test_a_call_with_no_asker_is_refused
- test_an_unknown_employee_gets_no_claims

### 2. Test With E017
```powershell
uv run tools_check.py --as E017
```

**Expected Output:** Should list only 1 claim:
- EXP-0033 (The Bay Leaf, client_entertainment, 4200 rupees)

### 3. Test With E012
```powershell
uv run tools_check.py --as E012
```

**Expected Output:** Should list 2 claims in this order:
1. EXP-0031 (Cafe Aroma, 2026-12-02, 1840 rupees) - newest
2. EXP-0027 (Chai Point, 2026-11-20, 420 rupees) - older

### 4. Run System Check
```powershell
uv run check.py
```

**Expected Output:** All checks should PASS

## What Was Implemented

The tool includes:
- ✓ Zero model-controlled inputs (only `ctx: Context` parameter)
- ✓ Reads `asker_id` from `ctx.request_context.meta` using `getattr()`
- ✓ Raises `ValueError("No asker_id in request metadata")` if asker is missing
- ✓ Reads `data/expense_claims.csv` using Python's built-in `csv.DictReader`
- ✓ Filters claims where `employee_id == asker_id`
- ✓ Sorts by `expense_date` descending (newest first)
- ✓ Returns all 9 CSV fields as JSON
- ✓ Returns empty list `[]` for unknown employees
- ✓ Logs to stderr using `logger.info()`
- ✓ Comprehensive docstring describing all 9 fields and formats

## Implementation Details

**Location:** Lines 51-96 in `finnacle_mcp_server/server.py`

**Security:** The tool enforces privacy by:
1. Accepting NO input parameters from the model
2. Reading employee ID exclusively from system-controlled `_meta`
3. Filtering to return ONLY the asker's own claims

Please run the tests above and let me know the results!
