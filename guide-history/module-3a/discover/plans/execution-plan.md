# Execution Plan - Module 3a: Expense Claims Tool

## Overview
Add the `get_my_expense_claims` tool to the existing MCP server in `finnacle_mcp_server/server.py`. This is a single-file change following the established pattern of the `search_handbook` tool.

## Files to Add or Change

### 1. `finnacle_mcp_server/server.py` (modify)
Add the new tool implementation after the `search_handbook` tool (around line 48, where the comment indicates). The addition includes:

- The `@mcp.tool()` decorated function `get_my_expense_claims` that:
  - Accepts **only** a `ctx: Context` parameter (no model-controlled inputs)
  - Has a comprehensive docstring describing:
    - All 9 returned CSV fields: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, `submitted_on`
    - Date format: `YYYY-MM-DD`
    - Amount format: whole numbers in rupees without the ₹ symbol
    - Empty `decided_by` values remain empty (not replaced with null or "N/A")
    - That the tool takes no input parameters
  - Reads `asker_id` from `ctx.request_context.meta` using `getattr(ctx.request_context.meta, "asker_id", None)`
  - Raises `ValueError("No asker_id in request metadata")` if `asker_id` is `None` (message must contain the word "asker")
  - Opens and reads `data/expense_claims.csv` on every call using `csv.DictReader`
  - Filters rows where `employee_id == asker_id` (exclusive privacy filter)
  - Returns `[]` (empty list) when no matching claims exist
  - Sorts matching results by `expense_date` in descending order (newest first)
  - Returns the filtered and sorted claims as a JSON string using `json.dumps()`
  - Logs the call to stderr using `logger.info()`

**Note:** Follow the existing `search_handbook` pattern. The MCP tool registration must show zero model-controlled input properties in its schema.

**Estimated lines:** ~35-40 lines of code

## Tests to Write

No new test files. All tests already exist in `tests/test_module3a.py` (locked, do not modify).

## Tests to Run

After implementation, run these tests in order:

1. **Unit tests:** `uv run pytest tests/test_module3a.py`
   - Verifies tool exists, accepts no inputs, enforces privacy, sorts correctly, handles errors

2. **Integration test for E017:** `uv run tools_check.py --as E017`
   - Should list only claim EXP-0033

3. **Integration test for E012:** `uv run tools_check.py --as E012`
   - Should list claims EXP-0031 and EXP-0027, in that order

4. **System check:** `uv run check.py`
   - Verifies entire FinnacleDesk setup remains functional

## What We Will Not Do

- **Not changing:** `mcp_runtime.py` (already handles passing `asker_id` in meta)
- **Not changing:** `tests/test_module3a.py` (locked test file)
- **Not changing:** `tools_check.py` (already works for the new tool)
- **Not changing:** `handler.py` (Module 3b will integrate the tool with the agent)
- **Not changing:** Any UI files (the chat page won't use this tool until Module 3b)
- **Not adding:** New dependencies (using only built-in `csv` module and existing imports)
- **Not adding:** Employee validation against `data/employees.csv` (return empty list for unknown IDs)
- **Not adding:** Date parsing or conversion (CSV dates are already in YYYY-MM-DD format)
- **Not adding:** Amount formatting (keep as-is from CSV)

## Implementation Order

1. Add the `get_my_expense_claims` function with the `@mcp.tool()` decorator
2. Write the comprehensive docstring for the AI model:
   - State that it takes no input parameters
   - Describe all 9 returned fields: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, `submitted_on`
   - Specify date format as `YYYY-MM-DD`
   - Specify amounts as whole numbers in rupees without ₹ symbol
   - Note that empty `decided_by` values remain empty
3. Define the function signature with only `ctx: Context` parameter (no model-controlled inputs)
4. Implement asker validation:
   - Read from `ctx.request_context.meta` using `getattr(ctx.request_context.meta, "asker_id", None)`
   - Raise `ValueError("No asker_id in request metadata")` if `None`
5. Add logging statement using `logger.info()`
6. Implement CSV reading logic:
   - Open `data/expense_claims.csv` on every call
   - Use `csv.DictReader` to read all rows
7. Implement filtering logic:
   - Filter rows where `employee_id == asker_id`
   - Collect matching claims into a list
8. Implement sorting:
   - Sort by `expense_date` in descending order (newest first)
9. Return result:
   - Return empty list `[]` if no claims found
   - Return JSON-serialized list using `json.dumps(claims, ensure_ascii=False)`
10. Run all tests and verify success criteria

## Success Criteria

This plan is complete when:
- Only `finnacle_mcp_server/server.py` has been modified
- All 7 tests in `tests/test_module3a.py` pass
- `tools_check.py` outputs correct claims for E017 and E012
- `check.py` passes all checks
- No new files have been created
