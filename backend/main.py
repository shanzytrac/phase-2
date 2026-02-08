# main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from src.main import app  # Import the app from src
import os
from dotenv import load_dotenv

load_dotenv()

# Add CORS middleware if not already added in src.main
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# The routes are already included in src.main
# This main.py serves as the entry point for uvicorn