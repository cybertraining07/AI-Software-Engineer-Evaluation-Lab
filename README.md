# AI Software Engineer & Evaluation Lab

An AI-powered platform for orchestrating coding agents and independently evaluating their software engineering performance.

## Project Goals
- Orchestrate AI coding agents using OpenHands.
- Manage software engineering tasks through a FastAPI backend.
- Execute and test generated code in isolated environments.
- Evaluate correctness, security, reliability, latency, and cost.
- Store evaluation results and benchmark history.
- Provide a dashboard for monitoring agent performance.

## Technology Stack
- Python 3.12
- FastAPI
- OpenHands Software Agent SDK
- Pytest
- SQLite
- Docker
- Streamlit (planned)

## Project Structure
```text
backend/
  agents/
  api/
  core/
  evaluation/
  models/
  services/
benchmarks/tasks/
dashboard/
data/reports/
docs/
scripts/
tests/
  integration/
  unit/
```

## Development Setup
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run the API
```bash
uvicorn backend.api.main:app --reload --host 0.0.0.0 --port 8000
```

## Run Tests
```bash
python -m pytest -v
```

## Project Status
Initial FastAPI backend and automated health endpoint tests implemented.

OpenHands integration and the independent evaluation engine are planned.
