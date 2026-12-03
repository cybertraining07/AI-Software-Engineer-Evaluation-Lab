from pathlib import Path

from backend.evaluation.evaluation_service import evaluate_project
from backend.models.evaluation import EvaluationStatus


def test_evaluate_project_success(tmp_path: Path):
    (tmp_path / "test_sample.py").write_text(
        "def test_example():\n    assert 1 + 1 == 2\n",
        encoding="utf-8",
    )

    report = evaluate_project("TASK-001", str(tmp_path))

    assert report.task_id == "TASK-001"
    assert report.status == EvaluationStatus.PASSED
    assert report.overall_score == 100.0
    assert len(report.checks) == 2
    assert report.checks[0].passed is True
    assert report.checks[1].passed is True


def test_evaluate_project_with_failing_tests(tmp_path: Path):
    (tmp_path / "test_sample.py").write_text(
        "def test_example():\n    assert 1 + 1 == 3\n",
        encoding="utf-8",
    )

    report = evaluate_project("TASK-002", str(tmp_path))

    assert report.task_id == "TASK-002"
    assert report.status == EvaluationStatus.FAILED
    assert report.checks[0].passed is False
    assert report.checks[0].score == 0.0


def test_evaluate_project_with_security_finding(tmp_path: Path):
    (tmp_path / "test_sample.py").write_text(
        "def test_example():\n    assert 1 + 1 == 2\n",
        encoding="utf-8",
    )

    (tmp_path / "unsafe.py").write_text(
        'api_key = "123456789abcdef"\n',
        encoding="utf-8",
    )

    report = evaluate_project("TASK-003", str(tmp_path))

    assert report.task_id == "TASK-003"
    assert report.status == EvaluationStatus.PARTIAL
    assert report.checks[0].passed is True
    assert report.checks[1].passed is False
    assert report.checks[1].score == 80.0


def test_evaluate_project_invalid_path():
    import pytest

    with pytest.raises(ValueError, match="Project directory does not exist"):
        evaluate_project("TASK-004", "/tmp/nonexistent-evaluation-project-12345")
