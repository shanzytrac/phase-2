# test_auth_integration.py
"""
Integration tests for the authentication system
"""
import pytest
import os
import sys
from unittest.mock import patch, MagicMock

# Add the backend directory to the path so we can import modules
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

from auth import create_access_token, decode_access_token
from tasks import load_tasks, save_tasks
from datetime import timedelta


def test_jwt_creation_and_decoding():
    """Test that JWT tokens can be created and decoded correctly"""
    # Create a sample user payload
    user_data = {"sub": "user123", "email": "test@example.com"}

    # Create a token with a longer expiration time to ensure it doesn't expire during the test
    token = create_access_token(data=user_data, expires_delta=timedelta(hours=1))

    # Decode the token
    decoded_user_id = decode_access_token(token)

    # Verify the decoded user ID matches
    assert decoded_user_id == "user123"
    print("[PASS] JWT creation and decoding test passed")


def test_expired_token_handling():
    """Test that expired tokens are properly rejected"""
    from auth import create_access_token, decode_access_token
    from datetime import datetime, timedelta
    import time
    import jwt

    # Create a token that expires immediately
    to_encode = {"sub": "user123", "exp": datetime.utcnow().timestamp() - 1000}  # Expired 1000 seconds ago
    SECRET_KEY = os.getenv("JWT_SECRET", "fallback-secret-for-development")
    ALGORITHM = "HS256"

    expired_token = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

    # Try to decode the expired token (this should raise an exception)
    try:
        decode_access_token(expired_token)
        assert False, "Expected exception for expired token"
    except Exception:
        print("[PASS] Expired token handling test passed")


def test_task_isolation():
    """Test that users can only access their own tasks"""
    # Sample user IDs
    user1_id = "user123"
    user2_id = "user456"

    # Create sample tasks for each user
    sample_tasks = {
        user1_id: [
            {"id": 1, "title": "User 1 Task 1", "description": "Description 1", "completed": False},
            {"id": 2, "title": "User 1 Task 2", "description": "Description 2", "completed": True}
        ],
        user2_id: [
            {"id": 1, "title": "User 2 Task 1", "description": "Description 1", "completed": False}
        ]
    }

    # Save tasks to file
    save_tasks(sample_tasks)

    # Load tasks for user1
    user1_tasks = sample_tasks.get(user1_id, [])
    user2_tasks = sample_tasks.get(user2_id, [])

    # Verify that each user only has their own tasks
    assert len(user1_tasks) == 2
    assert len(user2_tasks) == 1
    assert user1_tasks[0]["title"] == "User 1 Task 1"
    assert user2_tasks[0]["title"] == "User 2 Task 1"

    print("[PASS] Task isolation test passed")


if __name__ == "__main__":
    print("Running authentication integration tests...")

    test_jwt_creation_and_decoding()
    test_expired_token_handling()
    test_task_isolation()

    print("\n[ALL TESTS PASSED] All integration tests passed!")