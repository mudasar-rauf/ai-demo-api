# Technical Plan: #19 Queue check 5: add a /ping5 endpoint

**Ticket:** #19   **Spec:** [docs/specs/19-ping5-endpoint.md](../specs/19-ping5-endpoint.md)   **Status:** Draft

## 1. Summary

Add `GET /ping5` to `app/main.py`, answering `200 {"status": "ok"}` with the existing `Health` model, like `GET /health`. It ships behind the environment flag `FEATURE_PING5`, off by default: while off, the handler answers 404 as for an unknown path. One small task, size S.

## 2. Requirements

### Acceptance criteria

| ID | Criterion | Source |
|---|---|---|
| AC1 | `GET /ping5` answers 200 | ticket |
| AC2 | Behind `FEATURE_PING5`, off by default: off → `404 {"detail": "Not Found"}`; on → 200 `{"status": "ok"}` | derived |
| AC3 | No existing endpoint or test changes behaviour; Ruff and pytest pass | derived |

### Out of scope

Changing `/health` or any task endpoint; a flag service; the other `/pingN` endpoints proposed on other branches.

### Assumptions

- **A1.** The ticket gives no body; the plan reuses `Health` (`{"status": "ok"}`) so the response is typed and matches `/health`.
- **A2.** The flag is "on" when `FEATURE_PING5` is `1`, `true` or `yes` (case-insensitive, surrounding whitespace ignored); anything else, or unset, is off. The project has no flag service and no configuration file, so an environment variable is used.

## 3. Current state

`app/main.py` builds the app, adds CORS, defines `GET /health` (returning `Health(status="ok")`, model in `app/models.py`) and includes the three task routers. Nothing in `app/` reads the environment today. `tests/test_health.py::test_openapi_declares_the_seven_endpoints` asserts the exact set of paths in the OpenAPI schema, so a new path in the schema would break it. Tests use the `client` fixture in `tests/conftest.py`.

## 4. Proposed design

| File | Change | New / modified |
|---|---|---|
| `app/main.py` | `ping5_enabled()` reads `FEATURE_PING5` on each call; `GET /ping5` with `response_model=Health`, `include_in_schema=False`, raises `HTTPException(404, "Not Found")` when the flag is off, else returns `Health(status="ok")` | Modified |
| `tests/test_ping5.py` | Tests for AC1–AC3 | New |

```python
def ping5_enabled() -> bool: ...

@app.get("/ping5", response_model=Health, include_in_schema=False)
def ping5() -> Health: ...
```

The flag is read per request, not at import, so tests set it with `monkeypatch.setenv` and no module reload is needed. Define the route before `app.include_router(...)` calls, beside `/health`.

## 5. Key decisions

| Decision | Choice | Rationale | Alternatives rejected |
|---|---|---|---|
| Where the route lives | `app/main.py`, beside `/health` | A service endpoint, not a task resource | A new router module: more files for one handler |
| Flag shape | Env var read per request, route always registered | Testable without reloading the app; off looks exactly like an unknown path | Registering the route conditionally at import: needs a reload in tests |
| Schema | `include_in_schema=False` while flagged | Keeps the published contract and the seven-endpoint test unchanged until release | Adding it to the schema and contract now: advertises an endpoint that 404s by default |

## 6. Implementation tasks

### T1. Add the flagged `GET /ping5` (S)
- Goal: AC1, AC2, AC3.
- Changes: `app/main.py`, `tests/test_ping5.py`.
- Done when: the tests below pass; `ruff check` and `ruff format --check` pass; the existing suite passes unchanged.
- Tests: written first, using the `client` fixture and `monkeypatch` (see section 7).
- Depends on: none.

## 7. Test strategy

| AC | Tasks | Test type | What the test verifies |
|---|---|---|---|
| AC1, AC2 | T1 | API (TestClient) | With `FEATURE_PING5=1` (also `true`), `GET /ping5` → 200 `{"status": "ok"}` |
| AC2 | T1 | API | Flag unset → 404 `{"detail": "Not Found"}`; `FEATURE_PING5=0` → 404 |
| AC3 | T1 | Existing suite | `test_openapi_declares_the_seven_endpoints` and the rest pass unchanged |

## 8. Rollout and rollback

Feature flag: environment variable `FEATURE_PING5`, off by default (the issue does not ask for no flag). Release by setting `FEATURE_PING5=1` in the deployment's environment; roll back by unsetting it, or by reverting the PR. No migration, no contract change while flagged.

## 9. Risks

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| Flag left on/off unnoticed | Low | `/ping5` unexpectedly 404 or 200 | Documented here; follow-up removes the flag |
| Merge conflict in `app/main.py` with the other `/pingN` branches | Medium | Trivial rebase | Each adds an independent function; resolve by keeping both |

## 11. Open questions

None.

## 12. Follow-ups

Once released, remove `FEATURE_PING5`, put `/ping5` in the schema, `docs/contracts/api.md` and the OpenAPI path test.
