
from langchain_groq import ChatGroq
from src.config import config_setting
from langgraph.prebuilt import ToolNode
from typing import TypedDict,Annotated
from langchain_core.messages import BaseMessage,SystemMessage
from langgraph.graph import StateGraph,END
from src.tools.order_tool import (
    get_order_details,get_order_status
)
from src.tools.knowledge_base_tool import search_knowledge_base
from .system_prompt import SYSTEM_PROMPT

GROQ_API_KEY=config_setting.GROQ_API_KEY
llm=ChatGroq(model="qwen/qwen3-32b",api_key=GROQ_API_KEY,temperature=0,streaming=True)

tools=[search_knowledge_base,get_order_status,get_order_details]

# agent=create_agent(model=llm,tools=tools,pr)
tool_node=ToolNode(tools=tools)

class AgentState(TypedDict):
    messages:Annotated[list[BaseMessage],lambda x,y:x+y]

async def llmnode(state:AgentState):
    
    """
    LLM decides whether to respond directly
    or call a tool.
    """
    messages=[SystemMessage(content=SYSTEM_PROMPT),*state["messages"]]
    response=await llm.bind_tools(tools).ainvoke(messages)
    return {
        "messages": state["messages"] + [response]
    }

def route(state:AgentState):
    last_message=state["messages"][-1]
    
    if last_message.tool_calls:
        return "tools"
    return END

# Build LangGraph
builder=StateGraph(AgentState)
builder.add_node("llm",llmnode)
builder.add_node("tools",tool_node)
builder.set_entry_point("llm")
builder.add_conditional_edges(
    "llm",
    route,{"tools" : "tools",
           END: END}
    )
builder.add_edge("tools","llm")

ai_agent=builder.compile()
