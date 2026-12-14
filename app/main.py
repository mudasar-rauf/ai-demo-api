"""The Tasks API: the app, CORS, GET /health, the flagged GET /ping5 and the routers."""

import os

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.models import Health
from app.routes import summary, task, tasks

WEB_APP_ORIGINS = ["http://localhost:3000"]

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


PING5_FLAG = "FEATURE_PING5"
FLAG_ON_VALUES = {"1", "true", "yes"}


def ping5_enabled() -> bool:
    """FEATURE_PING5 is on when 1, true or yes; anything else, or unset, is off."""
    return os.environ.get(PING5_FLAG, "").strip().lower() in FLAG_ON_VALUES


# Kept out of the schema while flagged; read per request so it can be toggled without a restart.
@app.get("/ping5", response_model=Health, include_in_schema=False)
def ping5() -> Health:
    if not ping5_enabled():
        raise HTTPException(status_code=404, detail="Not Found")
    return Health(status="ok")


# summary before task, so /tasks/summary is never matched as /tasks/{task_id}.
app.include_router(summary.router)
app.include_router(tasks.router)
app.include_router(task.router)
