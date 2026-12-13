"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import operator
import time
from typing import Annotated, TypedDict

from google.genai import types
from langgraph.graph import END, StateGraph
from mcp import ClientSession

from model_tools import ai_step, call_model, call_tool, list_tools, tool_reply, tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class State(TypedDict):
    """LangGraph state for the agent loop."""
    conversation: Annotated[list[types.Content], operator.add]
    ai_calls: int
    input_tokens: int
    output_tokens: int
    total_tokens: int
    steps: Annotated[list[dict], operator.add]
    tool_results: Annotated[list[dict], operator.add]
    reply: str
    tool_calls_requested: list  # stores the latest model's tool calls for routing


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
    
    async def model_step(state: State) -> State:
        """Call the AI model and update state."""
        tools = await list_tools(session)
        result = await call_model(state["conversation"], tools)
        
        update = {
            "conversation": [result["content"]],
            "ai_calls": state["ai_calls"] + 1,
            "input_tokens": state["input_tokens"] + result["usage_metadata"]["input_tokens"],
            "output_tokens": state["output_tokens"] + result["usage_metadata"]["output_tokens"],
            "total_tokens": state["total_tokens"] + result["usage_metadata"]["total_tokens"],
            "steps": [ai_step(state["ai_calls"] + 1, result)],
            "tool_calls_requested": result["tool_calls"],
        }
        
        if result["text"]:
            update["reply"] = result["text"]
        
        return update
    
    async def execute_tools_step(state: State) -> State:
        """Execute the requested tools and update state."""
        tool_calls = state["tool_calls_requested"]
        calls_and_results = []
        steps_list = []
        results_list = []
        
        for call in tool_calls:
            start = time.time()
            try:
                result = await call_tool(session, call.name, call.args, asker_id)
                calls_and_results.append((call, result))
                results_list.append({"name": call.name, "data": result})
            except Exception as e:
                calls_and_results.append((call, e))
                result = e
            
            seconds = round(time.time() - start, 2)
            steps_list.append(tool_step(call.name, result, seconds))
        
        reply_content = tool_reply(calls_and_results)
        
        return {
            "conversation": [reply_content],
            "steps": steps_list,
            "tool_results": results_list,
        }
    
    def route_after_model(state: State) -> str:
        """Route to tools if requested and under the call limit, otherwise end."""
        if state["tool_calls_requested"] and state["ai_calls"] < MAX_AI_CALLS:
            return "tools"
        return END
    
    # Build the graph
    graph = StateGraph(State)
    graph.add_node("model", model_step)
    graph.add_node("tools", execute_tools_step)
    graph.set_entry_point("model")
    graph.add_conditional_edges("model", route_after_model, {"tools": "tools", END: END})
    graph.add_edge("tools", "model")
    compiled = graph.compile()
    
    # Initialize and run
    initial_state = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "steps": [],
        "tool_results": [],
        "reply": "",
        "tool_calls_requested": [],
    }
    
    final_state = await compiled.ainvoke(initial_state)
    
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
