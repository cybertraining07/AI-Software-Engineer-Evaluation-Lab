from contextlib import asynccontextmanager

from fastapi import FastAPI

from backend.api.tasks import router as task_router
from backend.services.database import initialize_database


@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize_database()
    yield


app = FastAPI(
    title="AI Software Engineer Evaluation Lab",
    description="An AI coding agent evaluation and benchmarking platform.",
    version="0.2.0",
    lifespan=lifespan,
)

app.include_router(task_router)


@app.get("/")
def root():
    return {
        "message": "AI Software Engineer Evaluation Lab API",
        "status": "running",
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "evaluation-lab-api",
        "version": "0.2.0",
    }
