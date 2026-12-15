from pydantic import BaseModel

class AgentChatRequest(BaseModel):
    prompt:str