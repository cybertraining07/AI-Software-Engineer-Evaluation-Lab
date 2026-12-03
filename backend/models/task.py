from datetime import datetime, timezone
from enum import Enum
from uuid import uuid4

from pydantic import BaseModel, Field


class TaskStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class TaskCreate(BaseModel):
    title: str = Field(min_length=3, max_length=150)
    description: str = Field(min_length=10)
    programming_language: str = "python"


class TaskResponse(BaseModel):
    id: str
    title: str
    description: str
    programming_language: str
    status: TaskStatus
    created_at: datetime


def generate_task_id() -> str:
    return str(uuid4())


def current_timestamp() -> datetime:
    return datetime.now(timezone.utc)
