# Execution Plan: Module 5

## Files to change
1. **links.py** — Implement the four functions: `sign()`, `make_token()`, `check_token()`, `record_decision()`

## Files that will NOT change
- `approvals.py` (given, calls our functions)
- `approval_pages.py` (given, web UI)
- `tests/test_module5.py` (locked test file)
- All other project files

## Implementation order

### 1. Import required modules
Add `import hmac`, `import hashlib`, and `import re` at the top of `links.py`. The hmac module provides signature creation and constant-time comparison. The hashlib module provides SHA256. The re module validates the claim_id pattern.

### 2. Implement sign()
Create the HMAC-SHA256 signature:
- Encode the payload string as UTF-8 bytes
- Use `hmac.new(key, payload_bytes, hashlib.sha256)` to create the HMAC
- Call `.hexdigest()` to get lowercase hex string
- Return the 64-character hex string

### 3. Implement make_token()
Assemble the token from its parts:
- Join claim_id, decision, and expires_at with dots: `f"{claim_id}.{decision}.{expires_at}"`
- Call `sign()` on this payload with the key
- Return payload + "." + signature

### 4. Implement check_token()
Validate structure, signature, and expiry:
- Split token by dots; check for exactly 4 parts
- Extract claim_id, decision, expiry_str, provided_signature from the parts
- Validate claim_id matches pattern `^EXP-\d+$` using regex
- Validate decision is "approve" or "reject"
- Validate expiry_str is all digits and signature is 64 hex characters
- If any validation fails, return `("invalid", "", "")`
- Compute expected signature by calling `sign()` on the first three parts joined by dots
- Compare using `hmac.compare_digest(expected_signature, provided_signature)`
- If signatures don't match, return `("invalid", "", "")`
- Convert expiry_str to int and check if `now >= expires_at`
- If expired, return `("expired", claim_id, decision)`
- Otherwise return `("ok", claim_id, decision)`

### 5. Implement record_decision()
Execute the guarded UPDATE:
- Use `cursor = conn.execute("UPDATE claims SET status = ?, decided_by = ? WHERE claim_id = ? AND status = ?", (new_status, "manager", claim_id, "manager_review"))`
- Get the row count: `cursor.rowcount`
- Return `True` if rowcount is 1, `False` if 0
- Do not commit (caller manages transaction)

## Tests to run
1. `uv run pytest tests/test_module5.py` — All 10 tests in the locked test file must pass
2. `uv run pytest` — All tests from earlier modules must still pass
3. `uv run check.py` — Code quality checks must pass

## What we will NOT do
- Change any given files (approvals.py, approval_pages.py, test_module5.py)
- Add logging or print statements
- Modify the database schema
- Create additional files (unless we want an extra test file, which is optional)
- Commit the secret key or print it

## Why this order works
The functions build on each other: `sign()` is used by `make_token()` and `check_token()`. `make_token()` creates what `check_token()` validates. `record_decision()` is independent but needs the database connection established by the tests. Implementing in dependency order means we can test each piece as we build it.
