import sys
import re
import subprocess
import time
from pathlib import Path


def run_tests(project_path: str) -> dict:
    project = Path(project_path).resolve()

    if not project.is_dir():
        raise ValueError("Project directory does not exist")

    start_time = time.perf_counter()

    try:
        result = subprocess.run(
            [sys.executable, "-m", "pytest", "-q"],
            cwd=project,
            capture_output=True,
            text=True,
            timeout=120,
            check=False,
        )

        duration = time.perf_counter() - start_time
        output = result.stdout + result.stderr

        summary = {
            "total": 0,
            "passed": 0,
            "failed": 0,
            "errors": 0,
            "skipped": 0,
        }

        summary_lines = [
            line for line in output.splitlines()
            if re.search(
                r"\b(passed|failed|errors?|skipped|xfailed|xpassed)\b",
                line,
            )
        ]

        if summary_lines:
            counts = re.findall(
                r"(\d+)\s+(passed|failed|errors?|skipped|xfailed|xpassed)\b",
                summary_lines[-1],
            )

            for count, category in counts:
                category = category.lower()

                if category == "passed":
                    summary["passed"] += int(count)
                elif category == "failed":
                    summary["failed"] += int(count)
                elif category in ("error", "errors"):
                    summary["errors"] += int(count)
                elif category in ("skipped", "xfailed"):
                    summary["skipped"] += int(count)
                elif category == "xpassed":
                    summary["passed"] += int(count)

        summary["total"] = (
            summary["passed"]
            + summary["failed"]
            + summary["errors"]
            + summary["skipped"]
        )

        executed = (
            summary["passed"]
            + summary["failed"]
            + summary["errors"]
        )

        score = (
            summary["passed"] / executed * 100
            if executed > 0
            else 0
        )

        return {
            "success": result.returncode == 0,
            "score": round(score, 2),
            "summary": summary,
            "duration_seconds": round(duration, 3),
            "output": output,
        }

    except subprocess.TimeoutExpired:
        return {
            "success": False,
            "score": 0,
            "summary": {
                "total": 0,
                "passed": 0,
                "failed": 0,
                "errors": 0,
                "skipped": 0,
            },
            "duration_seconds": 120,
            "output": "Test execution timed out after 120 seconds",
        }
