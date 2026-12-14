# Technical Plan: #18 Queue check 4: add a /ping4 endpoint

**Ticket:** #18   **Spec:** [docs/specs/18-ping4-endpoint.md](../specs/18-ping4-endpoint.md)   **Status:** Draft

## 1. Summary

Add `GET /ping4` to `app/main.py`, answering `200 {"status": "ok"}` with the existing `Health` model, like `GET /health`. It ships behind the environment flag `FEATURE_PING4`, off by default: while off, the handler answers 404 as for an unknown path. One small task, size S.

## 2. Requirements

### Acceptance criteria

| ID | Criterion | Source |
|---|---|---|
| AC1 | `GET /ping4` answers 200 | ticket |
| AC2 | Behind `FEATURE_PING4`, off by default: off → `404 {"detail": "Not Found"}`; on → 200 `{"status": "ok"}` | derived |
| AC3 | No existing endpoint or test changes behaviour; Ruff and pytest pass | derived |

### Out of scope

Changing `/health` or any task endpoint; a flag service.

### Assumptions

- **A1.** The ticket gives no body; the plan reuses `Health` (`{"status": "ok"}`) so the response is typed and matches `/health`.
- **A2.** The flag is "on" when `FEATURE_PING4` is `1`, `true` or `yes` (case-insensitive); anything else, or unset, is off. The project has no flag service and no configuration file, so an environment variable is used.

## 3. Current state

`app/main.py` builds the app, adds CORS, defines `GET /health` (returning `Health(status="ok")`, model in `app/models.py`) and includes the three task routers. Nothing in `app/` reads the environment today. `tests/test_health.py::test_openapi_declares_the_seven_endpoints` asserts the exact set of paths in the OpenAPI schema, so a new path in the schema would break it.

## 4. Proposed design

| File | Change | New / modified |
|---|---|---|
| `app/main.py` | `ping4_enabled()` reads `FEATURE_PING4` on each call; `GET /ping4` with `response_model=Health`, `include_in_schema=False`, raises `HTTPException(404, "Not Found")` when the flag is off, else returns `Health(status="ok")` | Modified |
| `tests/test_ping4.py` | Tests for AC1/AC2 | New |

```python
def ping4_enabled() -> bool: ...

@app.get("/ping4", response_model=Health, include_in_schema=False)
def ping4() -> Health: ...
```

The flag is read per request, not at import, so tests set it with `monkeypatch.setenv` and the operator can flip it with a restart-free env change where the host allows; no module reload needed.

## 5. Key decisions

| Decision | Choice | Rationale | Alternatives rejected |
|---|---|---|---|
| Where the route lives | `app/main.py`, beside `/health` | It is a service endpoint, not a task resource | A new router module: more files for one handler |
| Flag shape | Env var read per request, route always registered | Testable without reloading the app; off looks exactly like an unknown path | Registering the route conditionally at import: needs a reload in tests |
| Schema | `include_in_schema=False` while flagged | Keeps the published contract and the seven-endpoint test unchanged until release | Adding it to the schema and contract now: advertises an endpoint that 404s by default |

## 6. Implementation tasks

### T1. Add the flagged `GET /ping4` (S)
- Goal: AC1, AC2, AC3.
- Changes: `app/main.py`, `tests/test_ping4.py`.
- Done when: the tests below pass, `ruff check` and `ruff format --check` pass, the existing suite passes unchanged.
- Tests: written first, using the `client` fixture from `tests/conftest.py` and `monkeypatch`.
- Depends on: none.

## 7. Test strategy

| AC | Tasks | Test type | What the test verifies |
|---|---|---|---|
| AC1, AC2 | T1 | API (TestClient) | With `FEATURE_PING4=1`, `GET /ping4` → 200 `{"status": "ok"}` |
| AC2 | T1 | API | Flag unset → 404 `{"detail": "Not Found"}`; `FEATURE_PING4=0` → 404 |
| AC3 | T1 | Existing suite | `test_openapi_declares_the_seven_endpoints` and the rest pass unchanged |

## 8. Rollout and rollback

Feature flag: environment variable `FEATURE_PING4`, off by default. Release by setting `FEATURE_PING4=1` in the deployment's environment; roll back by unsetting it (or reverting the PR). No migration, no contract change while flagged.

## 9. Risks

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| Flag left on/off unnoticed | Low | `/ping4` unexpectedly 404 or 200 | Documented here; follow-up removes the flag |

## 11. Open questions

None.

## 12. Follow-ups

Once released, remove `FEATURE_PING4`, put `/ping4` in the schema, `docs/contracts/api.md` and the OpenAPI path test.
