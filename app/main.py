"""The Tasks API: the app, CORS, GET /health, GET /ping4 and the routers."""

import os

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.models import Health
from app.routes import summary, task, tasks

WEB_APP_ORIGINS = ["http://localhost:3000"]

# Temporary release flag for GET /ping4 (#18); off unless set to one of these.
PING4_FLAG = "FEATURE_PING4"
FLAG_ON_VALUES = {"1", "true", "yes"}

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


def ping4_enabled() -> bool:
    """Read on each request, so the flag needs no app reload to take effect."""
    return os.environ.get(PING4_FLAG, "").strip().lower() in FLAG_ON_VALUES


# Kept out of the schema while flagged; while off it answers as an unknown path does.
@app.get("/ping4", response_model=Health, include_in_schema=False)
def ping4() -> Health:
    if not ping4_enabled():
        raise HTTPException(status_code=404, detail="Not Found")
    return Health(status="ok")


# summary before task, so /tasks/summary is never matched as /tasks/{task_id}.
app.include_router(summary.router)
app.include_router(tasks.router)
app.include_router(task.router)
