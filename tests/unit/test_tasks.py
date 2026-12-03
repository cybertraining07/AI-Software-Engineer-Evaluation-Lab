import pytest
from fastapi.testclient import TestClient

from backend.api.main import app
from backend.services import database


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(
        database,
        "DATABASE_PATH",
        tmp_path / "test_evaluation_lab.db",
    )

    with TestClient(app) as test_client:
        yield test_client


def test_create_task(client):
    response = client.post(
        "/tasks/",
        json={
            "title": "Build an AI agent",
            "description": "Create an AI coding agent using Python and FastAPI.",
            "programming_language": "python",
        },
    )

    assert response.status_code == 201
    assert response.json()["title"] == "Build an AI agent"
    assert response.json()["status"] == "pending"


def test_list_tasks(client):
    client.post(
        "/tasks/",
        json={
            "title": "Build an API",
            "description": "Create a REST API using FastAPI.",
        },
    )

    response = client.get("/tasks/")

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_get_task(client):
    created = client.post(
        "/tasks/",
        json={
            "title": "Retrieve task",
            "description": "Test retrieving an existing task.",
        },
    )

    task_id = created.json()["id"]
    response = client.get(f"/tasks/{task_id}")

    assert response.status_code == 200
    assert response.json()["id"] == task_id


def test_update_task_status(client):
    created = client.post(
        "/tasks/",
        json={
            "title": "Update task",
            "description": "Test changing the task status.",
        },
    )

    task_id = created.json()["id"]

    response = client.patch(
        f"/tasks/{task_id}/status",
        json={"status": "completed"},
    )

    assert response.status_code == 200
    assert response.json()["status"] == "completed"


def test_delete_task(client):
    created = client.post(
        "/tasks/",
        json={
            "title": "Delete task",
            "description": "Test deleting an existing task.",
        },
    )

    task_id = created.json()["id"]
    response = client.delete(f"/tasks/{task_id}")

    assert response.status_code == 204
    assert client.get(f"/tasks/{task_id}").status_code == 404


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
            "title": "AB",
            "description": "This description is long enough.",
        },
    )

    assert response.status_code == 422
