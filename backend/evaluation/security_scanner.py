import re
from pathlib import Path


SECURITY_RULES = [
    {
        "name": "Hardcoded secret",
        "pattern": re.compile(
            r"""(?i)\b(?:password|passwd|api_key|secret_key|access_token)\s*=\s*["'][^"']{8,}["']"""
        ),
        "severity": "high",
        "description": "Possible hardcoded credential or secret.",
    },
    {
        "name": "Dynamic code execution",
        "pattern": re.compile(r"\b(?:eval|exec)\s*\("),
        "severity": "high",
        "description": "Dynamic code execution can introduce code injection.",
    },
    {
        "name": "Disabled TLS verification",
        "pattern": re.compile(r"verify\s*=\s*False"),
        "severity": "high",
        "description": "TLS certificate verification is disabled.",
    },
    {
        "name": "Unsafe shell execution",
        "pattern": re.compile(
            r"subprocess\.(?:run|Popen|call|check_output)\s*\([^)]*shell\s*=\s*True"
        ),
        "severity": "high",
        "description": "Shell execution may expose command injection risks.",
    },
    {
        "name": "Possible SQL injection",
        "pattern": re.compile(
            r"""(?i)(?:execute|executemany)\s*\(\s*(?:f["']|["'][^"']*(?:%s|\{))"""
        ),
        "severity": "high",
        "description": "SQL query may use unsafe string interpolation.",
    },
]


def scan_project(project_path: str) -> dict:
    project = Path(project_path).resolve()

    if not project.is_dir():
        raise ValueError("Project directory does not exist")

    findings = []
    files_scanned = 0

    excluded_dirs = {
        ".git", ".venv", "venv", "__pycache__",
        ".pytest_cache", "node_modules",
    }

    for file_path in project.rglob("*.py"):
        if any(part in excluded_dirs for part in file_path.parts):
            continue

        files_scanned += 1

        try:
            content = file_path.read_text(
                encoding="utf-8",
                errors="ignore",
            )
        except OSError:
            continue

        for line_number, line in enumerate(content.splitlines(), start=1):
            for rule in SECURITY_RULES:
                if rule["pattern"].search(line):
                    findings.append({
                        "file": str(file_path.relative_to(project)),
                        "line": line_number,
                        "rule": rule["name"],
                        "severity": rule["severity"],
                        "description": rule["description"],
                    })

    high_findings = sum(
        finding["severity"] == "high"
        for finding in findings
    )

    score = max(0, 100 - high_findings * 20)

    return {
        "score": score,
        "files_scanned": files_scanned,
        "total_findings": len(findings),
        "high_severity_findings": high_findings,
        "findings": findings,
    }
