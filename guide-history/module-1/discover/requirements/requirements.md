# Requirements - Module 1: The Gemini Call

## Goal
Implement `call_gemini(message_text, system_instruction)` to send a question to Google's Gemini API and return the answer with accurate token counts. The function must retry when Gemini is busy and report the real usage numbers that LangSmith uses to calculate costs.

## Functional Requirements

### FR1: Call Gemini API with message and system instruction
- Use `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))` to create a client
- Call `client.models.generate_content()` with:
  - `model=MODEL_NAME` (gemini-3.5-flash-lite)
  - `contents=message_text` (the user's question)
  - `config=types.GenerateContentConfig(system_instruction=system_instruction)` (the desk's persona)
- **Test:** The test `test_it_sends_the_question_and_the_instruction` verifies the model, contents, and config are passed correctly.

### FR2: Return the response text
- Extract the answer from `response.text`
- If the response has no text (empty or missing), return `""` for the reply field
- **Test:** The test `test_it_returns_the_answer` checks that `result["reply"]` contains the text from Gemini.

### FR3: Return accurate token counts
- Read token counts from `response.usage_metadata`:
  - `prompt_token_count` → `input_tokens`
  - `candidates_token_count` → `output_tokens`
  - `total_token_count` → `total_tokens`
- Never estimate or invent token counts; they must come directly from Gemini's response
- If `usage_metadata` is missing or incomplete, raise an exception rather than returning fake numbers
- **Test:** The test `test_it_returns_the_real_token_counts` verifies the counts match what Gemini reports.

### FR4: Retry failed calls up to 3 times
- Use tenacity's `@retry` decorator on `call_gemini()` itself
- Configure with `stop_after_attempt(3)` (try at most 3 times total)
- Configure with `wait_exponential(multiplier=1, min=1, max=4)` (wait 1s, 2s, 4s between attempts)
- Retry all exceptions (network errors, rate limits, server overload)
- After 3 failed attempts, raise `GeminiAPIError` with a short message
- **Test:** `test_a_failure_is_retried` checks that one failure leads to a second attempt. `test_it_gives_up_after_three_attempts` verifies exactly 3 attempts are made before raising `GeminiAPIError`.

### FR5: Measure and report call duration
- Measure the total time from start to finish, including all retries and waits
- Return the duration in seconds as a float
- **Test:** The test `test_it_reports_how_long_the_call_took` checks that `result["duration"]` is a number >= 0.

### FR6: Return a dictionary with three keys
The function returns:
```python
{
    "reply": str,              # the answer text, "" if none
    "usage_metadata": {        # token counts from Gemini
        "input_tokens": int,
        "output_tokens": int,
        "total_tokens": int
    },
    "duration": float          # seconds including retries
}
```
**Test:** All tests verify this structure.

## Guardrails

### G1: API key security
- **What must never happen:** The Gemini API key must never be printed to stdout, logged, or written into any file.
- **How code enforces it:** The key is read from `.env` using `os.getenv("GEMINI_API_KEY")` only. No print, log, or file write statements mention the key.
- **Test:** The finish stage runs `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` on staged files to verify no keys are committed.

### G2: Accurate cost reporting
- **What must never happen:** Token counts must never be estimated, guessed, or invented. LangSmith's cost calculations depend on these numbers being accurate.
- **How code enforces it:** Token counts are read directly from `response.usage_metadata`. If the metadata is missing or incomplete, the code raises an exception rather than returning fake values.
- **Test:** `test_it_returns_the_real_token_counts` verifies the exact counts from the mock response are returned. Manual testing with `ask.py` shows real token counts > 0.

### G3: No modification of given code
- **What must never happen:** The given files must not be changed: `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, the locked test file `tests/test_module1.py`, the imports and decorators in `gemini_client.py`, and the library versions in `pyproject.toml`.
- **How code enforces it:** Only the body of `call_gemini()` is implemented. The `@traceable` decorator stays in place.
- **Test:** Visual inspection during code review. The execution plan explicitly lists only `gemini_client.py` as changing.

## How Requirements Will Be Tested

1. **Unit tests with fake Gemini:** `uv run pytest tests/test_module1.py` runs 6 tests that use a fake Gemini client. No API key needed. All 6 must pass.

2. **CLI test with real Gemini:** `uv run ask.py "What is FinnacleDesk?" --as E012` calls the real Gemini API and prints the response JSON. The `usage` field must show token counts > 0.

3. **Full system check:** `uv run check.py` runs 7 checks including calling Gemini, the handler function, and the web endpoints. All 7 must pass.

4. **LangSmith trace:** After a successful call, check the LangSmith dashboard to verify the trace shows the model name, token counts, and calculated cost.

5. **Key safety:** Before commit, `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` must find nothing.
