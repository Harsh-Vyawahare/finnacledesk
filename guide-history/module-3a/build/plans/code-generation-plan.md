# Code Generation Plan - Module 3a: Expense Claims Tool

## File: `finnacle_mcp_server/server.py`

This plan adds the `get_my_expense_claims` tool immediately after the `search_handbook` tool, starting at line 48 where the comment indicates.

---

### Step 1: Add the tool function declaration
- [x] Add the `@mcp.tool()` decorator
- [x] Define the function signature: `def get_my_expense_claims(ctx: Context) -> str:`
- [x] Ensure it accepts **only** the `ctx: Context` parameter (no model-controlled inputs)

**Why:** This creates the MCP tool with zero input properties in its schema, following the security requirement that the model cannot specify an employee ID.

---

### Step 2: Write the comprehensive docstring
- [x] Start the docstring immediately after the function signature
- [x] State: "Get the expense claims of the employee who is asking."
- [x] Add: "Input: None (the tool takes no parameters)"
- [x] Add: "Returns: a JSON list of expense claims, newest first (sorted by expense_date)"
- [x] List all 9 fields returned:
  - `claim_id` (e.g., EXP-0033)
  - `employee_id` (e.g., E017)
  - `expense_date` (YYYY-MM-DD format, e.g., 2026-12-07)
  - `vendor` (e.g., "The Bay Leaf")
  - `category` (e.g., "client_entertainment")
  - `amount` (whole number in rupees without ₹ symbol, e.g., 4200)
  - `status` (e.g., "pending" or "approved")
  - `decided_by` (approval authority ID, may be empty for pending claims)
  - `submitted_on` (YYYY-MM-DD format)
- [x] Note that empty `decided_by` values remain empty

**Why:** The AI model reads this docstring to understand what the tool returns and how to interpret the data. Clear field descriptions ensure the model can properly present claims to users.

---

### Step 3: Read and validate asker_id from context
- [x] Add: `asker_id = getattr(ctx.request_context.meta, "asker_id", None)`
- [x] Add validation: `if not asker_id:`
- [x] Raise: `raise ValueError("No asker_id in request metadata")`

**Why:** The asker's identity comes from the system (via `_meta`), never from the model. The error message must contain "asker" for the test to verify proper error handling.

---

### Step 4: Add logging statement
- [x] Add: `logger.info("get_my_expense_claims called by %s", asker_id)`

**Why:** Following the pattern from `search_handbook`, logging to stderr (not stdout) allows debugging without breaking the MCP protocol.

---

### Step 5: Open and read the CSV file
- [x] Import `csv` at the top of the file if not already present
- [x] Import `Path` from `pathlib` at the top if not already present
- [x] Add: `csv_path = Path(__file__).parent.parent / "data" / "expense_claims.csv"`
- [x] Add: `with open(csv_path, encoding="utf-8") as f:`
- [x] Add: `reader = csv.DictReader(f)`
- [x] Read all rows into a list (needed for filtering and sorting)

**Why:** Using `csv.DictReader` reads the CSV as dictionaries with field names as keys. The path is relative to the project root. Reading all rows allows filtering and sorting in memory.

---

### Step 6: Filter claims by employee_id
- [x] Create an empty list: `claims = []`
- [x] Loop through the CSV rows: `for row in reader:`
- [x] Filter: `if row["employee_id"] == asker_id:`
- [x] Append matching rows to `claims`

**Why:** This enforces the privacy boundary—only claims where `employee_id` matches the authenticated `asker_id` are included. No other filtering logic exists, preventing data leakage.

---

### Step 7: Sort claims by expense_date descending
- [x] After filtering, sort the list: `claims.sort(key=lambda c: c["expense_date"], reverse=True)`

**Why:** Sorting by `expense_date` descending ensures newest expenses appear first, matching the requirement and test expectations.

---

### Step 8: Return JSON-serialized result
- [x] Add: `return json.dumps(claims, ensure_ascii=False)`

**Why:** The MCP protocol expects a string return. `ensure_ascii=False` preserves Unicode characters in vendor names. Empty lists automatically serialize to `[]`.

---

### Step 9: Verify the implementation location
- [x] Ensure the entire function is added after the `search_handbook` tool
- [x] Ensure it's placed at the comment line "# Module 3a: add the get_my_expense_claims tool below this line."
- [x] Verify no other code in the file is modified

**Why:** Following the execution plan to change only what's necessary and keep the codebase organized.

---

### Step 10: Run all tests
- [ ] Run: `uv run pytest tests/test_module3a.py`
- [ ] Verify all 7 tests pass
- [ ] Run: `uv run tools_check.py --as E017`
- [ ] Verify output shows only EXP-0033
- [ ] Run: `uv run tools_check.py --as E012`
- [ ] Verify output shows EXP-0031 and EXP-0027 in that order
- [ ] Run: `uv run check.py`
- [ ] Verify all checks pass

**Note:** Due to PowerShell output issues, please see TEST_INSTRUCTIONS.md and run these tests manually.

**Why:** These tests verify the tool works correctly, enforces privacy, sorts properly, handles errors, and doesn't break existing functionality.

---

## Checklist Verification

Before marking this stage complete, verify against `checklists/module-3a.md`:

**Code Generation Plan:**
- [ ] The asker is read with `getattr(ctx.request_context.meta, "asker_id", None)`
- [ ] A Pydantic model that accepts no fields checks the input (or no Pydantic model if following the simpler pattern)
- [ ] The tool's description states what it returns, each field format, and that it takes no input
- [ ] The server logs to stderr only
- [ ] `mcp` stays at 1.30.0

**Code and Test Run (to be verified after implementation):**
- [ ] `uv run pytest tests/test_module3a.py`: all passed
- [ ] `uv run tools_check.py --as E017` lists EXP-0033 only
- [ ] `uv run tools_check.py --as E012` lists E012's claims only
- [ ] `uv run check.py`: every line PASS

---

## Imports Required

At the top of `finnacle_mcp_server/server.py`, verify these imports exist (add if missing):
- `import csv` (for CSV reading)
- `from pathlib import Path` (for file path construction)
- `import json` (already present)
- `import logging` (already present)
- `from mcp.server.fastmcp import Context, FastMCP` (already present)

---

## Estimated Code Size

Approximately 35-40 lines of code including:
- 1 line: decorator
- 1 line: function signature  
- 15 lines: docstring
- 3 lines: asker validation
- 1 line: logging
- 5 lines: CSV reading
- 4 lines: filtering
- 1 line: sorting
- 1 line: return
- Plus blank lines for readability

---

## Success Criteria

This plan is complete when:
- All checkboxes above are ticked
- All tests pass with real output quoted
- No code outside `finnacle_mcp_server/server.py` has changed
- The tool enforces privacy (asker sees only their own claims)
- The tool accepts zero model-controlled inputs
