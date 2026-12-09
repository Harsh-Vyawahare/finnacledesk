# Execution Plan - Module 1

## Files to Change

### 1. `gemini_client.py` (MODIFY)
**What:** Fill in the body of `call_gemini(message_text, system_instruction)`

**Why:** This is the only piece missing. Everything else (handler, server, CLI, tests) already works.

**Changes:**
- Add timing logic (start time before call, end time after, calculate duration)
- Create Gemini client with API key from environment
- Apply `@retry` decorator for automatic retry with exponential backoff
- Call `client.models.generate_content()` with model, contents, and config
- Extract response text (or "" if missing)
- Extract token counts from `usage_metadata`
- Validate that token counts exist (raise exception if missing)
- After all retries fail, catch the exception and raise `GeminiAPIError`
- Return dict with reply, usage_metadata, and duration

**Lines affected:** Approximately lines 30-33 (the function body, currently just `raise NotImplementedError`)

## Tests to Write

No new test files needed. The existing `tests/test_module1.py` has 6 tests that fully cover the requirements:
- `test_it_returns_the_answer`: checks reply field
- `test_it_returns_the_real_token_counts`: checks token counts structure
- `test_it_sends_the_question_and_the_instruction`: checks API call parameters
- `test_it_reports_how_long_the_call_took`: checks duration field
- `test_a_failure_is_retried`: checks retry behavior
- `test_it_gives_up_after_three_attempts`: checks max 3 attempts

These tests are locked and must not be changed.

## What Will NOT Be Done

### Out of scope for Module 1:
- **Conversation history:** The desk loads history in `ask.py` but doesn't send it to Gemini yet. That's Module 3.
- **Image support:** `handler.py` already rejects images politely. Multimodal support is out of scope.
- **Logging improvements:** The existing `logger.info()` calls in handler.py are sufficient for now.
- **Error type discrimination:** We'll retry all exceptions, not just specific ones. Production refinement can come later.
- **Response streaming:** The desk waits for the complete answer. Streaming is not in the requirements.
- **Configuration for retry parameters:** The retry values (3 attempts, 1-4 second waits) are hardcoded as the rules specify.

## Verification Steps

After implementing `call_gemini()`:

1. **Run unit tests:** `uv run pytest tests/test_module1.py` - all 6 tests must pass (live test skipped)
2. **Test with real Gemini:** `uv run ask.py "What is FinnacleDesk?" --as E012` - must print reply with token counts > 0
3. **Full system check:** `uv run check.py` - all 7 checks must pass
4. **Test through web interface:** `POST /api/chat` with test message - must return reply, steps, usage
5. **Verify LangSmith trace:** Check dashboard for trace with model, tokens, cost

## Coordination Notes

**No coordination needed.** This is a single-file change with no dependencies on other developers or external systems. The API key is already in `.env` and LangSmith is already configured.

## Estimated Effort

**One unit of work:** Implement the function body (approximately 25-30 lines of code), run tests, verify.
