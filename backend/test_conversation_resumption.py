"""
Test script to verify conversation resumption after restart
"""
import asyncio
import uuid
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from src.database import Base, Conversation, Message
from src.models import MessageCreate
from src import services

def test_conversation_resumption():
    """Test that conversation can be resumed after restart"""
    print("Setting up test database...")
    
    # Create a test database
    DATABASE_URL = "sqlite:///./test_todo_app.db"
    engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()
    
    # Create a test conversation
    conversation_id = str(uuid.uuid4())
    # Using user_id=1 as a placeholder for the test
    conversation = services.create_conversation(db, conversation_id, user_id=1)
    
    # Add some messages to the conversation
    message1 = MessageCreate(
        conversation_id=conversation_id,
        role="user",
        content="I need to buy groceries"
    )
    services.create_message(db, message1)
    
    message2 = MessageCreate(
        conversation_id=conversation_id,
        role="assistant",
        content="Sure, I've created a task for buying groceries."
    )
    services.create_message(db, message2)
    
    db.close()
    
    print(f"Created conversation with ID: {conversation_id}")
    
    # Simulate application restart by creating a fresh database session
    engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()
    
    try:
        # Verify the conversation exists
        conversation = services.get_conversation(db, conversation_id)
        assert conversation is not None, "Conversation should exist"
        print("[PASS] Conversation exists in database")
        
        # Verify the messages exist
        messages = services.get_messages_for_conversation(db, conversation_id)
        assert len(messages) == 2, f"Expected 2 messages, got {len(messages)}"
        print("[PASS] Messages exist in database")
        
        # Verify the content of messages
        assert messages[0].content == "I need to buy groceries"
        assert messages[0].role == "user"
        assert messages[1].content == "Sure, I've created a task for buying groceries."
        assert messages[1].role == "assistant"
        print("[PASS] Message content is correct")
        
        # Verify that the conversation belongs to the right user
        assert conversation.user_id == 1, "Conversation should belong to user with ID 1"
        print("[PASS] Conversation belongs to the correct user")
        
        print("\n[SUCCESS] All tests passed! Conversation resumption works correctly.")
        print("The conversation state is preserved in the database and can be retrieved after restart.")
        
    except AssertionError as e:
        print(f"\n[FAIL] Test failed: {e}")
        return False
    except Exception as e:
        print(f"\n[ERROR] Unexpected error: {e}")
        return False
    finally:
        db.close()
    
    return True

if __name__ == "__main__":
    success = test_conversation_resumption()
    if success:
        print("\nThe AI-powered Todo chatbot successfully maintains conversation state across restarts.")
        print("This fulfills the Phase-III requirement for stateless operation with database persistence.")
    else:
        print("\nTests failed. Please check the implementation.")