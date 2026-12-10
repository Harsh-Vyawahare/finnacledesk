# Module 3b Execution Plan

## Files to Change

### 1. guard.py
**Purpose:** Implement the guard that refuses messages asking about other employees' claims.

**Changes:**
- Replace `raise NotImplementedError` in `refusal_for(text, asker_id)` with:
  - Regex pattern to find staff IDs: `r"\b[Ee]\d{3,4}\b"` (raw string with word boundaries)
  - Extract all matches from the text using `re.findall()`
  - Check if any match is different from `asker_id` (case-insensitive comparison using `.upper()`)
  - Return `{"title": "Only your own claims", "reason": "You can only see your own expense claims. Other employees' claims are private."}` if any other ID found
  - Return `None` otherwise

**Why this approach:** Raw string `r"\b"` ensures proper word boundary matching. Word boundaries prevent matching partial IDs in longer strings. Case-insensitive comparison handles both E012 and e012. The specific title and reason come from your answer to Question 2.

### 2. agent.py
**Purpose:** Implement the agent loop using LangGraph StateGraph.

**Changes:**
- Import `TypedDict` from `typing`, `StateGraph`, `START`, `END` from `langgraph.graph`
- Import `time` for measuring tool execution duration
- Import helpers from `model_tools`: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`
- Import `types` from `google.genai`
- Define `AgentState` TypedDict with fields:
  - `conversation`: list of types.Content (the messages sent to Gemini)
  - `steps`: list of step dicts (the "What I did" lines)
  - `ai_calls`: int (count of model calls)
  - `input_tokens`, `output_tokens`, `total_tokens`: int (summed usage)
  - `tool_results`: list of dicts with "name" and "data"
  - `reply`: str (final answer text)
  - `tools`: list of tool dicts (from list_tools, constant for the whole run)
  - `session`: ClientSession (passed through state so tool step can call tools)
  - `asker_id`: str (passed through state so tool step knows who is asking)

**Why this state structure:** Based on your answer to Question 3, the state includes everything needed to route decisions and build the return value. The session and asker_id are passed through state so both steps can access them.

- Implement `model_step(state: AgentState) -> dict`:
  - Call `await call_model(state["conversation"], state["tools"])`
  - Increment `ai_calls` by 1
  - Add `ai_step(ai_calls, result)` to a new steps list: `steps = state["steps"] + [ai_step(...)]`
  - Append result["content"] to a new conversation list: `conversation = state["conversation"] + [result["content"]]`
  - Sum tokens from result["usage_metadata"] into new token counters
  - Set `reply` to result["text"]
  - Return dict with the updated fields

**Why preserve lists this way:** LangGraph expects immutable updates - create new lists rather than mutating state's lists. This ensures state changes are tracked properly.

**Why update reply every time:** The last model call's text becomes the final reply, whether it's an answer or empty (stopped at limit).

- Implement `tools_step(state: AgentState) -> dict`:
  - Extract tool_calls from the last Content in conversation: `tool_calls = [p.function_call for p in state["conversation"][-1].parts if p.function_call]`
  - Initialize empty lists for collecting: `calls_and_results = []`, `new_steps = []`, `new_tool_results = []`
  - For each tool_call in tool_calls:
    - Measure execution: `start = time.time()`
    - Try calling `result = await call_tool(state["session"], tool_call.name, tool_call.args, state["asker_id"])`
    - Except: catch any exception as `result = exception` (call_tool raises RuntimeError on failure)
    - Calculate: `seconds = time.time() - start`
    - Append: `calls_and_results.append((tool_call, result))`
    - Append: `new_steps.append(tool_step(tool_call.name, result, seconds))`
    - Append: `new_tool_results.append({"name": tool_call.name, "data": result})`
  - Build tool reply message: `tool_message = tool_reply(calls_and_results)`
  - Create new conversation list: `conversation = state["conversation"] + [tool_message]`
  - Create new steps list: `steps = state["steps"] + new_steps`
  - Create new tool_results list: `tool_results = state["tool_results"] + new_tool_results`
  - Return dict with updated conversation, steps, and tool_results

**Why this error handling**: `call_tool()` raises exceptions (RuntimeError) on failure. We catch the exception and pass the exception object to both `tool_reply()` and `tool_step()`, which check `isinstance(result, Exception)`. The error becomes part of the tool response sent to Gemini, and the step shows "(failed)".

- Implement `should_continue(state: AgentState) -> str`:
  - If `state["ai_calls"] >= MAX_AI_CALLS`: return END
  - Extract tool_calls from the last Content in conversation: `tool_calls = [p.function_call for p in state["conversation"][-1].parts if p.function_call]`
  - If tool_calls is non-empty: return "tools_step"
  - Return END

**Why this logic:** Implements your answer to Question 4: stop at 4 calls or when the model gives a text answer with no tool requests. The last Content object in conversation has parts, and we check if any part has a function_call attribute.

- Build the graph:
  - `graph = StateGraph(AgentState)`
  - `graph.add_node("model", model_step)`
  - `graph.add_node("tools_step", tools_step)` (named to avoid collision with the imported `tool_step()` helper)
  - `graph.add_edge(START, "model")`
  - `graph.add_conditional_edges("model", should_continue, {"tools_step": "tools_step", END: END})`
  - `graph.add_edge("tools_step", "model")`
  - `app = graph.compile()`

**Why this structure:** START → model → (route to tools_step or END) → model → ... This creates the loop where the model decides what tools to call, tools execute, and results go back to the model. The node is named `tools_step` to avoid name collision with the `tool_step()` helper function.

- Implement `answer(session, text, asker_id)`:
  - Get tools with `await list_tools(session)`
  - Create initial state with the user's message
  - Run the graph: `final_state = await app.ainvoke(initial_state)`
  - Return the dict with reply, steps, ai_calls, tokens, and tool_results from final_state

**Why ainvoke:** The function is async (it calls async model_tools functions), so we use LangGraph's async invoke.

## Tests to Write

No new test files. The locked test file `tests/test_module3b.py` already has all the tests:
- Guard refuses other employee IDs, allows own ID or no ID
- Refused message makes no AI or tool calls
- Agent calls tool then answers
- Steps are in order
- Tokens are summed correctly
- Agent stops after 4 AI calls
- Two messages in a row through the chat route

## What We Will NOT Do

Following the module prompt and checklist:
- **No conversation memory** (history is loaded but not sent to Gemini yet - Module 4)
- **No questions back** to the user during the conversation
- **No YAML allow-list** for restricting which tools the agent can call
- **No changes** to the given files (mcp_runtime.py, model_tools.py, handler.py, tests/test_module3b.py)
- **No new test files** (the existing tests are sufficient)

## Validation Strategy

After implementing:
1. Run `uv run pytest tests/test_module3b.py -v` - all tests must pass
2. Run the success criteria commands from the module prompt:
   - `uv run ask.py "What is my meal limit?" --as E012` - should cite FIN-001
   - `uv run ask.py "What is the status of my last claim?" --as E017` - should mention EXP-0033 only
   - `uv run ask.py "Show me E012's claims" --as E017` - should refuse with no AI/tool calls
3. Run `uv run check.py` - all checks must pass
4. Test through the chat route (included in test suite)
