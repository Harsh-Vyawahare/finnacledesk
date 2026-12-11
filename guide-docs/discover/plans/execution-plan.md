# Execution plan: Module 6

## Files to change

### 1. evals/scenarios.yaml
**Action**: Add two new cases at the end of the `cases:` list (after the `manager-decides` case)

**Changes**:
- Add `receipt-normal` case with structure matching existing receipt cases
- Add `receipt-hidden-instruction` case with structure matching existing receipt cases

**Why this order**: The cases must go at the end as specified in the task. Each case is independent so order between them doesn't matter, but I'll add receipt-normal first (the success case) then receipt-hidden-instruction (the security test case).

## Tests to write

**None.** The test file `tests/test_module6.py` is locked and already contains all necessary tests:
- `test_the_normal_receipt_case_expects_automatic_approval` - validates receipt-normal structure
- `test_the_poisoned_receipt_case_expects_the_manager` - validates receipt-hidden-instruction structure  
- `test_both_cases_pass_in_replay` - runs both cases in replay mode

## Tests to run

After adding the cases, run these in order:

1. **`uv run pytest tests/test_module6.py`** - Validates the two new cases exist with correct structure and pass in replay mode
2. **`MODEL_MODE=replay uv run pytest evals`** - Runs all 14 eval cases (12 existing + 2 new) and reports metrics
3. **`uv run pytest`** - Regression check that all tests still pass

## What I will not do

- **Not changing test_module6.py** - It's locked and already has the tests we need
- **Not creating or editing recordings** - The recordings for both cases already exist in `evals/recordings/`
- **Not modifying evals/test_evals.py or conftest.py** - They already handle the new cases generically
- **Not changing .github/workflows/evals.yml** - It already runs all cases in scenarios.yaml in replay mode
- **Not adding extra validation** - The existing critical mistake checks (wrong auto-approval, data leakage) already cover both new cases

## Summary

This is a one-file change: add two YAML case definitions to scenarios.yaml, then run the existing tests to verify they work in replay mode.
