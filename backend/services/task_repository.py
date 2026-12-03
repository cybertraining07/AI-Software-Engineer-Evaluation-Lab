from backend.models.task import (
    TaskCreate,
    TaskResponse,
    TaskStatus,
    generate_task_id,
    current_timestamp,
)
from backend.services.database import get_connection


def create_task(task: TaskCreate) -> TaskResponse:
    task_id = generate_task_id()
    created_at = current_timestamp()

    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO tasks (
                id, title, description, programming_language,
                status, created_at
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                task_id,
                task.title,
                task.description,
                task.programming_language,
                TaskStatus.PENDING.value,
                created_at.isoformat(),
            ),
        )

    return TaskResponse(
        id=task_id,
        title=task.title,
        description=task.description,
        programming_language=task.programming_language,
        status=TaskStatus.PENDING,
        created_at=created_at,
    )


def get_all_tasks() -> list[TaskResponse]:
    with get_connection() as connection:
        rows = connection.execute(
            "SELECT * FROM tasks ORDER BY created_at DESC"
        ).fetchall()

    return [TaskResponse(**dict(row)) for row in rows]


def get_task(task_id: str) -> TaskResponse | None:
    with get_connection() as connection:
        row = connection.execute(
            "SELECT * FROM tasks WHERE id = ?",
            (task_id,),
        ).fetchone()

    return TaskResponse(**dict(row)) if row else None


def update_task_status(
    task_id: str,
    status: TaskStatus,
) -> TaskResponse | None:
    with get_connection() as connection:
        cursor = connection.execute(
            "UPDATE tasks SET status = ? WHERE id = ?",
            (status.value, task_id),
        )

        if cursor.rowcount == 0:
            return None

        row = connection.execute(
            "SELECT * FROM tasks WHERE id = ?",
            (task_id,),
        ).fetchone()

    return TaskResponse(**dict(row))


def delete_task(task_id: str) -> bool:
    with get_connection() as connection:
        cursor = connection.execute(
            "DELETE FROM tasks WHERE id = ?",
            (task_id,),
        )

    return cursor.rowcount > 0
