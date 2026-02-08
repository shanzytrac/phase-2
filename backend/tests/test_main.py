import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from src.main import app
from src.database import Base, get_db
from src import models, services

# Create test database
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Create tables
Base.metadata.create_all(bind=engine)

# Override get_db for testing
def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)

def test_create_user():
    response = client.post(
        "/users/",
        json={"email": "test@example.com", "password": "password123"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "test@example.com"
    assert "id" in data

def test_get_user():
    # First create a user
    response = client.post(
        "/users/",
        json={"email": "get_test@example.com", "password": "password123"}
    )
    user_id = response.json()["id"]
    
    # Then get the user
    response = client.get(f"/users/{user_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "get_test@example.com"

def test_create_task():
    # First create a user
    response = client.post(
        "/users/",
        json={"email": "task_test@example.com", "password": "password123"}
    )
    user_id = response.json()["id"]
    
    # Create a task for the user
    response = client.post(
        "/tasks/",
        json={
            "title": "Test Task",
            "description": "Test Description",
            "completed": False,
            "owner_id": user_id
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Test Task"
    assert data["description"] == "Test Description"

def test_get_tasks():
    # First create a user
    response = client.post(
        "/users/",
        json={"email": "tasks_test@example.com", "password": "password123"}
    )
    user_id = response.json()["id"]
    
    # Create a task for the user
    client.post(
        "/tasks/",
        json={
            "title": "Test Task 1",
            "description": "Test Description 1",
            "completed": False,
            "owner_id": user_id
        }
    )
    
    # Get tasks for the user
    response = client.get(f"/tasks/?owner_id={user_id}")
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 1
    assert data[0]["title"] == "Test Task 1"