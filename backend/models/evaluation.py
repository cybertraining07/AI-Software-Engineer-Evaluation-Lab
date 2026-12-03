from datetime import datetime, timezone
from enum import Enum

from pydantic import BaseModel, Field


class EvaluationStatus(str, Enum):
    PASSED = "passed"
    FAILED = "failed"
    PARTIAL = "partial"


class EvaluationCheck(BaseModel):
    name: str
    passed: bool
    score: float = Field(ge=0, le=100)
    details: str


class EvaluationReport(BaseModel):
    task_id: str
    status: EvaluationStatus
    overall_score: float = Field(ge=0, le=100)
    checks: list[EvaluationCheck]
    summary: str
    duration_seconds: float = Field(ge=0)
    evaluated_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
