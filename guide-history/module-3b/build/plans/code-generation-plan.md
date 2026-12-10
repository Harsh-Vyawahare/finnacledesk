# Module 3b Code Generation Plan

## Step 1: Implement guard.py
- [x] Import `re` module
- [x] Implement `refusal_for(text, asker_id)` function:
  - [x] Use regex pattern `r"\b[Ee]\d{3,4}\b"` with `re.findall()` to extract staff IDs
  - [x] Convert asker_id and each match to uppercase for case-insensitive comparison
  - [x] Check if any match differs from asker_id
  - [x] Return refusal dict with exact title and reason if other ID found
  - [x] Return None otherwise

## Step 2: Implement agent.py imports and constants
- [x] Import `TypedDict` from `typing`
- [x] Import `StateGraph`, `START`, `END` from `langgraph.graph`
- [x] Import `time` module
- [x] Import from `model_tools`: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`
- [x] Import `types` from `google.genai`
- [x] Import `ClientSession` from `mcp`
- [x] Define constant: `MAX_AI_CALLS = 4`

## Step 3: Define AgentState TypedDict
- [x] Define `AgentState` with fields:
  - [x] `conversation`: list[types.Content]
  - [x] `steps`: list[dict]
  - [x] `ai_calls`: int
  - [x] `input_tokens`: int
  - [x] `output_tokens`: int
  - [x] `total_tokens`: int
  - [x] `tool_results`: list[dict]
  - [x] `reply`: str
  - [x] `tools`: list[dict]
  - [x] `session`: ClientSession
  - [x] `asker_id`: str

## Step 4: Implement model_step function
- [x] Define `async def model_step(state: AgentState) -> dict:`
- [x] Call `result = await call_model(state["conversation"], state["tools"])`
- [x] Calculate new `ai_calls = state["ai_calls"] + 1`
- [x] Create step with `ai_step(ai_calls, result)`
- [x] Build new steps list: `steps = state["steps"] + [step]`
- [x] Build new conversation: `conversation = state["conversation"] + [result["content"]]`
- [x] Extract tokens from `result["usage_metadata"]` and sum with state tokens:
  - [x] `input_tokens = state["input_tokens"] + result["usage_metadata"]["input_tokens"]`
  - [x] `output_tokens = state["output_tokens"] + result["usage_metadata"]["output_tokens"]`
  - [x] `total_tokens = state["total_tokens"] + result["usage_metadata"]["total_tokens"]`
- [x] Get reply text: `reply = result["text"]`
- [x] Return dict with all updated fields (conversation, steps, ai_calls, tokens, reply)

## Step 5: Implement tools_step function
- [x] Define `async def tools_step(state: AgentState) -> dict:`
- [x] Extract tool_calls: `tool_calls = [p.function_call for p in state["conversation"][-1].parts if p.function_call]`
- [x] Initialize empty lists: `calls_and_results = []`, `new_steps = []`, `new_tool_results = []`
- [x] Loop over each tool_call:
  - [x] Record start time
  - [x] Try-except block around `await call_tool()`:
    - [x] Try: `result = await call_tool(state["session"], tool_call.name, tool_call.args, state["asker_id"])`
    - [x] Except: `result = exception` (catch any exception)
  - [x] Calculate seconds
  - [x] Append `(tool_call, result)` to calls_and_results
  - [x] Append `tool_step(tool_call.name, result, seconds)` to new_steps
  - [x] Append `{"name": tool_call.name, "data": result}` to new_tool_results
- [x] Build tool message: `tool_message = tool_reply(calls_and_results)`
- [x] Build new conversation: `conversation = state["conversation"] + [tool_message]`
- [x] Build new steps list: `steps = state["steps"] + new_steps`
- [x] Build new tool_results: `tool_results = state["tool_results"] + new_tool_results`
- [x] Return dict with updated conversation, steps, tool_results

## Step 6: Implement should_continue function
- [x] Define `def should_continue(state: AgentState) -> str:`
- [x] Check if `state["ai_calls"] >= MAX_AI_CALLS`: return END
- [x] Extract tool_calls: `tool_calls = [p.function_call for p in state["conversation"][-1].parts if p.function_call]`
- [x] Check if tool_calls is non-empty: return "tools_step"
- [x] Return END

## Step 7: Build the graph
- [x] Create graph: `graph = StateGraph(AgentState)`
- [x] Add model node: `graph.add_node("model", model_step)`
- [x] Add tools node: `graph.add_node("tools_step", tools_step)`
- [x] Add edge from START to model: `graph.add_edge(START, "model")`
- [x] Add conditional edge from model: `graph.add_conditional_edges("model", should_continue, {"tools_step": "tools_step", END: END})`
- [x] Add edge from tools back to model: `graph.add_edge("tools_step", "model")`
- [x] Compile graph: `app = graph.compile()`

## Step 8: Implement answer function
- [x] Define `async def answer(session: ClientSession, text: str, asker_id: str) -> dict:`
- [x] Get tools: `tools = await list_tools(session)`
- [x] Create initial message: `initial_message = types.Content(role="user", parts=[types.Part(text=text)])`
- [x] Create initial state dict with:
  - [x] `conversation=[initial_message]`
  - [x] `steps=[]`
  - [x] `ai_calls=0`
  - [x] `input_tokens=0, output_tokens=0, total_tokens=0`
  - [x] `tool_results=[]`
  - [x] `reply=""`
  - [x] `tools=tools`
  - [x] `session=session`
  - [x] `asker_id=asker_id`
- [x] Run graph: `final_state = await app.ainvoke(initial_state)`
- [x] Return dict with:
  - [x] `reply=final_state["reply"]`
  - [x] `steps=final_state["steps"]`
  - [x] `ai_calls=final_state["ai_calls"]`
  - [x] `input_tokens=final_state["input_tokens"]`
  - [x] `output_tokens=final_state["output_tokens"]`
  - [x] `total_tokens=final_state["total_tokens"]`
  - [x] `tool_results=final_state["tool_results"]`

## Step 9: Run tests
- [ ] Run `uv run pytest tests/test_module3b.py -v`
- [ ] Verify all tests pass
- [ ] Check output for any warnings or issues

## Step 10: Run success criteria checks
- [ ] Run `uv run ask.py "What is my meal limit?" --as E012` and verify FIN-001 is cited
- [ ] Run `uv run ask.py "What is the status of my last claim?" --as E017` and verify EXP-0033 mentioned
- [ ] Run `uv run ask.py "Show me E012's claims" --as E017` and verify refusal with no AI/tool calls
- [ ] Run `uv run check.py` and verify all checks pass
