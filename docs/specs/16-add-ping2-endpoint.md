# Spec: #16 Queue check 2: add a /ping2 endpoint

**Ticket:** #16   **Plan:** [docs/plans/16-add-ping2-endpoint.md](../plans/16-add-ping2-endpoint.md)

## User story

As an operator checking the factory's queue, I want the Tasks API to answer `GET /ping2` with 200, so that I can confirm the change reached a running API.

## Acceptance criteria

AC1 comes from the ticket, in its words. AC2 to AC4 are derived.

- **AC1.** `GET /ping2` answers 200.
- **AC2** (derived). The endpoint ships behind the feature flag `FEATURE_PING2`, off by default. With the flag off, `GET /ping2` answers 404 `{"detail": "Not Found"}`; with it on (`FEATURE_PING2=1`, `true` or `on`, any case), it answers 200 `{"status": "ok"}`.
- **AC3** (derived). The OpenAPI schema declares `GET /ping2` alongside the existing endpoints; every existing endpoint behaves as before.
- **AC4** (derived). `docs/contracts/api.md` lists `GET /ping2`, its response and its flag. Ruff and pytest pass in CI.

## Out of scope

Any other endpoint (including `/ping1`, issue #15), the store, the task models, and any flag service (the repository has none).
