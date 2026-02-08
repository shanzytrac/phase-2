from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List

from src.database import engine, Base, SessionLocal
from src import models, services
from auth import JWTBearer, decode_access_token
import os

# Create database tables
try:
    Base.metadata.create_all(bind=engine)
except Exception as e:
    print(f"Warning: Could not connect to database: {e}")
    print("App will run in limited mode without database access")

app = FastAPI(title="Todo API with JWT Authentication")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Dependency to get database session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Include the tasks router
from src.routers import router as tasks_router
app.include_router(tasks_router, prefix="/api/v1", tags=["tasks"])

# Include the chat router
from src.chat import router as chat_router
app.include_router(chat_router, prefix="", tags=["chat"])

# Include the auth router
from src.auth_routes import router as auth_router
app.include_router(auth_router, prefix="/api/v1", tags=["auth"])

@app.get("/")
def read_root():
    return {"message": "Welcome to the Todo API"}

@app.get("/protected", dependencies=[Depends(JWTBearer())])
def protected_route():
    return {"message": "This is a protected route"}