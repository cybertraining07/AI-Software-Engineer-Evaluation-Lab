from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel

from backend.models.task import TaskCreate, TaskResponse, TaskStatus
from backend.services import task_repository

router = APIRouter(prefix="/tasks", tags=["Tasks"])


class TaskStatusUpdate(BaseModel):
    status: TaskStatus


@router.post("/", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
def create_new_task(task: TaskCreate):
    return task_repository.create_task(task)


@router.get("/", response_model=list[TaskResponse])
def list_tasks():
    return task_repository.get_all_tasks()


@router.get("/{task_id}", response_model=TaskResponse)
def retrieve_task(task_id: str):
    task = task_repository.get_task(task_id)

    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")

    return task


@router.patch("/{task_id}/status", response_model=TaskResponse)
def change_task_status(task_id: str, update: TaskStatusUpdate):
    task = task_repository.update_task_status(task_id, update.status)

    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")

    return task


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_task(task_id: str):
    deleted = task_repository.delete_task(task_id)

    if not deleted:
        raise HTTPException(status_code=404, detail="Task not found")

    return None
