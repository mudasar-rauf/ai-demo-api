# Spec: #19 Queue check 5: add a /ping5 endpoint

**Ticket:** #19   **Plan:** [docs/plans/19-ping5-endpoint.md](../plans/19-ping5-endpoint.md)

## User story

As an operator of the Tasks API, I want a `GET /ping5` endpoint that answers 200, so that I can check the API is reachable on that path.

## Acceptance criteria

AC1 comes from the ticket, in its words. AC2 and AC3 are derived.

- **AC1.** `GET /ping5` answers 200.
- **AC2** (derived). `/ping5` ships behind the environment flag `FEATURE_PING5`, off by default. With the flag off, `GET /ping5` answers `404 {"detail": "Not Found"}`, the same as any unknown path; with it on (`FEATURE_PING5=1`), AC1 holds and the body is `{"status": "ok"}`.
- **AC3** (derived). No existing endpoint or test changes behaviour; Ruff and pytest pass in CI.

## Out of scope

Any change to `/health`, the task endpoints, the models or the store. Removing the flag once released (a follow-up).
