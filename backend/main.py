import json
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from backend.chat import chat


app = FastAPI(
    title="Plannly Support Bot API"
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


RUNS_DIR = Path(__file__).parent.parent / "evals" / "runs"


class ChatRequest(BaseModel):
    message: str


@app.get("/")
def root():
    return {
        "message": "Plannly Support Bot API is running"
    }


@app.post("/chat")
def chat_endpoint(request: ChatRequest):
    result = chat(request.message)

    return result


@app.get("/evaluation/latest")
def latest_evaluation():
    evaluation_files = list(
        RUNS_DIR.glob("evaluation_*.json")
    )

    if not evaluation_files:
        raise HTTPException(
            status_code=404,
            detail="No evaluation runs found"
        )

    latest_file = max(
        evaluation_files,
        key=lambda file: file.stat().st_mtime
    )

    with open(
        latest_file,
        "r",
        encoding="utf-8"
    ) as file:
        evaluation_data = json.load(file)

    return evaluation_data

@app.get("/logs")
def get_logs():
    log_file = Path(__file__).parent.parent / "data" / "chat_logs.jsonl"

    if not log_file.exists():
        return []

    logs = []

    with open(
        log_file,
        "r",
        encoding="utf-8"
    ) as file:
        for line in file:
            if line.strip():
                logs.append(json.loads(line))

    return logs

@app.get("/evaluation/runs")
def evaluation_runs():
    evaluation_files = sorted(
        RUNS_DIR.glob("evaluation_*.json"),
        key=lambda file: file.stat().st_mtime,
        reverse=True
    )

    runs = []

    for evaluation_file in evaluation_files:
        with open(
            evaluation_file,
            "r",
            encoding="utf-8"
        ) as file:
            data = json.load(file)

        runs.append({
            "filename": evaluation_file.name,
            "timestamp": data["timestamp"],
            "summary": data["summary"],
            "handoff_evaluation": data["handoff_evaluation"],
            "answer_quality_evaluation": data[
                "answer_quality_evaluation"
            ]
        })

    return runs