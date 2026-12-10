# Requirements Verification Questions - Module 3a

## Question 1: CSV Reading Method
When reading `data/expense_claims.csv`, which approach should the tool use?

**A)** Use Python's built-in `csv` module with `csv.DictReader`  
**B)** Use pandas library to read the CSV  
**C)** Read the file as text and parse manually  
**D)** Other (please describe)

**Recommended:** A - The `csv` module is in the standard library, simple, and matches the pattern of reading structured data without adding dependencies. The file is small enough that pandas would be overkill.

[Answer]:
 Use Python's built-in csv module with csv.DictReader. The CSV is structured data, and this approach avoids unnecessary dependencies.
---

## Question 2: Error Handling for Missing Asker
When `asker_id` is not in the request's `_meta`, what should happen?

**A)** Raise a `ValueError` with message "No asker_id in request"  
**B)** Raise a `RuntimeError` with message "Missing asker"  
**C)** Return an empty list of claims  
**D)** Other (please describe)

**Recommended:** A - A `ValueError` clearly indicates bad input, and the message explicitly names the missing field for debugging. This follows Python conventions for input validation errors.

[Answer]: 
Raise a ValueError with the message "No asker_id in request metadata". The error message must explicitly contain the word "asker" so the regression test can identify it. The tool must read the employee's identity from _meta. It must not accept an employee ID as a tool input because the AI model generates tool inputs, and a user could manipulate the model into passing another employee's ID.



---

## Question 3: Sorting Order
The spec says "newest first". Which field determines this order?

**A)** `expense_date` - when the expense occurred  
**B)** `submitted_on` - when the claim was filed  
**C)** Either works, choose one  
**D)** Other (please describe)

**Recommended:** B - `submitted_on` represents when the claim entered the system, which is what "newest claim" means in a claims workflow. An employee might submit old expenses in one batch, so submission date is the better signal.

[Answer]:Use expense_date to sort claims in descending order (newest first). Do not use submitted_on. The most recent expense should appear first, so an employee asking for their last claim sees the latest expense at the top.

---

## Question 4: Empty Input Model
To ensure the tool accepts no inputs, should we:

**A)** Create an empty Pydantic model: `class GetMyExpenseClaimsInput(BaseModel): pass`  
**B)** Omit the Pydantic model entirely since there are no inputs  
**C)** Use an empty dictionary as the type hint  
**D)** Other (please describe)

**Recommended:** A - Following the pattern from `search_handbook`, each tool should have its own input model class even if empty. This makes the validation explicit and matches the existing code structure.

[Answer]:The model must have no input fields. The tool must not accept an employee ID, date range, or any other user/model-provided arguments. It should identify the employee using asker_id from _meta and return only that employee's claims.

---

## Question 5: Return Format
Each claim should be returned as a dictionary. Which fields should be included?

**A)** All fields from the CSV exactly as they appear  
**B)** All fields except `decided_by` (not relevant to employees)  
**C)** Only the essential fields: `claim_id`, `expense_date`, `vendor`, `amount`, `status`  
**D)** Other (please describe)

**Recommended:** A - Return all fields to avoid making assumptions about what the AI agent might need. The model can decide what to show the user. This follows the principle of providing complete data from the source.

[Answer]:Return every column from data/expense_claims.csv exactly as it appears in the file. Do not omit decided_by or any other field.
The returned claims must preserve these requirements:
Include all CSV columns: claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, and submitted_on.
Keep dates in YYYY-MM-DD format, exactly as stored in the file.
Keep an empty decided_by value empty; do not replace it with null, "N/A", or another value.
Return amounts as whole numbers, as represented in the file, without a ₹ symbol.
Sort claims by expense_date, newest first.

---

## Question 6: Unknown Employee Handling
When the `asker_id` exists but has no claims in the CSV, what should the tool return?

**A)** An empty list `[]`  
**B)** A message: `{"message": "No claims found"}`  
**C)** Raise an error  
**D)** Other (please describe)

**Recommended:** A - An empty list is clean JSON that the agent can handle naturally ("You have no expense claims"). This matches how search tools return empty results.

[Answer]:Return an empty list [] when the employee has no claims or their ID does not appear in the CSV. Do not return an error or a message object for this situation.

---

## Assumptions

1. The `data/expense_claims.csv` file exists and is readable at the path relative to the project root.
2. CSV field names match exactly: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, `submitted_on`.
3. Date fields in the CSV are already in YYYY-MM-DD format and don't need conversion.
4. Amount values are numeric (can be parsed as floats or kept as strings in JSON).
5. The tool will be called through the MCP runtime which handles session management and passes `asker_id` in the meta.
6. Logging should use the `logger` instance already configured in `server.py` with `logger.info()` or similar.
