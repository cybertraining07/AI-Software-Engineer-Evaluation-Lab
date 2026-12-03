from backend.models.evaluation import (
    EvaluationCheck,
    EvaluationReport,
    EvaluationStatus,
)

from backend.evaluation.test_runner import run_tests
from backend.evaluation.security_scanner import scan_project


def evaluate_project(task_id: str, project_path: str) -> EvaluationReport:
    test_result = run_tests(project_path)
    security_result = scan_project(project_path)

    test_score = test_result["score"]
    security_score = security_result["score"]

    overall_score = (
        test_score * 0.70
        + security_score * 0.30
    )

    checks = [
        EvaluationCheck(
            name="Automated Tests",
            passed=test_result["success"],
            score=test_score,
            details=(
                f"{test_result['summary']['passed']} tests passed, "
                f"{test_result['summary']['failed']} failed, "
                f"{test_result['summary']['errors']} errors."
            ),
        ),
        EvaluationCheck(
            name="Static Security Scan",
            passed=security_result["high_severity_findings"] == 0,
            score=security_score,
            details=(
                f"{security_result['total_findings']} findings detected, "
                f"{security_result['high_severity_findings']} high severity."
            ),
        ),
    ]

    if not test_result["success"]:
        status = EvaluationStatus.FAILED
    elif security_result["high_severity_findings"] > 0:
        status = EvaluationStatus.PARTIAL
    else:
        status = EvaluationStatus.PASSED

    summary = (
        f"Evaluation completed with an overall score of "
        f"{overall_score:.2f}/100. "
        f"Test score: {test_score:.2f}. "
        f"Security score: {security_score:.2f}."
    )

    return EvaluationReport(
        task_id=task_id,
        status=status,
        overall_score=round(overall_score, 2),
        checks=checks,
        summary=summary,
        duration_seconds=test_result["duration_seconds"],
    )
