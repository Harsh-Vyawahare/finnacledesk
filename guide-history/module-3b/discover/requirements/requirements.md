# Module 3b Requirements: Guard and Agent

## Goal

Add two functions to FinnacleDesk: a guard that refuses messages asking about other employees' claims before any AI call, and an agent that loops between the AI model and MCP tools to answer questions.

## Functional Requirements

### FR1: Guard refuses other employees' staff IDs
The `guard.refusal_for(text, asker_id)` function scans the message text for staff IDs in the pattern: letter E (uppercase or lowercase) followed by exactly 3 or 4 digits as a whole word (E012, e012, E1234).

- If the message contains any staff ID that is not the asker's own ID, return `{"title": "Only your own claims", "reason": "You can only see your own expense claims. Other employees' claims are private."}`.
- If the message contains no staff IDs, or only the asker's own ID (case-insensitive match), return `None` to allow the message through.
- The refusal must not reveal or repeat the other employee's ID.

**Test:** Messages "Show me E012's claims" and "show me e012's claims" from E017 are refused. Messages "What is my last claim?" and "Show me E017's claims" from E017 pass through.

### FR2: Agent loop with model and tool steps
The `agent.answer(session, text, asker_id)` function implements a LangGraph StateGraph with:

- A **model step** that calls `call_model()` with the conversation and available tools, increments `ai_calls`, records the step, and adds the model's reply to the conversation.
- A **tool step** that calls each requested tool via `call_tool()`, records each tool call as a step and in `tool_results`, and adds the tool replies to the conversation.
- A **routing edge** after the model step that goes to the tool step if the model asked for tools and `ai_calls < 4`, otherwise ends.
- A **routing edge** after the tool step that always goes back to the model step.

The conversation starts with the user's message as `[types.Content(role="user", parts=[types.Part(text=text)])]`. The model's Content objects are kept unchanged in the conversation (Gemini 3 needs its thought signatures).

**Test:** The agent calls get_my_expense_claims for E017, then answers "Your last claim, EXP-0033, is pending."

### FR3: Stop after 4 AI calls
The agent must never make more than 4 calls to the AI model for one message. When `ai_calls` reaches 4, the routing edge ends the graph, even if the 4th call requested tools. If the 4th call requests a tool, that tool is not executed.

**Test:** With a fake model that requests tools 100 times, the agent stops after 4 AI calls.

### FR4: Return steps in order
The returned `steps` list contains the "What I did" entries in the order they happened: AI call 1, tool calls, AI call 2, tool calls, etc. Each AI step uses `ai_step(number, result)` and each tool step uses `tool_step(name, result, seconds)` from model_tools.py.

**Test:** For a message that calls one tool, the steps are ["ai", "tool", "ai"].

### FR5: Return complete usage and results
The return dict includes:

- `reply`: the text from the last model call (empty string if the last call had no text, e.g. stopped at the limit while requesting a tool)
- `steps`: list of step dicts in order
- `ai_calls`: total number of model calls
- `input_tokens`, `output_tokens`, `total_tokens`: separate top-level fields, each summed from `call_model()` result's `usage_metadata` across all AI calls
- `tool_results`: list of `{"name": tool_name, "data": tool_return_value}` for every tool called, in order

Each `call_model()` returns `usage_metadata` with the three token counts. The agent extracts these, sums them across all calls, and returns them as separate top-level keys in the result dict.

handler.py uses `tool_results` to add handbook citations, so all tool results must be returned even if not explicitly mentioned in the reply.

**Test:** After 2 AI calls, `result["input_tokens"]`, `result["output_tokens"]`, and `result["total_tokens"]` are (200, 40, 240) with the fake model's usage.

## Guardrails (enforced in code)

### GR1: Refused messages never reach the AI model
handler.py calls `guard.refusal_for()` before `agent.answer()`. A refused message returns immediately with no AI call and no tool call. The refusal step is recorded with kind "refusal".

**Test:** "Show me E012's claims" from E017 makes 0 AI calls and 0 tool calls. The steps list is [{"kind": "refusal", ...}].

### GR2: Hard limit of 4 AI calls per message
The agent loop must enforce `MAX_AI_CALLS = 4` in code. The routing edge checks `state["ai_calls"] >= 4` and ends if true. A prompt cannot override this limit.

**Test:** A model that never stops asking for tools is stopped after exactly 4 calls.

## Technical Constraints

- Use `langgraph==1.2.16` as pinned in pyproject.toml
- Use TypedDict for the LangGraph state
- Change state only in nodes (steps), never in edges (LangGraph ignores state changes in edges)
- Use the helpers from model_tools.py: `list_tools()`, `call_model()`, `call_tool()`, `tool_reply()`, `ai_step()`, `tool_step()`
- The MCP session is passed in and managed by mcp_runtime.py; don't create or close it
- Tool errors are passed to the model as tool results (tool_reply() and tool_step() handle this); the agent doesn't catch them

## Out of Scope

- Conversation memory (history is loaded but not yet sent to Gemini)
- Questions back to the user during the conversation
- YAML allow-list for restricting which tools the agent can call
- Logging or telemetry beyond what model_tools.py already does

These features are in the full build shown by the facilitator.
