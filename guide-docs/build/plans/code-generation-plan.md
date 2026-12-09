# Code Generation Plan - Module 1

## Implementation Steps

### Step 1: Structure call_gemini() with separate internal retry function
- [x] Keep `call_gemini()` as the public function with the `@traceable` decorator
- [x] Start the timer at the beginning of `call_gemini()` - this executes exactly once per call
- [x] Create an internal helper function `_make_gemini_request()` that contains the actual API call logic
- [x] Apply the `@retry` decorator ONLY to the internal `_make_gemini_request()` function
- [x] Call the internal function from `call_gemini()`, wrapped in try/except
- [x] Calculate duration after the internal function returns (success) or raises (failure after retries)
- **Why:** Tenacity re-executes the entire decorated function on each retry. If we decorate `call_gemini()` itself, the timer resets on every attempt. By separating concerns - `call_gemini()` handles timing and result formatting, `_make_gemini_request()` handles the retryable API call - the timer in the outer function starts exactly once and measures the total time including all retry attempts and waits.

### Step 2: Implement the internal retry function
- [x] Define `_make_gemini_request(message_text, system_instruction)` inside `call_gemini()` or at module level
- [x] Add `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4), reraise=True)` to this internal function
- [x] Use `reraise=True` so that after all retries fail, tenacity re-raises the original exception
- [x] This function contains steps 3-6: create client, call API, extract text, extract and validate tokens
- [x] Return a tuple or dict with the reply text and usage_metadata
- **Why:** By isolating the retryable logic in a separate function, we ensure tenacity only retries the API call itself, not the timing measurement. The `reraise=True` option ensures we can catch the actual API exception in the outer function and convert it to `GeminiAPIError`.

### Step 3: Implement timing in the outer function
- [x] In `call_gemini()`, record `start_time = time.time()` at the very beginning
- [x] This executes exactly once per call to `call_gemini()`, before the internal retry logic runs
- [x] After calling `_make_gemini_request()` (whether it succeeds or raises), calculate `duration = time.time() - start_time`
- **Why:** The outer function is NOT decorated with `@retry`, so it executes exactly once. The timer captures the entire duration from when `call_gemini()` is called until the internal retry process completes (success after 1-3 attempts, or failure after 3 attempts + waits).

### Step 4: Create the Gemini client in the internal function
- [x] Inside `_make_gemini_request()`, create client: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] This uses the API key from `.env` without printing or logging it
- **Why:** The rules specify this exact client constructor. The key comes from the environment and is never exposed. This step runs inside the retried function, so it's attempted up to 3 times if needed.

### Step 5: Call the Gemini API in the internal function
- [x] Inside `_make_gemini_request()`, create the config: `config = types.GenerateContentConfig(system_instruction=system_instruction)`
- [x] Make the API call: `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=config)`
- **Why:** This matches the structure the rules require and the test expects (model, contents, config parameters). This is the core retryable operation.

### Step 6: Extract response text in the internal function
- [x] Inside `_make_gemini_request()`, get the text: `reply_text = response.text if hasattr(response, "text") and response.text else ""`
- [x] Handle missing or empty text by returning empty string
- **Why:** The requirements FR2 say "if the response has no text (empty or missing), return `""`". The handler will display this gracefully.

### Step 7: Extract and validate token counts in the internal function
- [x] Inside `_make_gemini_request()`, check that `response.usage_metadata` exists
- [x] Extract `prompt_token_count`, `candidates_token_count`, `total_token_count`
- [x] If any are missing, raise an exception with a clear message
- [x] Build the usage dict: `{"input_tokens": prompt_token_count, "output_tokens": candidates_token_count, "total_tokens": total_token_count}`
- [x] Return the reply text and usage dict from `_make_gemini_request()`
- **Why:** Guardrail G2 requires accurate counts, never estimates. If metadata is missing, we fail clearly rather than return fake numbers.

### Step 8: Handle success and failure in the outer function
- [x] In `call_gemini()`, wrap the call to `_make_gemini_request()` in try/except
- [x] On success, receive the reply text and usage dict from the internal function
- [x] Calculate `duration = time.time() - start_time` (includes all retry time if any retries occurred)
- [x] Return `{"reply": reply_text, "usage_metadata": usage_dict, "duration": duration}`
- [x] On exception (after 3 failed attempts with `reraise=True`), catch `Exception` and calculate duration
- [x] Raise `GeminiAPIError(f"Gemini API failed after 3 attempts: {str(e)}")`
- **Why:** The outer function orchestrates the call, measures total time, and formats the response. The requirements FR4 say "After 3 failed attempts, raise `GeminiAPIError` with a short message." The handler converts this to a friendly reply. The duration always includes all retry attempts and exponential backoff waits because it's measured in the outer function.

