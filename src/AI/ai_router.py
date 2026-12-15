from fastapi import APIRouter,Depends
from sqlalchemy.ext.asyncio.session import AsyncSession
from src.database_model.main import get_db_session
from src.agents.agent import ai_agent
from langchain_core.messages import HumanMessage
from src.User.dependencies import AccessTokenBearer
from .schema import AgentChatRequest
from sse_starlette.sse import EventSourceResponse


ai_router=APIRouter()
access_token_barear=AccessTokenBearer()

@ai_router.post("/chat")

async def agent_chat(data:AgentChatRequest,token:dict=Depends(access_token_barear),session:AsyncSession=Depends(get_db_session)):
    "call langgraph agent"
    result= await ai_agent.ainvoke(
        {"messages":[HumanMessage(content=data.prompt)]},
        config={"configurable": {"session": session}})
    
    
    return {
        "Message":result["messages"][-1].content
    }
    
@ai_router.post("/chat/stream")
async def agent_chat_stream(data:AgentChatRequest,token:dict=Depends(access_token_barear),session:AsyncSession=Depends(get_db_session)):
    "call langgraph agent with streaming"
    
    async def event_generator():
        
        async for  event in ai_agent.astream_events({"messages":[HumanMessage(content=data.prompt)]},
                                  config={"configurable":{"session":session}}, version="v1"):
            #llm token
            if not isinstance(event, dict):
                continue
            event_type=event.get("event")
            if event_type=="on_chat_model_stream":
                chunk=event["data"].get("chunk")
                if chunk and chunk.content:
                    yield{
                    "event":"message",
                    "data":chunk.content
                     }
            #tool start
            elif event["event"]=="on_tool_start":
                yield{
                    "event":"status",
                    "data":f'tool started : {event["name"]}'
                }
            elif event["event"]=="on_tool_end":
                yield{
                    "event":"status",
                    "data":f'tool ended :{event["name"]}'
                }
            # 🔹 Explicit end signal
        yield {
            "event": "done",
            "data": "[END]",
        }
    return EventSourceResponse(event_generator(),media_type="text/event-stream")
            
    
    