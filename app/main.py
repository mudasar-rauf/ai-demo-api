"""The Tasks API: the app, CORS, GET /health, GET /version and the routers."""

import os
from importlib.metadata import version as package_version

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.models import Health, Version
from app.routes import summary, task, tasks

WEB_APP_ORIGINS = ["http://localhost:3000"]

PACKAGE_NAME = "tasks-api"

# Temporary feature flag for GET /version (#20); remove once the endpoint is released.
VERSION_FLAG = "TASKS_API_VERSION_ENDPOINT"
_FLAG_ON_VALUES = {"1", "true", "yes", "on"}


def version_endpoint_enabled() -> bool:
    """Off unless the flag is 1, true, yes or on (any case). Read per request."""
    return os.environ.get(VERSION_FLAG, "").strip().lower() in _FLAG_ON_VALUES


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


@app.get("/version", response_model=Version, tags=["health"])
def version() -> Version:
    if not version_endpoint_enabled():
        # The same answer FastAPI gives an unknown path.
        raise HTTPException(status_code=404, detail="Not Found")
    return Version(version=package_version(PACKAGE_NAME))


# summary before task, so /tasks/summary is never matched as /tasks/{task_id}.
app.include_router(summary.router)
app.include_router(tasks.router)
app.include_router(task.router)
