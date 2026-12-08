# Technical Plan: #20 Add a /version endpoint

**Ticket:** #20   **Spec:** [docs/specs/20-add-version-endpoint.md](../specs/20-add-version-endpoint.md)   **Status:** Draft

## 1. Summary

Add `GET /version`, answering `200 {"version": "<build version>"}`. The build version is the installed package's version, read with `importlib.metadata.version("tasks-api")`, which comes from `pyproject.toml` (`version = "0.1.0"`), so there is one source of truth. The route sits in `app/main.py` beside `/health`, with a new `Version` model in `app/models.py`. It ships behind the env var `TASKS_API_VERSION_ENDPOINT`, off by default; off, the route answers 404. One small task (S).

## 2. Requirements

### Acceptance criteria

| ID | Criterion | Source |
|---|---|---|
| AC1 | `GET /version` answers 200 with a `version` field | ticket |
| AC2 | `version` is a non-empty string, the package version from `pyproject.toml`; body is exactly `{"version": ...}` | derived |
| AC3 | Behind `TASKS_API_VERSION_ENDPOINT`, off by default; off → `404 {"detail": "Not Found"}` | derived |
| AC4 | Existing endpoints unchanged; contract doc updated; Ruff and pytest pass in CI | derived |

### Out of scope

Commit SHA, build time, auth, changes to `/health`.

### Assumptions

- "Build version" means the package version in `pyproject.toml`. The README's install step is `pip install -e ".[dev]"`, and CI does the same, so the package metadata is always present when the app runs.
- No auth: `/health` has none and the contract says "There is no sign-in."

## 3. Current state

- `app/main.py` defines `GET /health` directly on `app`, `response_model=Health`, `tags=["health"]`, then includes the routers.
- `app/models.py` holds `class Health(BaseModel): status: Literal["ok"]`.
- `pyproject.toml`: `name = "tasks-api"`, `version = "0.1.0"`.
- `tests/test_health.py::test_openapi_declares_the_seven_endpoints` asserts the exact set of OpenAPI paths; it must gain `("GET", "/version")`.
- `docs/contracts/api.md` lists endpoints in "Current status", the "Types" section and the "Endpoints" table, and has a `### GET /health` section.
- No feature-flag service or existing flag mechanism in the repo.

## 4. Proposed design

```python
# app/models.py
class Version(BaseModel):
    version: str = Field(min_length=1)

# app/main.py
VERSION_FLAG = "TASKS_API_VERSION_ENDPOINT"

def version_endpoint_enabled() -> bool:  # read on every request
    return os.environ.get(VERSION_FLAG, "").strip().lower() in {"1", "true", "yes", "on"}

@app.get("/version", response_model=Version, tags=["health"])
def version() -> Version:
    if not version_endpoint_enabled():
        raise HTTPException(status_code=404, detail="Not Found")
    return Version(version=importlib.metadata.version("tasks-api"))
```

| File | Change | New or modified |
|---|---|---|
| `app/models.py` | `Version` model | modified |
| `app/main.py` | flag helper, `GET /version`; module docstring mentions it | modified |
| `tests/test_version.py` | tests below | new |
| `tests/test_health.py` | add `("GET", "/version")` to the OpenAPI path set (rename test to "eight endpoints") | modified |
| `docs/contracts/api.md` | status row, `Version` type (Python and TS), endpoints table row, `### GET /version` section noting the flag | modified |
| `README.md` | layout row for `app/main.py` mentions `GET /version`; one line on the flag under Run | modified |

Errors: flag off → 404 with the same body FastAPI gives an unknown path. Reading the flag per request (not at import) lets tests toggle it with `monkeypatch.setenv` and lets an operator flip it with a restart-free env change where the host allows it.

## 5. Key decisions

| Decision | Choice | Rationale | Alternatives rejected |
|---|---|---|---|
| Version source | `importlib.metadata.version("tasks-api")` | One source of truth, `pyproject.toml`; no build step needed | Hard-coded `__version__` in `app/__init__.py` (drifts from pyproject); `APP_VERSION` env var (empty unless the deploy sets it) |
| Where the route lives | `app/main.py`, beside `/health` | Same kind of operational endpoint; follows the existing pattern | A new router module (overkill for one handler) |
| Flag | env var `TASKS_API_VERSION_ENDPOINT`, off by default, read per request | No flag service linked; env var is the simplest off-by-default switch | Conditionally registering the route at import (hard to test, needs app reload) |
| Flag off | 404, route still in OpenAPI | Indistinguishable from "no such endpoint" to clients; schema stays static | Hiding from OpenAPI when off (dynamic schema, more code) |

## 6. Implementation tasks

### T1. Add `GET /version` behind its flag (S)
- Goal: AC1–AC4.
- Changes: as the table in section 4.
- Details: write `tests/test_version.py` first, using the `client` fixture from `tests/conftest.py` and `monkeypatch.setenv` / `delenv` for the flag. Compare against `importlib.metadata.version("tasks-api")` and also assert it equals `"0.1.0"`-shaped non-empty string (don't hard-code `0.1.0` in more than one place — reading pyproject via `tomllib` in the test is a good check that metadata and pyproject agree).
- Done when: tests pass; `pytest`, `ruff check .`, `ruff format --check .` pass.
- Tests:
  - flag `"1"` / `"true"` / `"ON"`: 200, body `== {"version": <pyproject version>}` (AC1, AC2).
  - flag unset, `""`, `"0"`, `"false"`: 404, body `{"detail": "Not Found"}` (AC3).
  - `/health` still 200 `{"status": "ok"}` with flag on and off (AC4).
  - OpenAPI declares `GET /version` with a `Version` response schema (AC4).
- Depends on: none.

## 7. Test strategy

| AC | Task | Type | Verifies |
|---|---|---|---|
| AC1 | T1 | integration (TestClient) | 200 with `version` key when on |
| AC2 | T1 | integration | value equals pyproject version, body has only `version` |
| AC3 | T1 | integration | 404 when unset or falsy values |
| AC4 | T1 | integration + CI | `/health` unchanged; OpenAPI path set updated; Ruff/pytest green |

Regression risk: `test_openapi_declares_the_seven_endpoints` fails until updated (expected). Tests that set the env var must use `monkeypatch` so it does not leak between tests.

## 8. Rollout and rollback

Plain code deploy, no migration. Ships dark: `TASKS_API_VERSION_ENDPOINT` unset means 404. Release: set `TASKS_API_VERSION_ENDPOINT=1` in the environment and restart (or not, since it is read per request). Verify with `curl localhost:8000/version`. Rollback: unset the variable; for a full rollback, revert the PR. Follow-up once released: remove the flag.

## 9. Risks

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| App run without installing the package, so metadata missing | Low | 500 on `/version` | README and CI both `pip install -e`; documented assumption |
| Version exposure helps an attacker fingerprint | Low | Low | Off by default; only the package version, no SHA or dependencies |

## 10. Technical debt

Takes on a short-lived flag (code debt). Follow-up: remove `TASKS_API_VERSION_ENDPOINT` once the endpoint is released.

## 11. Open questions

| # | Question | Who | Blocks | Assumption |
|---|---|---|---|---|
| 1 | Is the package version enough, or should "build version" include a commit SHA? | plan gate reviewer | no | Package version only |

## 12. Follow-ups

Remove the flag after release. Optionally add commit SHA via a build-time env var.
