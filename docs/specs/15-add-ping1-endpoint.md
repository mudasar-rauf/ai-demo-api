# Spec: #15 Queue check 1: add a /ping1 endpoint

**Ticket:** #15   **Plan:** [docs/plans/15-add-ping1-endpoint.md](../plans/15-add-ping1-endpoint.md)

## User story

As an operator checking the factory's queue, I want the Tasks API to answer `GET /ping1` with 200, so that I can confirm the change reached a running API.

## Acceptance criteria

AC1 comes from the ticket, in its words. AC2 to AC4 are derived.

- **AC1.** `GET /ping1` answers 200.
- **AC2** (derived). The endpoint ships behind the feature flag `FEATURE_PING1`, off by default. With the flag off, `GET /ping1` answers 404 `{"detail": "Not Found"}`; with it on (`FEATURE_PING1=1`, `true` or `on`, any case), it answers 200 `{"status": "ok"}`.
- **AC3** (derived). The OpenAPI schema declares `GET /ping1` alongside the existing seven endpoints; every existing endpoint behaves as before.
- **AC4** (derived). `docs/contracts/api.md` lists `GET /ping1`, its response and its flag. Ruff and pytest pass in CI.

## Out of scope

Any other endpoint, the store, the task models, and any flag service (the repository has none).
