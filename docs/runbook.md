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
