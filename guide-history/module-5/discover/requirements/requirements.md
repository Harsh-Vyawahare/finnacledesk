# Requirements: Module 5 - Signed Links and "First Click Wins"

## Goal
Implement four functions in `links.py` that allow the manager to approve or reject expense claims through signed, time-limited links. Two security guarantees are enforced: links cannot be forged or tampered with (via HMAC-SHA256 signatures), and only the first decision on each claim is recorded (via atomic database operations).

## Functional Requirements

### FR1: Generate HMAC-SHA256 signatures
`sign(payload, key)` creates a signature over the payload string using the secret key.
- Uses HMAC-SHA256 with the payload encoded as UTF-8 bytes
- Returns exactly 64 lowercase hexadecimal characters (0-9, a-f)
- **Test:** `test_the_signature_is_hmac_sha256_in_hex` verifies the hex format and that different payloads or keys produce different signatures

### FR2: Create signed tokens
`make_token(claim_id, decision, expires_at, key)` assembles a token from its parts and signs it.
- Format: `claim_id.decision.expires_at.signature`
- The signature covers the first three parts joined by dots
- **Test:** `test_a_good_link_works` checks the token structure and that it validates correctly

### FR3: Validate token structure and signature
`check_token(token, key, now)` verifies a token's format, signature, and expiry.
- Returns `(outcome, claim_id, decision)` where outcome is "ok", "invalid", or "expired"
- Checks structural format first: four parts separated by dots, claim_id matches `EXP-\d+`, decision is "approve" or "reject", expiry is digits, signature is 64 hex characters
- Compares signatures using `hmac.compare_digest()` to prevent timing attacks
- Returns "expired" when `now >= expires_at`, "invalid" for any structural or signature mismatch
- For "invalid", returns empty strings for claim_id and decision
- **Test:** `test_a_changed_letter_is_refused` checks that any altered character is caught; `test_an_expired_link_is_refused` verifies expiry boundary (at or after the time means expired); `test_a_badly_formed_token_is_refused` checks structural validation

### FR4: Record decisions atomically
`record_decision(conn, claim_id, new_status)` updates the claim status only if it's still waiting.
- Executes one guarded UPDATE: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
- Returns True if one row was updated (this click was first), False if zero rows (already decided or doesn't exist)
- Does not commit; `approvals.py` manages the transaction
- **Test:** `test_the_first_click_records_the_decision` verifies the first click succeeds; `test_a_second_click_changes_nothing` confirms the second click returns False and the status stays unchanged; `test_a_claim_that_is_not_waiting_is_never_changed` checks that claims with other statuses are not modified

## Guardrails

### G1: Timing attack protection
Signature comparison uses `hmac.compare_digest()` instead of `==`. This takes constant time regardless of how many characters match, preventing attackers from learning the signature byte-by-byte by measuring comparison time.

### G2: Race condition protection
The "first click wins" logic uses a single database UPDATE with a WHERE clause that includes `status = 'manager_review'`. Two simultaneous clicks cannot both succeed because only one will find the status still set to 'manager_review'. No separate read-then-write means no race condition.

### G3: Transaction isolation
`record_decision()` does not commit. The caller (`approvals.py`) wraps it in a transaction with `BEGIN IMMEDIATE`, performs the update, and either commits on success or rolls back on exception. This keeps the decision and the approval_requests table in sync.

### G4: Key confidentiality
The secret key is never printed, logged, or committed to version control. It lives only in `data/approval.key` (already in `.gitignore`) and is loaded by `approvals.py`, which passes it to these functions.

## Testing Strategy

- **Unit tests in `test_module5.py`**: Test each function in isolation with known inputs and expected outputs, including edge cases (expired tokens, altered characters, concurrent decisions)
- **Integration test via CLI**: `uv run approvals.py list` and `decide` commands exercise the full flow from token creation through validation to database update
- **Regression check**: `uv run pytest` ensures earlier modules still pass
- **Code quality**: `uv run check.py` verifies style and correctness across the project
