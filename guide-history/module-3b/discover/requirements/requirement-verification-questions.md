# Module 3b: Requirement Verification Questions

## Question 1: Staff ID pattern matching
The guard must refuse messages naming another employee's staff ID. Should the pattern matching be:

A. Case-insensitive and match any E followed by digits (e012, E012, E12, E1) ✓ **Recommended**
B. Strict format only: capital E followed by exactly 3 digits (E012)
C. Case-insensitive but require exactly 3 digits (E012, e012)
D. Other (please describe)

**Why A:** The tests show both "E012" and "e012" should be caught, and staff IDs in the data use 3 digits, but partial numbers like "E12" would be unusual in real messages. I recommend matching E or e followed by 2-4 digits to be safe.

[Answer]: Match the letter E, in uppercase or lowercase, followed by exactly three or four digits, as a whole word. For example, E012, e012, and E1234 should be caught. Do not match partial IDs or harmless text.

---

## Question 2: Multiple staff IDs in one message
If a message contains multiple staff IDs (e.g., "Compare E012's claims with E015's"), should the guard:

A. Refuse if ANY mentioned ID is not the asker's ✓ **Recommended**
B. Refuse only if ALL IDs are different from the asker's
C. Refuse only if the FIRST ID mentioned is different
D. Other (please describe)

**Why A:** The guardrail's purpose is to prevent any access to other employees' data, so mentioning even one other ID should trigger refusal.

[Answer]: Refuse the request if ANY mentioned staff ID is different from the authenticated asker's ID. Do not reveal or repeat another employee's staff ID in the refusal.The refusal must have:
Title: "Only your own claims"
Reason: "You can only see your own expense claims. Other employees' claims are private."

---

## Question 3: LangGraph state structure
The agent's StateGraph needs to track the conversation, steps, and usage. Should the state TypedDict include:

A. Only: conversation (list of Contents), steps, ai_calls, tokens ✓ **Recommended**
B. Add: tool_results as a separate field for returning to handler
C. Add: a "stop_reason" field (answered/max_calls/error)
D. Other (please describe)

**Why A:** The return value is built from state at the end. Keeping state minimal (just what the graph needs to decide routing) is cleaner than mixing in output formatting.

[Answer]: The state should keep the conversation, counters (steps, ai_calls, and tokens), tool results, and the final reply. Everything that answer() must return should be built up step by step, so no information is lost or returned out of order.

---

## Question 4: When to stop the agent loop
The agent must stop after 4 AI calls OR when the model gives a text answer. Should the routing edge stop if:

A. ai_calls >= 4 OR (last reply has text and no tool calls) ✓ **Recommended**
B. ai_calls > 4 OR last reply has text (allow answer after 4th call)
C. ai_calls >= 4 always, even if the 4th call is a tool request
D. Other (please describe)

**Why A:** The test expects at most 4 calls. If the 4th call asks for a tool, we stop there (no 5th call to process the tool result). This prevents spending money on a confused model.

[Answer]:   Stop when the model produces a text answer with no tool calls OR when ai_calls reaches 4. The agent must never make a fifth AI call. If the fourth call requests a tool, stop without executing that tool. The given handler.py handles an empty reply by returning "Please contact the Finance team".

---

## Question 5: Tool step error handling
If a tool call fails (e.g., MCP error), should the agent:

A. Pass the error to the model as a tool result, let it try again (within the 4-call limit) ✓ **Recommended**
B. Stop immediately and return an empty reply
C. Skip that tool, continue with other tools in the same batch
D. Other (please describe)

**Why A:** `model_tools.tool_step()` already handles errors (returns them in the step). Gemini can see the error and might ask for a different tool or give up. This is more robust than stopping.

[Answer]: Pass tool errors back to the model as tool results. The existing tool_reply() and tool_step() already handle failed tool calls, allowing the model to decide how to respond.

---

## Question 6: Returning the final answer
When the agent stops (either answered or hit the limit), the return dict should include:

A. reply (text from last model call), steps (in order), ai_calls, tokens, tool_results (name + data) ✓ **Recommended**
B. Same as A, but only return tool_results if they were actually used in the final answer
C. Same as A, plus a "complete" flag (true if answered, false if stopped at limit)
D. Other (please describe)

**Why A:** The tests expect this exact structure. handler.py uses tool_results to add citations from search_handbook. All tool results are relevant even if not explicitly cited.

[Answer]: Return a dictionary containing reply (text from the last model call), steps (in order), ai_calls, tokens, and tool_results (tool name and data). Always include all tool results, even if they were not explicitly used in the final answer, because handler.py uses them to add citations from search_handbook. Do not add a complete flag.

---

## Assumptions

1. **Staff ID format:** The employees.csv file uses IDs like E012, E015, E017 (capital E + 3 digits). Users might type them in lowercase.

2. **LangGraph version:** Using langgraph 1.2.16 as pinned. The StateGraph API uses TypedDict for state, nodes for steps, and conditional edges for routing.

3. **MCP session lifecycle:** The session is passed in and stays alive for the whole agent.answer() call. We don't create or close it.

4. **Gemini's Content objects:** Must be kept in the conversation exactly as returned by call_model(), because Gemini 3 uses internal thought signatures.

5. **Tool calls are batched:** Gemini can ask for multiple tools in one reply. We call them all, return all results together, then go back to the model.

6. **Handler.py integration:** handler.py already wraps the agent in run_with_mcp() and handles errors. The agent just returns the dict; it doesn't catch exceptions.
