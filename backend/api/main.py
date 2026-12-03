from fastapi import FastAPI

app = FastAPI(
    title="AI Software Engineer Evaluation Lab",
    description="An AI coding agent evaluation and benchmarking platform.",
    version="0.1.0",
)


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
        "version": "0.1.0",
    }
