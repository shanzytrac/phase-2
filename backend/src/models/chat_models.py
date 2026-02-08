from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

# Chat schemas
class ChatMessage(BaseModel):
    message: str
    role: str  # "user" or "assistant"

class ChatRequest(BaseModel):
    message: str
    conversation_id: str = None

class ChatResponse(BaseModel):
    response: str
    conversation_id: str
    messages: List[ChatMessage]