### Step 9: Remove the NotImplementedError
- [x] Delete the line `raise NotImplementedError("Module 1: fill in call_gemini()")`
- **Why:** This placeholder is no longer needed once the function is implemented.

## Code Structure

```python
@traceable(...)
def call_gemini(message_text: str, system_instruction: str) -> dict:
    """..."""
    # Timer starts ONCE - outer function is NOT decorated with @retry
    start_time = time.time()
    
    # Internal function with retry logic
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4), reraise=True)
    def _make_gemini_request():
        # Create client
        client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
        
        # Call API
        config = types.GenerateContentConfig(system_instruction=system_instruction)
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=message_text,
            config=config
        )
        
        # Extract text
        reply_text = response.text if hasattr(response, "text") and response.text else ""
        
        # Extract and validate token counts - NEVER estimate or invent them
        if not hasattr(response, "usage_metadata"):
            raise ValueError("Response missing usage_metadata")
        
        usage = response.usage_metadata
        if not all(hasattr(usage, attr) for attr in ["prompt_token_count", "candidates_token_count", "total_token_count"]):
            raise ValueError("Incomplete usage_metadata")
        
        usage_dict = {
            "input_tokens": usage.prompt_token_count,
            "output_tokens": usage.candidates_token_count,
            "total_tokens": usage.total_token_count
        }
        
        return reply_text, usage_dict
    
    # Call the internal retry function and handle results
    try:
        reply_text, usage_dict = _make_gemini_request()
        
        # Calculate duration AFTER internal function completes (includes all retry time)
        duration = time.time() - start_time
        return {
            "reply": reply_text,
            "usage_metadata": usage_dict,
            "duration": duration
        }
        
    except Exception as e:
        # After 3 retries with reraise=True, tenacity re-raises the original exception
        # Convert it to GeminiAPIError as required
        duration = time.time() - start_time  # Total duration including all 3 attempts + waits
        raise GeminiAPIError(f"Gemini API failed after 3 attempts: {str(e)}")
```

**Key corrections in this structure:**

1. **Correct timer placement:** `start_time = time.time()` is in the outer `call_gemini()` function, which is NOT decorated with `@retry`. This function executes exactly once per call. The timer starts once and is never reset.

2. **Separate retry logic:** The `@retry` decorator is ONLY on the internal `_make_gemini_request()` function. Tenacity retries this internal function up to 3 times, but the outer function (and its timer) runs only once.

3. **Duration measurement:** The duration is calculated in the outer function after the internal retry process completes (either success or failure). This captures all retry attempts and exponential backoff waits.

4. **Retry exhaustion:** With `reraise=True`, tenacity re-raises the original exception (not `RetryError`) after all 3 attempts fail. The outer function catches it with `except Exception` and converts it to `GeminiAPIError`.

5. **Token count extraction:** Directly read from `response.usage_metadata` with validation. If missing, raise an exception rather than inventing values.

6. **Attempt count:** `stop_after_attempt(3)` ensures exactly 3 attempts maximum.

7. **Exponential backoff:** `wait_exponential(multiplier=1, min=1, max=4)` creates waits of approximately 1s, 2s, 4s between attempts.

8. **Preserves @traceable:** The outer `call_gemini()` function keeps the `@traceable` decorator, so LangSmith sees the complete call including all retries and the final duration/tokens.

## Verification After Each Step

- After Step 1-3: Code should compile without syntax errors, timer placement verified
- After Step 4-7: Run `uv run pytest tests/test_module1.py::test_it_returns_the_answer` - should pass
- After Step 8: Run all tests `uv run pytest tests/test_module1.py` - all 6 should pass
- After Step 9: Run full verification (tests, ask.py, check.py)

## Logical Trace of Timer Behavior

**Scenario 1: Three failed attempts**

1. User calls `call_gemini("Hello", "Be brief")`
2. Outer function `call_gemini()` starts, sets `start_time = time.time()` → **T0**
3. Calls `_make_gemini_request()` (attempt 1) → fails with RuntimeError
4. Tenacity waits ~1 second
5. Calls `_make_gemini_request()` (attempt 2) → fails with RuntimeError
6. Tenacity waits ~2 seconds
7. Calls `_make_gemini_request()` (attempt 3) → fails with RuntimeError
8. Tenacity exhausts retries, re-raises RuntimeError with `reraise=True`
9. Outer function catches Exception, calculates `duration = time.time() - start_time` → **T0 + ~3s + call times**
10. Raises `GeminiAPIError("Gemini API failed after 3 attempts: ...")`

