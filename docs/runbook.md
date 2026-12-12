# Study Assistant runbook

Run commands from the repository root in **PowerShell** with Docker Desktop
running Linux containers and Docker Compose v2 or later. Keep the same checkout
and Compose project name throughout startup, persistence checks, and rollback.

## Start with Docker

Create `.env` only if it does not already exist:

```powershell
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
```

Edit `.env` locally: replace `API_ADMIN_KEY` and `SESSION_SALT` with private
values and keep `LLM_PROVIDER=stub` for an offline check. Keep the salt stable
across restarts. Never commit `.env` or include secrets in logs/screenshots.

```powershell
$env:COMPOSE_PROJECT_NAME = 'study-assistant'
docker compose version
docker compose config --quiet
docker compose up --build -d --wait --wait-timeout 120
docker compose ps
Invoke-RestMethod http://localhost:8000/health
```

Expect API `healthy`, UI running, and health status `ok` with version `1.0.0`.
Open <http://localhost:8501> and ask `Where is the library?`.
API documentation is at <http://localhost:8000/docs>.

The UI talks to `http://api:8000` inside the Compose network and starts after
the API health check passes. Your browser uses the published host ports 8501
and 8000. The UI being running alone does not prove chat works; check it in
the browser.

```powershell
docker compose logs --tail 100 api ui
docker compose logs -f api
# Ctrl+C stops following logs; containers keep running.
docker compose down
```

`down` stops and removes the containers while keeping the database volume.
Do not use `down -v` when preserving feedback.

## Start without Docker

```powershell
pip install -r requirements.txt -r requirements-ui.txt
pip install -e .
uvicorn assistant_api.main:create_app --factory --host 127.0.0.1 --port 8000
```

In a second terminal, from the repository root:

```powershell
$env:ASSISTANT_API_URL = 'http://127.0.0.1:8000'
streamlit run ui/app.py --server.port 8501
```

## Runtime configuration and troubleshooting

The API receives settings from the local `.env` at container creation. Compose
explicitly overrides `DATABASE_URL` with `sqlite:////data/assistant.db`; the
local `.env.example` default `sqlite:///assistant.db` cannot redirect container
writes outside the mounted `assistant-data:/data` volume. Outside Docker,
the local relative path still applies. The named volume is scoped to the Compose
project, so a different project name creates a different database volume.

`API_IMAGE_TAG` and `UI_IMAGE_TAG` select images independently and default to
`0.9`. PowerShell environment variables override matching Compose interpolation
values in `.env`. The UI's API URL is explicitly `http://api:8000` in Compose.

After editing API runtime settings in `.env`, recreate the API:

```powershell
docker compose up -d --no-build --force-recreate --wait api
```

`docker compose restart` does not apply changed environment variables. Keep the
session salt unchanged to preserve the meaning of existing session hashes.
Use `docker compose config --quiet` for validation; the full config output can
contain expanded secrets and must not be copied into evidence.

| Symptom | Check and action |
|---|---|
| Docker command unavailable or daemon unreachable | Install/start Docker Desktop, enable Linux containers, then run `docker version`. |
| Port 8000 or 8501 already allocated | Stop the conflicting local API/UI or other Compose project, then retry startup. |
| UI cannot reach backend | Check `docker compose ps` and `docker compose logs --tail 100 api ui`; the UI must use `http://api:8000`. |
| API unhealthy or chat returns 500 | Review API logs and local settings; confirm the mounted `/data` is writable by the image's non-root user. |
| Answers unexpectedly abstain | Check the packaged knowledge base and `KB_DIR`; use the stub provider for the offline smoke check. |
| Admin feedback returns 401 | Use the current API container's `API_ADMIN_KEY` in the `X-API-Key` header. Recreate the API after changing the key. |
| Feedback appears missing | Confirm the same Compose project and named volume are being used; do not remove the volume. |
