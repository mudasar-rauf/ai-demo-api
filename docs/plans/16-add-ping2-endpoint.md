# Technical Plan: #16 Queue check 2: add a /ping2 endpoint

**Ticket:** #16   **Spec:** [docs/specs/16-add-ping2-endpoint.md](../specs/16-add-ping2-endpoint.md)   **Status:** Draft

## 1. Summary

Add `GET /ping2` to `app/main.py`, next to `GET /health`, answering 200 with the existing `Health` model (`{"status": "ok"}`). It ships behind the environment variable `FEATURE_PING2`, off by default: the route is always registered (so OpenAPI is stable) and reads the flag on each request, answering 404 when it is off. One small task (S).

## 2. Requirements

### Acceptance criteria

| ID | Criterion | Source |
|---|---|---|
| AC1 | `GET /ping2` answers 200 | ticket |
| AC2 | Behind `FEATURE_PING2`, off by default: off → 404 `{"detail": "Not Found"}`; on (`1`/`true`/`on`, any case) → 200 `{"status": "ok"}` | derived |
| AC3 | OpenAPI declares `GET /ping2` with the existing endpoints; existing endpoints unchanged | derived |
| AC4 | `docs/contracts/api.md` documents `GET /ping2` and its flag; Ruff and pytest pass in CI | derived |

### Out of scope

Other endpoints (`/ping1` is #15's), the store, task models, a flag service.

### Assumptions

- The ticket names no body; reusing `Health` (`{"status": "ok"}`) is the simplest body already in the contract.
- No auth, no CORS change: the app has neither per route.
- The ticket does not say "no feature flag", so the factory default applies: a flag, off by default. AC1 holds with the flag on.

## 3. Current state

- `app/main.py` builds the app, adds CORS, defines `GET /health` (`response_model=Health`, `tags=["health"]`) and includes the routers. No feature flags or environment reads exist in `app/` on `main`.
- `app/models.py` `Health` has `status: Literal["ok"]`.
- `tests/test_health.py` tests `/health` with the `client` fixture (`tests/conftest.py`) and asserts the exact set of OpenAPI endpoints in `test_openapi_declares_the_seven_endpoints`.
- Issue #15 (draft PR #22, not merged) plans the same shape for `/ping1` with `FEATURE_PING1`. This plan follows the same pattern so the two read alike.

## 4. Proposed design

In `app/main.py`:

```python
PING2_FLAG = "FEATURE_PING2"

def ping2_enabled() -> bool:
    return os.environ.get(PING2_FLAG, "").strip().lower() in {"1", "true", "on"}

@app.get("/ping2", response_model=Health, tags=["health"])
def ping2() -> Health:
    if not ping2_enabled():
        raise HTTPException(status_code=404, detail="Not Found")
    return Health(status="ok")
```

The flag is read per request, so tests toggle it with `monkeypatch.setenv`/`delenv` without reloading the app. `detail="Not Found"` matches FastAPI's own 404 for an unknown path, so with the flag off the endpoint looks absent.

| File | Change |
|---|---|
| `app/main.py` | `ping2_enabled()`, `GET /ping2`; import `os`, `HTTPException` |
| `tests/test_health.py` | ping2 tests; add `("GET", "/ping2")` to the OpenAPI set (rename the test so its name does not state a count) |
| `docs/contracts/api.md` | status table row, endpoints table row, a `### GET /ping2` section naming the flag |
| `README.md` | mention `/ping2` in the `app/main.py` row |

## 5. Key decisions

| Decision | Choice | Rationale | Alternatives rejected |
|---|---|---|---|
| Flag mechanism | env var `FEATURE_PING2`, read per request | No flag service is linked; factory default is an env var off by default; per-request read keeps tests simple | Register the route only when set at import: needs a module reload in tests and makes OpenAPI depend on the environment |
| Where | `app/main.py`, beside `/health` | Same kind of endpoint | new `app/routes/ping.py` |
| Body | `Health` | Already in the contract | new model |
| Independence from #15 | Build on `main`, not on #15's branch | #15 is unmerged; the issues are independent | Sharing one flag helper with #15: couples two throwaway issues; follow-up if both land |

## 6. Implementation tasks

### T1. Add `GET /ping2` behind `FEATURE_PING2` (S)
- Goal: AC1–AC4.
- Changes: `app/main.py`, `tests/test_health.py`, `docs/contracts/api.md`, `README.md`.
- Details: as section 4. Write the tests first.
- Done when: the tests below pass; `ruff check .`, `ruff format --check .`, `pytest` pass.
- Tests (in `tests/test_health.py`, using `client` and `monkeypatch`):
  - flag unset → 404 `{"detail": "Not Found"}`;
  - `FEATURE_PING2` in `0`, `false` → 404;
  - `FEATURE_PING2` in `1`, `true`, `TRUE`, `on` → 200 `{"status": "ok"}` (parametrize);
  - OpenAPI set includes `("GET", "/ping2")`;
  - `/health` tests unchanged and still pass.
- Depends on: none.

## 7. Test strategy

| AC | Task | Type | Verifies |
|---|---|---|---|
| AC1 | T1 | API (TestClient) | flag on → 200 |
| AC2 | T1 | API (TestClient) | default off → 404; on values → 200 `{"status": "ok"}` |
| AC3 | T1 | unit (OpenAPI) + existing suite | endpoint declared; nothing else changed |
| AC4 | T1 | review + CI | contract updated; Ruff and pytest green |

Regression risk: the OpenAPI endpoint-set test must be updated in the same commit. If #15 merges first, its `/ping1` entry must be kept in that set when rebasing.

## 8. Rollout and rollback

Feature flag `FEATURE_PING2` (environment variable), off by default, so merging changes nothing for clients. Release: set `FEATURE_PING2=1` in the API's environment and restart. Roll back: unset it (or set `0`); reverting the PR is also safe. No migrations, no config files.

## 9. Risks

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| Flag left on in a test leaks to others | Low | flaky tests | use `monkeypatch`, which restores the environment |
| Merge conflict with #15 in `app/main.py`, `tests/test_health.py`, the contract | Medium | small rebase | the changes are additive; keep both entries |

## 11. Open questions

None.

## 12. Follow-ups

If both #15 and #16 land, fold `ping1_enabled`/`ping2_enabled` into one `flag_enabled(name)` helper.
