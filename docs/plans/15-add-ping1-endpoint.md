# Technical Plan: #15 Queue check 1: add a /ping1 endpoint

**Ticket:** #15   **Spec:** [docs/specs/15-add-ping1-endpoint.md](../specs/15-add-ping1-endpoint.md)   **Status:** Draft

## 1. Summary

Add `GET /ping1` to `app/main.py`, next to `GET /health`, answering 200 with the existing `Health` model (`{"status": "ok"}`). It ships behind the environment variable `FEATURE_PING1`, off by default: the route is always registered (so OpenAPI is stable), and reads the flag on each request, answering 404 when it is off. One small task (S).

## 2. Requirements

### Acceptance criteria

| ID | Criterion | Source |
|---|---|---|
| AC1 | `GET /ping1` answers 200 | ticket |
| AC2 | Behind `FEATURE_PING1`, off by default: off → 404 `{"detail": "Not Found"}`; on (`1`/`true`/`on`, any case) → 200 `{"status": "ok"}` | derived |
| AC3 | OpenAPI declares `GET /ping1` with the existing seven endpoints; existing endpoints unchanged | derived |
| AC4 | `docs/contracts/api.md` documents `GET /ping1` and its flag; Ruff and pytest pass in CI | derived |

### Out of scope

Other endpoints, the store, task models, a flag service.

### Assumptions

- The ticket names no body; reusing `Health` (`{"status": "ok"}`) is the simplest body that is already in the contract.
- No auth, no CORS change: the app has neither per-route.

## 3. Current state

- `app/main.py` builds the app, adds CORS, defines `GET /health` (`response_model=Health`, `tags=["health"]`) and includes the routers. No feature flags or environment reads exist anywhere in `app/`.
- `app/models.py:109` `Health` has `status: Literal["ok"]`.
- `tests/test_health.py` tests `/health` with the `client` fixture (`tests/conftest.py`) and asserts the exact set of OpenAPI endpoints in `test_openapi_declares_the_seven_endpoints`.

## 4. Proposed design

In `app/main.py`:

```python
PING1_FLAG = "FEATURE_PING1"

def ping1_enabled() -> bool:
    return os.environ.get(PING1_FLAG, "").strip().lower() in {"1", "true", "on"}

@app.get("/ping1", response_model=Health, tags=["health"])
def ping1() -> Health:
    if not ping1_enabled():
        raise HTTPException(status_code=404, detail="Not Found")
    return Health(status="ok")
```

The flag is read per request, so tests toggle it with `monkeypatch.setenv`/`delenv` and no app reload is needed. `detail="Not Found"` matches FastAPI's own 404 for an unknown path, so with the flag off the endpoint looks absent to clients.

| File | Change |
|---|---|
| `app/main.py` | `ping1_enabled()`, `GET /ping1`; import `os`, `HTTPException` |
| `tests/test_health.py` | ping1 tests; add `("GET", "/ping1")` to the OpenAPI set (rename test to say eight endpoints) |
| `docs/contracts/api.md` | status table row, endpoints table row, a `### GET /ping1` section naming the flag |
| `README.md` | mention `/ping1` in the `app/main.py` row |

## 5. Key decisions

| Decision | Choice | Rationale | Alternatives rejected |
|---|---|---|---|
| Flag mechanism | env var `FEATURE_PING1`, read per request | No flag service is linked; the factory default is an env var off by default; per-request read keeps tests simple | Register the route only when the flag is set at import: needs a module reload in tests and makes OpenAPI depend on the environment |
| Where | `app/main.py`, beside `/health` | Same kind of endpoint; a router module would be overkill | new `app/routes/ping.py` |
| Body | `Health` | Already in the contract | new model |

## 6. Implementation tasks

### T1. Add `GET /ping1` behind `FEATURE_PING1` (S)
- Goal: AC1–AC4.
- Changes: `app/main.py`, `tests/test_health.py`, `docs/contracts/api.md`, `README.md`.
- Details: as section 4. Write the tests first.
- Done when: the tests below pass; `ruff check`, `ruff format --check`, `pytest` pass.
- Tests (in `tests/test_health.py`, using `client` and `monkeypatch`):
  - flag unset → 404 `{"detail": "Not Found"}`;
  - `FEATURE_PING1=0` / `false` → 404;
  - `FEATURE_PING1` in `1`, `true`, `TRUE`, `on` → 200 `{"status": "ok"}` (parametrize);
  - OpenAPI set includes `("GET", "/ping1")`;
  - `/health` tests unchanged and still pass.
- Depends on: none.

## 7. Test strategy

| AC | Task | Type | Verifies |
|---|---|---|---|
| AC1 | T1 | API (TestClient) | flag on → 200 |
| AC2 | T1 | API (TestClient) | default off → 404; on values → 200 `{"status": "ok"}` |
| AC3 | T1 | unit (OpenAPI) + existing suite | endpoint declared; nothing else changed |
| AC4 | T1 | review + CI | contract updated; Ruff and pytest green |

Regression risk: the OpenAPI endpoint-set test must be updated in the same commit.

## 8. Rollout and rollback

Feature flag `FEATURE_PING1` (environment variable), off by default, so merging changes nothing for clients. Release: set `FEATURE_PING1=1` in the API's environment and restart. Roll back: unset it (or set `0`); reverting the PR is also safe. No migrations, no config files.

## 9. Risks

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| Flag left on in a test leaks to others | Low | flaky tests | use `monkeypatch`, which restores the environment |

## 11. Open questions

None.
