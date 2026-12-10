"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import END, START, StateGraph
from mcp import ClientSession

from model_tools import ai_step, call_model, call_tool, list_tools, tool_reply, tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """State for the agent graph."""
    conversation: list[types.Content]
    steps: list[dict]
    ai_calls: int
    input_tokens: int
    output_tokens: int
    total_tokens: int
    tool_results: list[dict]
    reply: str
    tools: list[dict]
    session: ClientSession
    asker_id: str


async def model_step(state: AgentState) -> dict:
    """Call the model and update conversation and counters."""
    result = await call_model(state["conversation"], state["tools"])
    
    ai_calls = state["ai_calls"] + 1
    step = ai_step(ai_calls, result)
    steps = state["steps"] + [step]
    conversation = state["conversation"] + [result["content"]]
    
    # Sum tokens from this call's usage_metadata
    input_tokens = state["input_tokens"] + result["usage_metadata"]["input_tokens"]
    output_tokens = state["output_tokens"] + result["usage_metadata"]["output_tokens"]
    total_tokens = state["total_tokens"] + result["usage_metadata"]["total_tokens"]
    
    reply = result["text"]
    
    return {
        "conversation": conversation,
        "steps": steps,
        "ai_calls": ai_calls,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "total_tokens": total_tokens,
        "reply": reply,
    }


async def tools_step(state: AgentState) -> dict:
    """Call all requested tools and return results to the model."""
    # Extract tool calls from the last model message
    tool_calls = [p.function_call for p in state["conversation"][-1].parts if p.function_call]
    
    calls_and_results = []
    new_steps = []
    new_tool_results = []
    
    for tool_call in tool_calls:
        start = time.time()
        try:
            result = await call_tool(state["session"], tool_call.name, tool_call.args, state["asker_id"])
        except Exception as e:
            result = e  # Pass exception to tool_reply and tool_step
        seconds = time.time() - start
        
        calls_and_results.append((tool_call, result))
        new_steps.append(tool_step(tool_call.name, result, seconds))
        new_tool_results.append({"name": tool_call.name, "data": result})
    
    # Build the tool reply message for Gemini
    tool_message = tool_reply(calls_and_results)
    conversation = state["conversation"] + [tool_message]
    steps = state["steps"] + new_steps
    tool_results = state["tool_results"] + new_tool_results
    
    return {
        "conversation": conversation,
        "steps": steps,
        "tool_results": tool_results,
    }


def should_continue(state: AgentState) -> str:
    """Route to tools if model requested them and we're under the limit, else end."""
    # Stop if we've reached the maximum AI calls
    if state["ai_calls"] >= MAX_AI_CALLS:
        return END
    
    # Check if the last message has tool calls
    tool_calls = [p.function_call for p in state["conversation"][-1].parts if p.function_call]
    if tool_calls:
        return "tools_step"
    
    return END


# Build the graph
graph = StateGraph(AgentState)
graph.add_node("model", model_step)
graph.add_node("tools_step", tools_step)
graph.add_edge(START, "model")
graph.add_conditional_edges("model", should_continue, {"tools_step": "tools_step", END: END})
graph.add_edge("tools_step", "model")
app = graph.compile()


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    # Get available tools from the MCP server
    tools = await list_tools(session)
    
    # Create the initial user message
    initial_message = types.Content(role="user", parts=[types.Part(text=text)])
    
    # Initialize state
    initial_state: AgentState = {
        "conversation": [initial_message],
        "steps": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
        "reply": "",
        "tools": tools,
        "session": session,
        "asker_id": asker_id,
    }
    
    # Run the graph
    final_state = await app.ainvoke(initial_state)
    
    # Return the result
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
