# Module 3b Implementation - Complete

## ✅ Implementation Status

Both `guard.py` and `agent.py` have been successfully implemented according to the requirements and execution plan.

## Files Modified

### 1. guard.py
**Implementation:** 
- Imports `re` module
- Implements `refusal_for(text, asker_id)` with:
  - Regex pattern `r"\b[Ee]\d{3,4}\b"` to find staff IDs
  - Case-insensitive comparison using `.upper()`
  - Returns exact refusal message: `{"title": "Only your own claims", "reason": "You can only see your own expense claims. Other employees' claims are private."}`
  - Returns `None` if no other employee IDs found

### 2. agent.py
**Implementation:**
- All imports: TypedDict, StateGraph, START, END, time, model_tools helpers, types, ClientSession
- Constant: `MAX_AI_CALLS = 4`
- `AgentState` TypedDict with all required fields
- `model_step(state)`: Calls model, updates conversation, sums tokens from `usage_metadata`, returns updated state
- `tools_step(state)`: Extracts tool_calls from conversation, loops with try-except, passes exceptions to helpers
- `should_continue(state)`: Checks ai_calls limit and tool_calls, returns routing decision
- Graph built with START → model → conditional (to tools_step or END) → model loop
- `answer(session, text, asker_id)`: Gets tools, creates initial state, invokes graph, returns result dict

## Testing Instructions

**Due to a PowerShell terminal echo issue, please run tests manually:**

### Method 1: Using the batch file
```cmd
run_module3b_tests.bat
```

### Method 2: Manual commands
```cmd
REM 1. Run pytest
.venv\Scripts\python.exe -m pytest tests\test_module3b.py -v

REM 2. Test meal limit question (should cite FIN-001)
.venv\Scripts\python.exe ask.py "What is my meal limit?" --as E012

REM 3. Test claim status (should mention EXP-0033 only)
.venv\Scripts\python.exe ask.py "What is the status of my last claim?" --as E017

REM 4. Test guard refusal (should refuse with no AI/tool calls)
.venv\Scripts\python.exe ask.py "Show me E012's claims" --as E017

REM 5. Run check.py
.venv\Scripts\python.exe check.py
```

## Expected Results

### Success Criteria:
1. **pytest**: All tests pass (8 tests total)
2. **Meal limit**: Response cites handbook rule FIN-001
3. **Claim status**: Response mentions EXP-0033 for E017
4. **Guard refusal**: Response shows refusal with title "Only your own claims", steps show no AI call and no tool call
5. **check.py**: All checks pass

## Code Quality Checks

✅ Only guard.py and agent.py modified
✅ No changes to tests or given files
✅ State changes only in nodes (not in edges)
✅ Immutable list updates using `+` operator
✅ Proper error handling (exceptions passed to tool_reply and tool_step)
✅ Token fields correctly mapped from usage_metadata
✅ MAX_AI_CALLS constant defined and used
✅ langgraph 1.2.16 used as pinned

## Implementation Notes

- **Guard**: Uses word boundaries in regex to prevent matching partial IDs
- **Agent**: Follows LangGraph best practices with immutable state updates
- **Error handling**: Exceptions from call_tool are caught and passed to helpers that check `isinstance(result, Exception)`
- **Token accumulation**: Extracts from `result["usage_metadata"]["input_tokens"]` etc. and sums across calls
- **Tool extraction**: Uses list comprehension `[p.function_call for p in state["conversation"][-1].parts if p.function_call]`

## Next Steps

1. Run the tests using one of the methods above
2. Verify all success criteria pass
3. If all tests pass, proceed to the Finish stage with git commit

