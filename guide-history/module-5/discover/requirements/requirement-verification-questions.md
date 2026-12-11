# Requirement Verification Questions - Module 5

## Question 1: Token validation approach
When `check_token()` encounters a badly-formed token (missing parts, wrong number of dots, non-hex signature), should it:

A. Return `("invalid", "", "")` immediately without comparing signatures *(Recommended)*  
B. Try to extract parts and compare signatures anyway, returning invalid if extraction fails  
C. Raise an exception to signal programmer error  
D. Other (please describe)

**Why A:** The docstring says to return `("invalid", "", "")` for wrong form. Checking the structure first avoids trying to sign malformed data, and it's safe because there's no secret to leak from a structural check.

[Answer]: Return ("invalid", "", "") immediately for malformed tokens. Validate structure before signature comparison.

---

## Question 2: Expiry boundary
When the current time exactly equals the expiry timestamp (now == expires_at), should the token be considered:

A. Expired (now >= expires_at) *(Recommended)*  
B. Still valid (now < expires_at)  
C. Other (please describe)

**Why A:** The test `test_an_expired_link_is_refused` shows that `make_token("EXP-0035", "reject", NOW, KEY)` checked at time NOW should return `("expired", ...)`. This confirms the boundary: at or after means expired.

[Answer]: A token is expired when now >= expires_at. At the exact expiry time, it is invalid for use.

---

## Question 3: Claim ID and decision validation
Should `check_token()` validate that claim_id matches the pattern `EXP-\d+` and decision is either "approve" or "reject"?

A. Yes, validate both and return invalid if they don't match *(Recommended)*  
B. Only validate the structural format (presence of parts), trust the signature for content  
C. Validate claim_id pattern only, not decision  
D. Other (please describe)

**Why A:** The docstring says "claim IDs look like EXP-0035, the decision is approve or reject" as part of "wrong form" checks. The test file also uses the pattern `EXP-\d+` and only "approve" or "reject" as decisions.

[Answer]: Validate that claim IDs match EXP-\d+ and decisions are either approve or reject.

---

## Question 4: Database error handling in record_decision
If the UPDATE statement in `record_decision()` fails with a database error (locked, constraint violation), should the function:

A. Let the exception propagate to the caller *(Recommended)*  
B. Catch it and return False  
C. Catch it and return True  
D. Other (please describe)

**Why A:** The docstring says the function doesn't commit and that approvals.py manages the transaction. The caller (approvals.py's `decide()`) wraps this in try/except and does ROLLBACK on any exception. Letting it propagate keeps the error handling in one place.

[Answer]: Let database exceptions propagate to approvals.py, where the transaction is rolled back.

---

## Question 5: Signature encoding
When creating the HMAC-SHA256 signature, should the payload be:

A. Encoded as UTF-8 bytes *(Recommended)*  
B. Encoded as ASCII bytes  
C. Used as-is if already bytes  
D. Other (please describe)

**Why A:** The docstring for `sign()` says "HMAC-SHA256 of payload (as UTF-8)", making this explicit. Python's hmac module requires bytes, and UTF-8 is the standard encoding for text.

[Answer]: Encode the payload as UTF-8 bytes before generating the HMAC-SHA256 signature.

---

## Question 6: Row count interpretation
When the guarded UPDATE in `record_decision()` returns a row count of 0, this means:

A. The claim_id doesn't exist, OR the status is not 'manager_review' — either way, return False *(Recommended)*  
B. Only when status is not 'manager_review', return False; check if claim exists separately  
C. Other (please describe)

**Why A:** The docstring says "return True if this click was first," and row count of 1 means first. Row count 0 means the WHERE clause didn't match, so either the claim doesn't exist or it's already been decided. The test `test_a_claim_that_is_not_waiting_is_never_changed` confirms this: even if the claim exists with a different status, return False.

[Answer]: Return True only when one row is updated. Return False when zero rows are updated.

---

## Assumptions

1. **Secret key format:** The key passed to `sign()` and `make_token()` will always be bytes of sufficient length (32 bytes in production, as shown in approvals.py and tests).

2. **Token components are safe strings:** The claim_id, decision, and expiry will not contain dots when passed to `make_token()`, since dots are the delimiter. The existing code (approvals.py) constructs these from controlled sources.

3. **Thread safety not required in these functions:** The database transaction isolation in approvals.py handles concurrent access. These four functions don't need their own locks.

4. **Expiry timestamp is an integer:** The tests and approvals.py use integer seconds-since-epoch. We won't encounter float timestamps.

5. **Signature is lowercase hex:** The docstring and test both specify lowercase hexadecimal characters (0-9, a-f), not uppercase.
