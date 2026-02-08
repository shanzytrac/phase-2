# tasks.py
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from typing import List, Optional
from auth import JWTBearer, decode_access_token
import json
import os

router = APIRouter(prefix="/tasks", tags=["tasks"])

# Simple in-memory storage for demo purposes
# In a real application, this would be replaced with a database
TASKS_FILE = "tasks.json"

def load_tasks():
    if os.path.exists(TASKS_FILE):
        with open(TASKS_FILE, "r") as f:
            return json.load(f)
    return {}

def save_tasks(tasks):
    with open(TASKS_FILE, "w") as f:
        json.dump(tasks, f)

class Task(BaseModel):
    id: Optional[int] = None
    title: str
    description: str
    completed: bool = False

class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    completed: Optional[bool] = None

@router.post("/", response_model=Task)
async def create_task(task: Task, token: str = Depends(JWTBearer())):
    user_id = decode_access_token(token)

    tasks = load_tasks()
    if user_id not in tasks:
        tasks[user_id] = []

    # Generate new ID
    new_id = max([t.get('id', 0) for t in tasks[user_id]], default=0) + 1

    new_task = task.dict()
    new_task['id'] = new_id

    tasks[user_id].append(new_task)
    save_tasks(tasks)

    return new_task

@router.get("/", response_model=List[Task])
async def get_tasks(token: str = Depends(JWTBearer())):
    user_id = decode_access_token(token)

    tasks = load_tasks()
    user_tasks = tasks.get(user_id, [])

    return user_tasks

@router.get("/{task_id}", response_model=Task)
async def get_task(task_id: int, token: str = Depends(JWTBearer())):
    user_id = decode_access_token(token)

    tasks = load_tasks()
    user_tasks = tasks.get(user_id, [])

    for task in user_tasks:
        if task['id'] == task_id:
            return task

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Task not found"
    )

@router.put("/{task_id}", response_model=Task)
async def update_task(task_id: int, task_update: TaskUpdate, token: str = Depends(JWTBearer())):
    user_id = decode_access_token(token)

    tasks = load_tasks()
    user_tasks = tasks.get(user_id, [])

    for i, task in enumerate(user_tasks):
        if task['id'] == task_id:
            updated_task = task.copy()
            for field, value in task_update.dict(exclude_unset=True).items():
                updated_task[field] = value

            user_tasks[i] = updated_task
            save_tasks(tasks)
            return updated_task

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Task not found"
    )

@router.delete("/{task_id}")
async def delete_task(task_id: int, token: str = Depends(JWTBearer())):
    user_id = decode_access_token(token)

    tasks = load_tasks()
    user_tasks = tasks.get(user_id, [])

    for i, task in enumerate(user_tasks):
        if task['id'] == task_id:
            del user_tasks[i]
            save_tasks(tasks)
            return {"message": "Task deleted successfully"}

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Task not found"
    )