# Requirement Verification Questions - Module 1

## Question 1: Retry decorator placement
When implementing the retry mechanism with tenacity, where should the `@retry` decorator be placed?

**Options:**
A. On `call_gemini()` itself, wrapping the entire function including timing
B. On an internal helper function that only contains the Gemini API call
C. On both `call_gemini()` and the internal call separately
D. Other (please describe)

**Recommended:** A
**Why:** The docstring says the duration includes retries, so the timer and retry decorator should both wrap the same scope.

[Answer]:A

---

## Question 2: Error handling scope
Which exceptions should trigger a retry, and which should fail immediately?

**Options:**
A. Retry all exceptions (network, rate limits, server errors)
B. Retry only specific Gemini API errors (503, rate limits), fail on others (auth, invalid request)
C. Retry only RuntimeError as the test suggests
D. Other (please describe)

**Recommended:** A
**Why:** The tests use RuntimeError, and the docstring says "if a call fails" without distinguishing error types. A production desk should be forgiving and retry transient issues.

[Answer]:A

---

## Question 3: Response text extraction
When the Gemini response has no text (empty or missing), what should `call_gemini()` return?

**Options:**
A. Return `{"reply": ""}` as the docstring specifies
B. Raise an exception
C. Return a default message like "No response"
D. Other (please describe)

**Recommended:** A
**Why:** The docstring explicitly says `"" if there is none`, and handler.py will handle empty replies gracefully.

[Answer]:A

---

## Question 4: Duration measurement
Should the duration include only the successful API call, or all retry attempts?

**Options:**
A. Only the successful call's time
B. Total time including all retries and waits
C. Average time per attempt
D. Other (please describe)

**Recommended:** B
**Why:** The docstring says "the seconds the call took, including any retries," which is clear: measure from start to finish.

[Answer]:B

---

## Question 5: Token count validation
If the response's `usage_metadata` is missing or incomplete, should the code:

**Options:**
A. Return zeros for missing token counts
B. Raise an exception
C. Use estimates or placeholder values
D. Other (please describe)

**Recommended:** B
**Why:** The rules say "Never estimate or invent them: LangSmith's cost comes from these numbers." Missing metadata means something went wrong; fail clearly rather than report false data.

[Answer]:B

---

## Assumptions

Based on the module prompt, tests, and existing code, I'm assuming:

1. **The `genai.Client` accepts `api_key` directly** in its constructor, as shown in the rules.

2. **The response object has `.text` and `.usage_metadata` attributes** as the test's `SimpleNamespace` mock suggests.

3. **`usage_metadata` has `prompt_token_count`, `candidates_token_count`, and `total_token_count`** as integers.

4. **The `@traceable` decorator should stay above `call_gemini()`** and not be duplicated or moved.

5. **Tenacity's retry decorator integrates with the traceable decorator** without conflicts.

6. **The wait times (1 to 4 seconds exponential) are acceptable** for a local desk answering employee questions.

Please confirm these assumptions or correct any that are wrong.
