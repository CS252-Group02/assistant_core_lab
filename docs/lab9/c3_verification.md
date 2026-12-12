# Lab 09 C3 verification

Issue: [#63](https://github.com/CS252-Group02/assistant_core_lab/issues/63)

Base revision: `935a686` (main). Branch: `test/lab09-c3-compose-runbook`.
Checked on 2026-12-12 in Windows PowerShell.

## Changes

Compose retains ports 8000/8501, the internal API URL, the API health dependency,
and `assistant-data:/data`. The explicit container database URL remains
`sqlite:////data/assistant.db`. API/UI image tags can now be selected separately
through `API_IMAGE_TAG` and `UI_IMAGE_TAG`, defaulting to `0.9`.

The [runbook](../runbook.md) documents startup, health, logs, runtime settings,
authenticated feedback persistence after recreation, and switching to retained
previous image tags without building or pulling. Public API and schema unchanged.

## Current results

| Check | Result |
|---|---|
| Existing pytest suite | 216 passed; one existing Starlette/AnyIO deprecation warning |
| Ruff | All checks passed |
| `python scripts/check_lab9.py` | 19 OK, 0 to fix |
| Static YAML assertions | 12 passed: ports, API URL, dependency, health check, mount/declaration, explicit DB URL, unchanged local default, env file, and both image overrides |
| PowerShell syntax | All 11 runbook code blocks parsed without errors; commands were not executed |
| `git diff --check` | Passed |
| Resolved `docker compose config` | Pending: Docker unavailable on this machine |
| Fresh two-service startup and UI chat | Pending: Docker unavailable on this machine |
| Fresh down/up feedback persistence | Pending: Docker unavailable on this machine |
| Previous-image rollback and retained feedback | Pending: Docker and previous image pair unavailable on this machine |

The static YAML assertions confirm the literal service-level database override;
they do not substitute for Compose interpolation or container execution.
Temporary verification scripts and pytest artifacts are in ignored `.lab5-tmp/`.

## Historical evidence and remaining acceptance

The team's earlier [deployment output](../../lab09/worksheets/evidence/deployment-compose.txt)
at `89c863c` records both services working and the same positive feedback row
after `down` / `up`. This is historical evidence, not a fresh check of this branch
or proof of the new rollback instructions.

Before merge, a Docker-capable verifier should follow the runbook, retaining the
same Compose project throughout. Verify resolved configuration privately while
the local `.env` uses its example relative SQLite URL; confirm the API's resolved
URL is still `sqlite:////data/assistant.db`. Do not publish expanded secrets.
Record the tested revision and image tags, before/after container IDs, API health,
working UI chat, and identical feedback ID/request ID/rating after recreation.
Repeat health, UI chat, and the original feedback lookup after selecting a real,
available, previously verified image pair. Append actual results here; leave
unexecuted checks pending. CI must also pass on the PR head.
