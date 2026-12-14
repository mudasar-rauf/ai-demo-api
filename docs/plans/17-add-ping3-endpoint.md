# Technical Plan: #17 Queue check 3: add a /ping3 endpoint

**Ticket:** #17   **Spec:** [docs/specs/17-add-ping3-endpoint.md](../specs/17-add-ping3-endpoint.md)   **Status:** Draft

## 1. Summary

Add `GET /ping3` to `app/main.py`, next to `GET /health`, answering `200` with the existing `Health` body `{"status": "ok"}`. It ships behind an environment variable flag, `PING3_ENABLED`, off by default: with the flag off the route answers 404. One small task (S).

## 2. Requirements

### Acceptance criteria

| ID | Criterion | Source |
|---|---|---|
| AC1 | `GET /ping3` answers 200 | ticket |
| AC2 | Behind `PING3_ENABLED`, off by default; with it off, `GET /ping3` answers 404 | derived (factory flag rule) |
| AC3 | Existing endpoints and their OpenAPI document unchanged; Ruff and pytest pass | derived |

### Out of scope

`/health`, the tasks routes, models and store.

### Assumptions

- The ticket names only the status code. The body is `{"status": "ok"}` using the existing `Health` model, so the endpoint is consistent with `/health`.
- The flag is on when `PING3_ENABLED` is `1`, `true` or `yes` (case-insensitive); anything else, or unset, is off.
- The flag is read on every request, not at import, so tests can toggle it with `monkeypatch.setenv`. In production, changing it takes a restart of the process.

## 3. Current state

- `app/main.py` defines the app and `GET /health` (`response_model=Health`, `tags=["health"]`), then includes the routers. There is no flag service and no existing flag code.
- `app/models.py` has `Health` (`status: Literal["ok"]` per `docs/contracts/api.md`).
- `tests/test_health.py::test_openapi_declares_the_seven_endpoints` asserts the exact set of OpenAPI paths.
- `tests/conftest.py` provides a `client` fixture (`TestClient(app)`).

## 4. Proposed design

In `app/main.py`:

```python
PING3_FLAG = "PING3_ENABLED"

def ping3_enabled() -> bool: ...  # reads os.environ on each call

@app.get("/ping3", response_model=Health, tags=["health"], include_in_schema=False)
def ping3() -> Health:
    # flag off: raise HTTPException(404, "Not Found"), the same body as an unknown path
    ...
```

| File | Change | New or modified |
|---|---|---|
| `app/main.py` | `ping3_enabled()` and `GET /ping3` | modified |
| `tests/test_ping3.py` | tests below | new |
| `README.md` | one line under Run: `PING3_ENABLED=1` turns on `GET /ping3` | modified |

## 5. Key decisions

| Decision | Choice | Rationale | Alternatives rejected |
|---|---|---|---|
| Flag | env var `PING3_ENABLED`, off by default, read per request | No flag service is linked; env var is simplest and testable | Registering the route only when the flag is set at import: harder to test, needs a reload |
| Flag-off response | 404 `{"detail": "Not Found"}` | Indistinguishable from today's unknown path | 503: leaks that the endpoint exists |
| Schema | `include_in_schema=False` | Keeps the OpenAPI test and contract unchanged while the endpoint is flagged (AC3) | Listing it: would advertise a path that 404s by default; revisit when the flag is removed |
| Body | `Health` (`{"status": "ok"}`) | Reuses an existing model; ticket asks only for 200 | Empty body / new model: no gain |

## 6. Implementation tasks

### T1. Add flagged `GET /ping3` (S)
- Goal: AC1, AC2, AC3.
- Changes: `app/main.py`, `tests/test_ping3.py`, `README.md`.
- Details: as section 4. Write the tests first.
- Done when: the tests below pass; `pytest`, `ruff check .`, `ruff format --check .` pass.
- Tests (`tests/test_ping3.py`, using the `client` fixture and `monkeypatch`):
  - flag `1` → `GET /ping3` is 200 with `{"status": "ok"}` (AC1).
  - flag unset, and flag `0` → 404 (AC2).
  - flag `true` / `TRUE` → 200.
  - `/ping3` is not in `app.openapi()["paths"]`; existing `test_openapi_declares_the_seven_endpoints` still passes (AC3).
- Depends on: none.

## 7. Test strategy

| AC | Task | Type | Verifies |
|---|---|---|---|
| AC1 | T1 | integration (TestClient) | 200 and body with flag on |
| AC2 | T1 | integration (TestClient) | 404 with flag unset or off |
| AC3 | T1 | integration + CI | OpenAPI paths unchanged; full suite, Ruff green |

Regression risk: low; one new route at a path nothing else uses.

## 8. Rollout and rollback

Feature flag: environment variable `PING3_ENABLED`, off by default. Release by setting `PING3_ENABLED=1` in the service's environment; roll back by unsetting it (or reverting the PR). No migration, no config file change.

## 9. Risks

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| Flag left off after merge, so AC1 is not visible in production | Medium | Endpoint answers 404 | Release step in section 8; test with the flag on proves AC1 |

## 11. Open questions

None blocking. The body choice is an assumption (section 2).

## 12. Follow-ups

Remove the flag and list `/ping3` in `docs/contracts/api.md` and OpenAPI once it is released.
