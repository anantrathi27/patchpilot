"""Web app. It streams each agent step to the browser as one JSON object per line."""

import json
import os
import queue
import threading
import uuid
from pathlib import Path
from typing import Literal

import anthropic
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, StreamingResponse
from pydantic import BaseModel, Field

from .agent import Run, ask_about_run, fix_project

CASES = Path(__file__).resolve().parent.parent / "benchmark" / "cases"
PAGE = Path(__file__).resolve().parent / "static" / "index.html"
MAX_SAVED_RUNS = 50

app = FastAPI(title="PatchPilot")
runs: dict[str, Run] = {}


class RunRequest(BaseModel):
    case: str
    prompt: Literal["basic", "guided"] = "guided"


class Question(BaseModel):
    question: str = Field(min_length=1, max_length=2000)


def case_names() -> list[str]:
    return sorted(p.name for p in CASES.iterdir() if (p / "project").is_dir())


def require_key() -> None:
    if not os.getenv("ANTHROPIC_API_KEY"):
        raise HTTPException(503, "Set ANTHROPIC_API_KEY in .env, then restart the server.")


@app.get("/")
def page():
    return FileResponse(PAGE)


@app.get("/api/cases")
def list_cases():
    return [{"name": n, "issue": (CASES / n / "issue.txt").read_text(encoding="utf-8").strip()}
            for n in case_names()]


@app.post("/api/runs")
def start_run(body: RunRequest):
    require_key()
    if body.case not in case_names():
        raise HTTPException(404, "Unknown case.")
    events: queue.Queue = queue.Queue()

    def work():
        try:
            run = fix_project(CASES / body.case / "project", prompt=body.prompt,
                              hidden_tests=CASES / body.case / "hidden", on_event=events.put)
            run_id = uuid.uuid4().hex
            runs[run_id] = run
            while len(runs) > MAX_SAVED_RUNS:
                runs.pop(next(iter(runs)))
            events.put({"type": "result", "id": run_id, **run.public()})
        except anthropic.APIError as error:
            events.put({"type": "error", "message": f"Claude API error: {error.message}"})
        except Exception as error:  # the browser must always get a final event
            events.put({"type": "error", "message": f"{type(error).__name__}: {error}"})
        finally:
            events.put(None)

    def stream():
        threading.Thread(target=work, daemon=True).start()
        while (event := events.get()) is not None:
            yield json.dumps(event) + "\n"

    return StreamingResponse(stream(), media_type="application/x-ndjson")


@app.post("/api/runs/{run_id}/chat")
def chat(run_id: str, body: Question):
    require_key()
    run = runs.get(run_id)
    if run is None:
        raise HTTPException(404, "That run is no longer available. Start a new one.")
    try:
        return {"answer": ask_about_run(run, body.question)}
    except anthropic.APIError as error:
        raise HTTPException(502, f"Claude API error: {error.message}") from error
