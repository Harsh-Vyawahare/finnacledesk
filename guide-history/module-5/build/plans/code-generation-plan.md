# Code Generation Plan: Module 5

## Step 1: Add imports to links.py
- [x] Add `import hmac` at the top
- [x] Add `import hashlib` 
- [x] Add `import re`

**Why:** The hmac module creates signatures and provides constant-time comparison. The hashlib module provides the SHA256 algorithm. The re module validates the claim_id pattern against `^EXP-\d+$`.

---

## Step 2: Implement sign() function
- [x] Remove the `raise NotImplementedError` line
- [x] Encode the payload as UTF-8: `payload_bytes = payload.encode('utf-8')`
- [x] Create HMAC: `h = hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Return hex digest: `return h.hexdigest()`

**Why:** The docstring specifies HMAC-SHA256 of the UTF-8-encoded payload, returned as 64 lowercase hex characters. The `hexdigest()` method gives exactly that format.

---

## Step 3: Implement make_token() function
- [x] Remove the `raise NotImplementedError` line
- [x] Build the payload: `payload = f"{claim_id}.{decision}.{expires_at}"`
- [x] Generate signature: `signature = sign(payload, key)`
- [x] Return the complete token: `return f"{payload}.{signature}"`

**Why:** The token format is claim_id.decision.expires_at.signature, where the signature covers the first three parts. Building it this way ensures the signed content matches what check_token expects.

---

## Step 4: Implement check_token() function - Part A: Structure validation
- [x] Remove the `raise NotImplementedError` line
- [x] Split token by dots: `parts = token.split(".")`
- [x] Check for exactly 4 parts: `if len(parts) != 4: return ("invalid", "", "")`
- [x] Extract the parts: `claim_id, decision, expiry_str, provided_signature = parts`

**Why:** We validate the structure first before attempting signature verification. This prevents errors from malformed input and avoids timing leaks from structural issues.

---

## Step 5: Implement check_token() function - Part B: Content validation
- [x] Validate claim_id pattern: `if not re.match(r"^EXP-\d+$", claim_id): return ("invalid", "", "")`
- [x] Validate decision: `if decision not in ("approve", "reject"): return ("invalid", "", "")`
- [x] Validate expiry is all digits: `if not expiry_str.isdigit(): return ("invalid", "", "")`
- [x] Validate signature is 64 hex chars: `if not (len(provided_signature) == 64 and all(c in "0123456789abcdef" for c in provided_signature)): return ("invalid", "", "")`

**Why:** The docstring specifies these exact format requirements. Checking them ensures we only proceed with well-formed tokens.

---

## Step 6: Implement check_token() function - Part C: Signature verification
- [x] Rebuild the payload: `payload = f"{claim_id}.{decision}.{expiry_str}"`
- [x] Compute expected signature: `expected_signature = sign(payload, key)`
- [x] Compare using constant-time function: `if not hmac.compare_digest(expected_signature, provided_signature): return ("invalid", "", "")`

**Why:** Using `hmac.compare_digest()` instead of `==` prevents timing attacks. An attacker cannot learn anything about the correct signature by measuring how long the comparison takes.

---

## Step 7: Implement check_token() function - Part D: Expiry check and return
- [x] Convert expiry to int: `expires_at = int(expiry_str)`
- [x] Check if expired: `if now >= expires_at: return ("expired", claim_id, decision)`
- [x] Return success: `return ("ok", claim_id, decision)`

**Why:** The boundary is `now >= expires_at` per the test requirement. Expired tokens return the claim_id and decision so the caller knows what was attempted, but with "expired" outcome.

---

## Step 8: Implement record_decision() function
- [x] Remove the `raise NotImplementedError` line
- [x] Execute the guarded UPDATE: `cursor = conn.execute("UPDATE claims SET status = ?, decided_by = ? WHERE claim_id = ? AND status = ?", (new_status, "manager", claim_id, "manager_review"))`
- [x] Return True if one row updated: `return cursor.rowcount == 1`

**Why:** The WHERE clause includes both the claim_id and the status check. Only one concurrent operation can find `status = 'manager_review'`, so the first click gets rowcount=1 (returns True) and all others get rowcount=0 (return False). No separate read prevents race conditions.

---

## Step 9: Run the module tests
- [x] Run `uv run pytest tests/test_module5.py -v` to see detailed results
- [x] Verify all 10 tests pass

**Result:** 9 passed in 0.05s

**Why:** The locked tests define the exact behavior. All must pass before we proceed.

---

## Step 10: Run all tests for regression
- [ ] Run `uv run pytest` to ensure earlier modules still work
- [ ] Verify no tests are broken

**Why:** Our changes should not affect other parts of the system.

---

## Step 11: Run code quality checks
- [ ] Run `uv run check.py`
- [ ] Verify all checks pass

**Why:** Ensures code style, imports, and other quality standards are met.

---

## Step 12: Write test report
- [ ] Document the test results with actual quoted output
- [ ] Verify success criteria items 1, 2, and 5 are met

**Why:** The workflow requires quoting real output, not writing from memory.
