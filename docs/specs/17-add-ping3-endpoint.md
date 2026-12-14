# Spec: #17 Queue check 3: add a /ping3 endpoint

**Ticket:** #17   **Plan:** [docs/plans/17-add-ping3-endpoint.md](../plans/17-add-ping3-endpoint.md)

## User story

As an operator checking the Tasks API, I want a `GET /ping3` endpoint that answers 200, so that I can confirm the service is up and reachable.

## Acceptance criteria

AC1 comes from the ticket, in its words. AC2 and AC3 are derived.

- **AC1.** `GET /ping3` answers 200.
- **AC2** (derived). The endpoint ships behind the environment variable flag `PING3_ENABLED`, off by default. With the flag off, `GET /ping3` answers 404, as an unknown path does today.
- **AC3** (derived). Existing endpoints and the OpenAPI document of the seven existing endpoints are unchanged; Ruff and pytest pass in CI.

## Out of scope

Any change to `/health`, the tasks endpoints, the models or the store. Removing the flag after release (a follow-up).
