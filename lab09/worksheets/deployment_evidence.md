# Lab 9 — deployment evidence

| Item | Evidence (link / screenshot / command output) |
|---|---|
| `docker compose up --build` works on a teammate's laptop | Passed on Lê Trọng Đại Nghĩa's Windows laptop from a fresh clone of `codex/lab09-integration` at `89c863c`. Docker Desktop 4.101.0, Engine 29.10.1, Compose v5.8.1. [Command output](evidence/deployment-compose.txt). |
| `docker compose ps` shows api healthy | The API was healthy and the UI was running before and after container recreation. [Command output](evidence/deployment-compose.txt). |
| UI answers a question inside containers | The UI answered a synthetic question about tuition for 18 credits and confirmed the thumbs-up. [UI screenshot](evidence/deployment-ui-feedback.png). |
| CI green on the last PR | Both `test` and `docker` passed on the tested integration revision. [GitHub Actions](https://github.com/CS252-Group02/assistant_core_lab/actions/runs/48813367097). |
| image tags used for this release (e.g. 0.9) | `study-assistant-api:0.9` and `study-assistant-ui:0.9`. |
| where the secrets live (not in the repo!) | The local, ignored `.env` supplies the disposable admin key and session salt at runtime. The offline stub requires no live LLM key. |
| (if deployed) public / staging URL | Local laptop deployment only. |

## Persistence after container recreation

`docker compose down` preserved the named volume `lab09-nghia-check_assistant-data`.
After `docker compose up -d --wait`, both container IDs changed, and the admin
endpoint returned the same feedback row with ID `1`, request ID `952c168c4bee`,
and rating `1`. The [before and after output](evidence/deployment-compose.txt)
records both container IDs and the unchanged row.

Codex ran and documented the laptop check. The same account opened the
integration PR. If the course requires a different Dockerfile author and
verifier, another teammate should repeat the fresh-clone check.
