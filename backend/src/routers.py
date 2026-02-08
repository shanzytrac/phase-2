from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from src import models, services
from src.database import get_db
from auth import JWTBearer, decode_access_token

router = APIRouter()

@router.post("/tasks/", response_model=models.Task)
def create_task(task: models.TaskCreate, db: Session = Depends(get_db), token: str = Depends(JWTBearer())):
    user_id = decode_access_token(token)
    return services.create_task(db=db, task=task, owner_id=user_id)

@router.get("/tasks/", response_model=List[models.Task])
def read_tasks(skip: int = 0, limit: int = 100, db: Session = Depends(get_db), token: str = Depends(JWTBearer())):
    user_id = decode_access_token(token)
    tasks = services.get_tasks(db=db, owner_id=user_id, skip=skip, limit=limit)
    return tasks

@router.get("/tasks/{task_id}", response_model=models.Task)
def read_task(task_id: int, db: Session = Depends(get_db), token: str = Depends(JWTBearer())):
    user_id = decode_access_token(token)
    task = services.get_task(db=db, task_id=task_id)
    if task is None or task.owner_id != user_id:
        raise HTTPException(status_code=404, detail="Task not found")
    return task

@router.put("/tasks/{task_id}", response_model=models.Task)
def update_task(task_id: int, task_update: models.TaskUpdate, db: Session = Depends(get_db), token: str = Depends(JWTBearer())):
    user_id = decode_access_token(token)
    task = services.get_task(db=db, task_id=task_id)
    if task is None or task.owner_id != user_id:
        raise HTTPException(status_code=404, detail="Task not found")
    
    updated_task = services.update_task(db=db, task_id=task_id, task_update=task_update)
    if updated_task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return updated_task

@router.delete("/tasks/{task_id}")
def delete_task(task_id: int, db: Session = Depends(get_db), token: str = Depends(JWTBearer())):
    user_id = decode_access_token(token)
    task = services.get_task(db=db, task_id=task_id)
    if task is None or task.owner_id != user_id:
        raise HTTPException(status_code=404, detail="Task not found")
    
    success = services.delete_task(db=db, task_id=task_id)
    if not success:
        raise HTTPException(status_code=404, detail="Task not found")
    return {"message": "Task deleted successfully"}