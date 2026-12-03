
import pytest
from fastapi.testclient import TestClient

from backend.api.main import app
from backend.services import database


@pytest.fixture
def client(tmp_path, monkeypatch):
    """Create a test client with an isolated temporary database."""

    monkeypatch.setattr(
        database,
        "DATABASE_PATH",
        tmp_path / "test_evaluation_lab.db",
    )

    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def saved_task(client):
    """Create a task and return its API response."""

    response = client.post(
        "/tasks/",
        json={
            "title": "Test Calculator",
            "description": "Build a calculator with four operations.",
            "programming_language": "python",
        },
    )

    assert response.status_code == 201

    return response.json()


def test_create_task(client):
    response = client.post(
        "/tasks/",
        json={
            "title": "Build Calculator",
            "description": "Create a Python calculator.",
            "programming_language": "python",
        },
    )

    assert response.status_code == 201

    data = response.json()

    assert data["title"] == "Build Calculator"
    assert data["description"] == "Create a Python calculator."
    assert data["programming_language"] == "python"
    assert data["status"] == "pending"
    assert "id" in data
    assert "created_at" in data


def test_list_tasks(client):
    client.post(
        "/tasks/",
        json={
            "title": "Task One",
            "description": "First test task.",
            "programming_language": "python",
        },
    )

    client.post(
        "/tasks/",
        json={
            "title": "Task Two",
            "description": "Second test task.",
            "programming_language": "python",
        },
    )

    response = client.get("/tasks/")

    assert response.status_code == 200
    assert len(response.json()) == 2


def test_get_task(client, saved_task):
    task_id = saved_task["id"]

    response = client.get(f"/tasks/{task_id}")

    assert response.status_code == 200
    assert response.json()["id"] == task_id
    assert response.json()["title"] == "Test Calculator"


def test_update_task_status(client, saved_task):
    task_id = saved_task["id"]

    response = client.patch(
        f"/tasks/{task_id}/status",
        json={"status": "running"},
    )

    assert response.status_code == 200
    assert response.json()["status"] == "running"


def test_delete_task(client, saved_task):
    task_id = saved_task["id"]

    response = client.delete(f"/tasks/{task_id}")

    assert response.status_code == 204

    get_response = client.get(f"/tasks/{task_id}")

    assert get_response.status_code == 404


def test_get_missing_task_returns_404(client):
    response = client.get("/tasks/nonexistent-task")

    assert response.status_code == 404


def test_delete_missing_task_returns_404(client):
    response = client.delete("/tasks/nonexistent-task")

    assert response.status_code == 404


def test_invalid_task_title_returns_422(client):
    response = client.post(
        "/tasks/",
        json={
            "title": "",
            "description": "Invalid task.",
            "programming_language": "python",
        },
    )

    assert response.status_code == 422


def test_execute_task_success(client, saved_task, monkeypatch):
    """Verify background execution marks a successfully evaluated task completed."""

    async def fake_execute_task(task):
        return {
            "task_id": task.id,
            "agent": {
                "status": "finished",
                "workspace": "/tmp/test-workspace",
                "files": ["main.py", "test_main.py"],
            },
            "evaluation": {
                "status": "passed",
                "overall_score": 100,
            },
        }

    monkeypatch.setattr(
        "backend.api.tasks.execute_task",
        fake_execute_task,
    )

    task_id = saved_task["id"]

    response = client.post(f"/tasks/{task_id}/execute")

    assert response.status_code == 202
    assert response.json()["task_id"] == task_id
    assert response.json()["status"] == "running"

    task_response = client.get(f"/tasks/{task_id}")

    assert task_response.status_code == 200
    assert task_response.json()["status"] == "completed"


def test_execute_missing_task_returns_404(client):
    response = client.post("/tasks/nonexistent-task/execute")

    assert response.status_code == 404


def test_execute_task_failure_sets_failed_status(
    client,
    saved_task,
    monkeypatch,
):
    """Verify background execution failures mark the task as failed."""

    async def fake_execute_task(task):
        raise RuntimeError("Simulated agent failure")

    monkeypatch.setattr(
        "backend.api.tasks.execute_task",
        fake_execute_task,
    )

    task_id = saved_task["id"]

    response = client.post(f"/tasks/{task_id}/execute")

    assert response.status_code == 202
    assert response.json()["task_id"] == task_id
    assert response.json()["status"] == "running"

    task_response = client.get(f"/tasks/{task_id}")

    assert task_response.status_code == 200
    assert task_response.json()["status"] == "failed"


def test_execute_running_task_returns_409(client, saved_task):
    """Prevent a task that is already running from being executed again."""

    task_id = saved_task["id"]

    client.patch(
        f"/tasks/{task_id}/status",
        json={"status": "running"},
    )

    response = client.post(f"/tasks/{task_id}/execute")

    assert response.status_code == 409
    assert response.json()["detail"] == "Task is already running"


def test_execute_task_with_failed_evaluation_sets_failed_status(
    client,
    saved_task,
    monkeypatch,
):
    """An agent that finishes without passing evaluation must fail the task."""

    async def fake_execute_task(task):
        return {
            "task_id": task.id,
            "agent": {
                "status": "finished",
                "workspace": "/tmp/test-workspace",
                "files": ["main.py", "test_main.py"],
            },
            "evaluation": {
                "status": "failed",
                "overall_score": 40,
            },
        }

    monkeypatch.setattr(
        "backend.api.tasks.execute_task",
        fake_execute_task,
    )

    task_id = saved_task["id"]

    response = client.post(f"/tasks/{task_id}/execute")

    assert response.status_code == 202

    task_response = client.get(f"/tasks/{task_id}")

    assert task_response.status_code == 200
    assert task_response.json()["status"] == "failed"