**Result:** Duration includes all 3 attempts plus ~3 seconds of waiting. Timer was set only once at T0.

**Scenario 2: Failure then success (2 attempts)**

1. User calls `call_gemini("Hello", "Be brief")`
2. Outer function `call_gemini()` starts, sets `start_time = time.time()` → **T0**
3. Calls `_make_gemini_request()` (attempt 1) → fails with RuntimeError
4. Tenacity waits ~1 second
5. Calls `_make_gemini_request()` (attempt 2) → succeeds, returns (reply_text, usage_dict)
6. Outer function receives the result, calculates `duration = time.time() - start_time` → **T0 + ~1s + call times**
7. Returns `{"reply": "...", "usage_metadata": {...}, "duration": ~1.x}`

**Result:** Duration includes both attempts plus ~1 second wait. Timer was set only once at T0.

**Key insight:** The outer function executes once, sets the timer once. The inner function may execute 1-3 times, but the timer in the outer function never resets.

## Dependencies

**Imports already present in gemini_client.py:**
- `logging`, `os`, `time` (standard library)
- `load_dotenv` from `dotenv`
- `genai` from `google`
- `types` from `google.genai`
- `traceable` from `langsmith`
- `retry`, `stop_after_attempt`, `wait_exponential` from `tenacity`

No new imports needed.

## Checklist Requirements

From module-1.md checklist for Code Generation Plan:

✓ Uses `genai.Client(...).models.generate_content(model=MODEL_NAME, contents=..., config=types.GenerateContentConfig(system_instruction=...))`
✓ Retry allows 3 attempts with exponential wait (`stop_after_attempt(3)` and `wait_exponential`)
✓ The given `@traceable` line stays in place

## Final Verification Against Corrections

**1. Timer starts before the first attempt:** ✓
   - `start_time = time.time()` is in the outer `call_gemini()` function
   - The outer function is NOT decorated with `@retry`, so it executes exactly once
   - The inner `_make_gemini_request()` function is decorated with `@retry` and may execute 1-3 times
   - The timer in the outer function never resets because the outer function never re-executes
   - Quote from code structure: "Timer starts ONCE - outer function is NOT decorated with @retry"

**2. Duration includes retry attempts and waiting periods:** ✓
   - Timer starts in outer function before calling the internal retry function
   - Duration is calculated in outer function after the internal function completes (success or raises)
   - All retry attempts and exponential backoff waits happen between timer start and duration calculation
   - Quote from Step 3: "The timer captures the entire duration from when `call_gemini()` is called until the internal retry process completes (success after 1-3 attempts, or failure after 3 attempts + waits)"
   - Logical trace confirms: 3 failed attempts take ~3s + call times; 1 failure + 1 success takes ~1s + call times

**3. Maximum of three attempts:** ✓
   - Using `stop_after_attempt(3)` in the `@retry` decorator on the internal function
   - Quote from code structure: "`stop_after_attempt(3)` ensures exactly 3 attempts maximum"
   - Logical trace confirms: After 3 failures, tenacity exhausts retries and re-raises

**4. Final failure raises GeminiAPIError, not uncaught RetryError:** ✓
   - Using `reraise=True` in the `@retry` decorator to re-raise the original exception
   - Outer function catches `Exception` (the actual API error after retries) and converts to `GeminiAPIError`
   - Quote from Step 8: "On exception (after 3 failed attempts with `reraise=True`), catch `Exception` and calculate duration. Raise `GeminiAPIError(f'Gemini API failed after 3 attempts: {str(e)}')`"
   - Logical trace confirms: After 3 RuntimeErrors, tenacity re-raises RuntimeError, outer function catches it and raises GeminiAPIError

**5. Actual token counts come from Gemini's usage_metadata:** ✓
   - Reading directly from `response.usage_metadata.prompt_token_count`, `candidates_token_count`, `total_token_count`
   - Raising ValueError if metadata is missing or incomplete
   - Quote from code structure: "Extract and validate token counts - NEVER estimate or invent them"
   - Quote from Step 7: "Guardrail G2 requires accurate counts, never estimates. If metadata is missing, we fail clearly rather than return fake numbers"

**6. Preserves @traceable decorator:** ✓
   - The `@traceable` decorator remains on the outer `call_gemini()` function
   - The inner function has only the `@retry` decorator
   - Quote from code structure: "Preserves @traceable: The outer `call_gemini()` function keeps the `@traceable` decorator, so LangSmith sees the complete call including all retries and the final duration/tokens"
