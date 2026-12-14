# Spec: #20 Add a /version endpoint

**Ticket:** #20   **Plan:** [docs/plans/20-add-version-endpoint.md](../plans/20-add-version-endpoint.md)

## User story

As someone operating or checking the Tasks API, I want `GET /version` to return the build version as JSON, so that I can tell which build of the API is running.

## Acceptance criteria

AC1 comes from the ticket, in its words. AC2 to AC4 are derived.

- **AC1.** `GET /version` answers 200 with a `version` field.
- **AC2** (derived). The `version` field is a non-empty string holding the build version, the package version declared in `pyproject.toml` (today `"0.1.0"`). The body is exactly `{"version": "<version>"}`.
- **AC3** (derived). The endpoint ships behind the environment variable `TASKS_API_VERSION_ENDPOINT`, off by default. While the flag is off, `GET /version` answers `404 {"detail": "Not Found"}`, as an unknown path does. Only the value `"1"`, `"true"`, `"yes"` or `"on"` (case-insensitive) turns it on.
- **AC4** (derived). Existing endpoints, `GET /health` included, are unchanged; `docs/contracts/api.md` documents `GET /version` and its `Version` model; Ruff and pytest pass in CI.

## Out of scope

Git commit SHA, build time or other build metadata; authentication; any change to `/health`.
