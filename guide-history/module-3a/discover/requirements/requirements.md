# Requirements - Module 3a: Expense Claims Tool

## Goal
Add a new MCP tool `get_my_expense_claims` to the FinnacleDesk server that returns an employee's own expense claims as JSON, sorted newest first by expense date.

## Functional Requirements

### FR1: Tool Declaration
The tool is declared in `finnacle_mcp_server/server.py` using the `@mcp.tool()` decorator following the pattern of the existing `search_handbook` tool.

**Test:** `uv run pytest tests/test_module3a.py::test_the_tool_exists` passes.

### FR2: Zero Input Parameters
The tool accepts no input parameters. A Pydantic input model with no fields enforces this constraint, preventing the AI model from specifying an employee ID or any other filter.

**Test:** `uv run pytest tests/test_module3a.py::test_the_tool_takes_no_inputs` passes, confirming the tool's input schema has no properties.

### FR3: Identity from System Context
The tool reads `asker_id` from the request's `_meta` using `getattr(ctx.request_context.meta, "asker_id", None)`. The meta is an object, not a dictionary. If `asker_id` is missing, the tool raises a `ValueError` with a message containing the word "asker".

**Test:** `uv run pytest tests/test_module3a.py::test_a_call_with_no_asker_is_refused` passes, confirming the error is raised and mentions "asker".

### FR4: Privacy Enforcement
The tool returns only the claims where `employee_id` matches the `asker_id` from meta. An employee sees only their own claims, never another employee's data.

**Test:** `uv run pytest tests/test_module3a.py::test_an_employee_sees_only_their_own_claims` passes, confirming E017 sees only EXP-0033.

### FR5: Data Source and Fields
The tool reads `data/expense_claims.csv` using Python's built-in `csv.DictReader`. It returns all CSV columns exactly as they appear: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, `submitted_on`. Empty fields (like `decided_by` for pending claims) remain empty in the output.

**Test:** `uv run pytest tests/test_module3a.py::test_each_claim_has_the_described_fields` passes, confirming all 9 fields are present and dates are in YYYY-MM-DD format.

### FR6: Sorting Order
Claims are sorted by `expense_date` in descending order (newest first), so the most recent expense appears at the top of the list.

**Test:** `uv run pytest tests/test_module3a.py::test_claims_come_newest_first` passes, confirming E012's claims are ordered EXP-0031 (2026-12-02) before EXP-0027 (2026-11-20).

### FR7: Empty Result Handling
If the `asker_id` does not appear in the CSV or the employee has no claims, the tool returns an empty list `[]`.

**Test:** `uv run pytest tests/test_module3a.py::test_an_unknown_employee_gets_no_claims` passes, confirming E999 gets an empty list.

### FR8: Tool Description
The tool's docstring describes for the AI model: what the tool returns, each field and its format (dates as YYYY-MM-DD, amounts as whole numbers in rupees without the ₹ symbol), and that it takes no input.

**Test:** Manual review of the docstring confirms completeness and clarity for the AI model.

### FR9: Logging and Output
The tool logs to standard error using the existing `logger` instance. Nothing prints to standard output, which would break the MCP protocol.

**Test:** `uv run tools_check.py --as E017` runs without protocol errors and outputs the expected JSON.

## Guardrails

### G1: No Model-Controlled Identity
**What must never happen:** The AI model must never be able to specify which employee's claims to retrieve.

**How code enforces it:** The tool accepts zero input parameters (enforced by an empty Pydantic model). The `asker_id` comes exclusively from `ctx.request_context.meta`, which is set by `mcp_runtime.py` based on the authenticated session, not by the model.

**Test:** `uv run pytest tests/test_module3a.py::test_the_tool_takes_no_inputs` confirms the tool's input schema has no properties.

### G2: Privacy Boundary
**What must never happen:** An employee must never see another employee's expense claims, regardless of how the question is worded.

**How code enforces it:** The tool filters the CSV data to include only rows where `employee_id == asker_id`. No query parameter, no model prompt, and no other mechanism can override this filter.

**Test:** `uv run pytest tests/test_module3a.py::test_an_employee_sees_only_their_own_claims` and `uv run tools_check.py --as E012` both confirm that only the requesting employee's claims are returned.

### G3: Safe Error Handling
**What must never happen:** A missing `asker_id` must not result in returning all claims or silently failing.

**How code enforces it:** When `asker_id` is `None`, the tool immediately raises a `ValueError` before reading the CSV, preventing any data leakage.

**Test:** `uv run pytest tests/test_module3a.py::test_a_call_with_no_asker_is_refused` confirms the error is raised with an appropriate message.

## Success Criteria Summary
1. All 7 tests in `tests/test_module3a.py` pass
2. `uv run tools_check.py --as E017` lists only EXP-0033
3. `uv run tools_check.py --as E012` lists only EXP-0031 and EXP-0027, newest first
4. `uv run check.py` passes all checks
