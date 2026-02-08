from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import JSONResponse
from typing import List
from sqlalchemy.orm import Session
import uuid
from datetime import datetime

from src.database import get_db
from src.models import TaskCreate, TaskUpdate, ChatRequest, ChatResponse, ChatMessage, MessageCreate
from auth import JWTBearer, decode_access_token
from src import services
from src.agent import TodoAgent

router = APIRouter(prefix="/chat", tags=["chat"])

# Initialize the agent
todo_agent = TodoAgent()

def process_natural_language_request(message: str, db: Session, token: str) -> str:
    """
    Process natural language requests using the AI agent
    """
    # Get conversation history to provide context to the agent
    # For now, we'll pass an empty history, but in a real implementation
    # we would fetch the actual conversation history
    
    # Process the request using the agent
    response = todo_agent.process_request(message, db, token)
    return response

@router.post("/conversation")
def chat_endpoint(
    request: ChatRequest, 
    db: Session = Depends(get_db),
    token: str = Depends(JWTBearer())
):
    """
    Main chat endpoint that processes natural language requests
    """
    # Get user ID from token
    user_id = decode_access_token(token)
    
    # Generate or use conversation ID
    conversation_id = request.conversation_id or str(uuid.uuid4())
    
    # Get or create conversation in database
    conversation = services.get_or_create_conversation(db, conversation_id, user_id)
    
    # Add user message to database
    user_message = MessageCreate(
        conversation_id=conversation_id,
        role="user",
        content=request.message
    )
    services.create_message(db, user_message)
    
    # Get conversation history for context
    messages_from_db = services.get_messages_for_conversation(db, conversation_id)
    chat_history = [
        {"role": msg.role, "message": msg.content}
        for msg in messages_from_db
    ]
    
    # Process the natural language request using the AI agent
    try:
        response_text = todo_agent.process_request(request.message, db, token, chat_history)
    except Exception as e:
        response_text = f"Sorry, I encountered an error: {str(e)}"
    
    # Add assistant response to database
    assistant_message = MessageCreate(
        conversation_id=conversation_id,
        role="assistant",
        content=response_text
    )
    services.create_message(db, assistant_message)
    
    # Get all messages for this conversation
    messages_from_db = services.get_messages_for_conversation(db, conversation_id)
    
    # Convert DB messages to ChatMessage objects
    messages = [
        ChatMessage(message=msg.content, role=msg.role)
        for msg in messages_from_db
    ]
    
    return ChatResponse(
        response=response_text,
        conversation_id=conversation_id,
        messages=messages
    )

@router.get("/conversation/{conversation_id}")
def get_conversation(conversation_id: str, db: Session = Depends(get_db), token: str = Depends(JWTBearer())):
    """
    Retrieve conversation history
    """
    user_id = decode_access_token(token)
    
    # Verify that the conversation belongs to the user
    conversation = services.get_conversation(db, conversation_id)
    if not conversation or conversation.user_id != user_id:
        raise HTTPException(status_code=404, detail="Conversation not found")
    
    # Get all messages for this conversation
    messages_from_db = services.get_messages_for_conversation(db, conversation_id)
    
    # Convert DB messages to ChatMessage objects
    messages = [
        ChatMessage(message=msg.content, role=msg.role)
        for msg in messages_from_db
    ]
    
    return ChatResponse(
        response="",
        conversation_id=conversation_id,
        messages=messages
    )