"""The Tasks API: the app, CORS, GET /health, GET /ping2 and the routers."""

import os

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.models import Health
from app.routes import summary, task, tasks

WEB_APP_ORIGINS = ["http://localhost:3000"]

# Temporary feature flag for GET /ping2 (#16): off unless set to 1, true or on.
PING2_FLAG = "FEATURE_PING2"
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


def ping2_enabled() -> bool:
    return os.environ.get(PING2_FLAG, "").strip().lower() in FLAG_ON_VALUES


@app.get("/ping2", response_model=Health, tags=["health"])
def ping2() -> Health:
    # Read per request; with the flag off the endpoint answers like an unknown path.
    if not ping2_enabled():
        raise HTTPException(status_code=404, detail="Not Found")
    return Health(status="ok")


# summary before task, so /tasks/summary is never matched as /tasks/{task_id}.
app.include_router(summary.router)
app.include_router(tasks.router)
app.include_router(task.router)
