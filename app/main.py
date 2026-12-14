"""The Tasks API: the app, CORS, GET /health, GET /ping1 and the routers."""

import os

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.models import Health
from app.routes import summary, task, tasks

WEB_APP_ORIGINS = ["http://localhost:3000"]

# Feature flag for GET /ping1 (#15): off unless set to one of these, in any case.
PING1_FLAG = "FEATURE_PING1"
FLAG_ON_VALUES = {"1", "true", "on"}

app = FastAPI(title="Tasks API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=WEB_APP_ORIGINS,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", response_model=Health, tags=["health"])
def health() -> Health:
    return Health(status="ok")


def ping1_enabled() -> bool:
    # Read per request, so the flag can change without reloading the app.
    return os.environ.get(PING1_FLAG, "").strip().lower() in FLAG_ON_VALUES


@app.get("/ping1", response_model=Health, tags=["health"])
def ping1() -> Health:
    # With the flag off, answer as FastAPI does for an unknown path.
    if not ping1_enabled():
        raise HTTPException(status_code=404, detail="Not Found")
    return Health(status="ok")


# summary before task, so /tasks/summary is never matched as /tasks/{task_id}.
app.include_router(summary.router)
app.include_router(tasks.router)
app.include_router(task.router)
