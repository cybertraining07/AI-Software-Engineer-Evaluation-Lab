
import logging

from fastapi import APIRouter, BackgroundTasks, HTTPException, status
from pydantic import BaseModel

from backend.models.task import (
    TaskCreate,
    TaskResponse,
    TaskStatus,
)
from backend.services import task_repository
from backend.services.execution_service import execute_task


logger = logging.getLogger(__name__)

router = APIRouter(prefix="/tasks", tags=["Tasks"])


class TaskStatusUpdate(BaseModel):
    status: TaskStatus


async def run_task_in_background(task_id: str) -> None:
    """
    Execute a saved task in the background and update its status.
    """

    task = task_repository.get_task(task_id)

    if task is None:
        logger.warning("Background task %s no longer exists", task_id)
        return

    try:
        result = await execute_task(task)

        evaluation = result.get("evaluation", {})
        evaluation_status = evaluation.get("status")

        if evaluation_status != "passed":
            task_repository.update_task_status(
                task_id,
                TaskStatus.FAILED,
            )
            logger.warning(
                "Task %s execution finished but evaluation did not pass",
                task_id,
            )
            return

        task_repository.update_task_status(
            task_id,
            TaskStatus.COMPLETED,
        )

        logger.info("Task %s completed successfully", task_id)

    except Exception:
        task_repository.update_task_status(
            task_id,
            TaskStatus.FAILED,
        )

        logger.exception(
            "Background execution failed for task %s",
            task_id,
        )


@router.post(
    "/",
    response_model=TaskResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_new_task(task: TaskCreate):
    return task_repository.create_task(task)


@router.get("/", response_model=list[TaskResponse])
def list_tasks():
    return task_repository.get_all_tasks()


@router.get("/{task_id}", response_model=TaskResponse)
def retrieve_task(task_id: str):
    task = task_repository.get_task(task_id)

    if task is None:
        raise HTTPException(
            status_code=404,
            detail="Task not found",
        )

    return task


@router.post(
    "/{task_id}/execute",
    status_code=status.HTTP_202_ACCEPTED,
)
def execute_saved_task(
    task_id: str,
    background_tasks: BackgroundTasks,
):
    task = task_repository.get_task(task_id)

    if task is None:
        raise HTTPException(
            status_code=404,
            detail="Task not found",
        )

    if task.status == TaskStatus.RUNNING:
        raise HTTPException(
            status_code=409,
            detail="Task is already running",
        )

    task_repository.update_task_status(
        task_id,
        TaskStatus.RUNNING,
    )

    background_tasks.add_task(
        run_task_in_background,
        task_id,
    )

    return {
        "message": "Task accepted for background execution",
        "task_id": task_id,
        "status": TaskStatus.RUNNING.value,
    }


@router.patch(
    "/{task_id}/status",
    response_model=TaskResponse,
)
def change_task_status(
    task_id: str,
    update: TaskStatusUpdate,
):
    task = task_repository.update_task_status(
        task_id,
        update.status,
    )

    if task is None:
        raise HTTPException(
            status_code=404,
            detail="Task not found",
        )

    return task


@router.delete(
    "/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def remove_task(task_id: str):
    deleted = task_repository.delete_task(task_id)

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Task not found",
        )

    return None
