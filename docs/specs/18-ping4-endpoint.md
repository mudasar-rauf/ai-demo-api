# Spec: #18 Queue check 4: add a /ping4 endpoint

**Ticket:** #18   **Plan:** [docs/plans/18-ping4-endpoint.md](../plans/18-ping4-endpoint.md)

## User story

As an operator of the Tasks API, I want a `GET /ping4` endpoint that answers 200, so that I can check the API is reachable on that path.

## Acceptance criteria

AC1 comes from the ticket, in its words. AC2 and AC3 are derived.

- **AC1.** `GET /ping4` answers 200.
- **AC2** (derived). `/ping4` ships behind the environment flag `FEATURE_PING4`, off by default. With the flag off, `GET /ping4` answers `404 {"detail": "Not Found"}`, the same as any unknown path; with it on (`FEATURE_PING4=1`), AC1 holds and the body is `{"status": "ok"}`.
- **AC3** (derived). No existing endpoint or test changes behaviour; Ruff and pytest pass in CI.

## Out of scope

Any change to `/health`, the task endpoints, the models or the store. Removing the flag once released (a follow-up).
