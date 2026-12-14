"""The Tasks API: the app, CORS, GET /health, the flagged GET /ping3 and the routers."""

import os

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.models import Health
from app.routes import summary, task, tasks

WEB_APP_ORIGINS = ["http://localhost:3000"]

# Feature flag for GET /ping3 (#17): off unless set to one of these values.
PING3_FLAG = "PING3_ENABLED"
_FLAG_ON_VALUES = {"1", "true", "yes"}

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


def ping3_enabled() -> bool:
    """Read on every request, so the flag needs no reload to toggle in tests."""
    return os.environ.get(PING3_FLAG, "").strip().lower() in _FLAG_ON_VALUES


# Kept out of the OpenAPI document while flagged, so the published contract is unchanged.
@app.get("/ping3", response_model=Health, tags=["health"], include_in_schema=False)
def ping3() -> Health:
    if not ping3_enabled():
        # The same answer as an unknown path, so the flag-off state does not reveal the route.
        raise HTTPException(status_code=404, detail="Not Found")
    return Health(status="ok")


# summary before task, so /tasks/summary is never matched as /tasks/{task_id}.
app.include_router(summary.router)
app.include_router(tasks.router)
app.include_router(task.router)
