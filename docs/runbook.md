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

## Verify feedback survives container recreation

Start both services as above and keep this PowerShell session open. Enter the
admin key from your local `.env` without printing it:

```powershell
$adminSecret = Read-Host 'Local API_ADMIN_KEY' -AsSecureString
$adminCredential = [pscredential]::new('admin', $adminSecret)
$headers = @{ 'X-API-Key' = $adminCredential.GetNetworkCredential().Password }
$chatBody = @{ message = 'Where is the library?'; session_id = 'c3-synthetic' } | ConvertTo-Json
$chat = Invoke-RestMethod http://localhost:8000/v1/chat -Method Post -ContentType 'application/json' -Body $chatBody
$voteBody = @{ request_id = $chat.request_id; rating = 1 } | ConvertTo-Json
$vote = Invoke-RestMethod http://localhost:8000/v1/feedback -Method Post -ContentType 'application/json' -Body $voteBody
$before = @(Invoke-RestMethod 'http://localhost:8000/v1/feedback?limit=100' -Headers $headers)
$saved = @($before | Where-Object { $_.id -eq $vote.id -and $_.request_id -eq $chat.request_id -and $_.rating -eq 1 })
if ($saved.Count -ne 1) { throw 'Thumbs-up not found before recreation' }
$beforeApi = docker compose ps -q api
$beforeUi = docker compose ps -q ui
docker compose down
docker compose up -d --no-build --wait --wait-timeout 120
docker compose ps
Invoke-RestMethod http://localhost:8000/health
$afterApi = docker compose ps -q api
$afterUi = docker compose ps -q ui
if (-not $afterApi -or -not $afterUi -or $beforeApi -eq $afterApi -or $beforeUi -eq $afterUi) {
    throw 'Both containers must be recreated and running'
}
$after = @(Invoke-RestMethod 'http://localhost:8000/v1/feedback?limit=100' -Headers $headers)
$retained = @($after | Where-Object { $_.id -eq $vote.id -and $_.request_id -eq $chat.request_id -and $_.rating -eq 1 })
if ($retained.Count -ne 1) { throw 'Original thumbs-up missing after recreation' }
$retained | Select-Object id, request_id, rating, created_at
```

Reopen the UI and verify chat still works. Record the revision, image tags,
container IDs before/after, health result, and unchanged feedback row. Run this
check without concurrent feedback traffic so the target remains within the
latest 100 rows. Never include `$headers`, `.env`, or admin-key values in evidence.

## Release and rollback

Merge only after CI and the required runtime checks pass. Record both tested
image tags and retain those images before upgrading. A Git release tag alone
does not create a Docker image. Build a new pair under new, unique tags:

```powershell
$env:API_IMAGE_TAG = 'candidate-api'
$env:UI_IMAGE_TAG = 'candidate-ui'
docker compose build
docker compose up -d --no-build --wait --wait-timeout 120
```

Replace these example tags with the team's actual release tags. For rollback,
select the previously verified pair already present locally (use `docker image
ls` to find them), then recreate services **without building or pulling**:

```powershell
$env:API_IMAGE_TAG = Read-Host 'Previously verified local API image tag'
$env:UI_IMAGE_TAG = Read-Host 'Previously verified local UI image tag'
if ([string]::IsNullOrWhiteSpace($env:API_IMAGE_TAG) -or [string]::IsNullOrWhiteSpace($env:UI_IMAGE_TAG)) {
    throw 'Both previous image tags are required'
}
docker image inspect "study-assistant-api:$env:API_IMAGE_TAG" "study-assistant-ui:$env:UI_IMAGE_TAG" --format '{{.Id}}'
if ($LASTEXITCODE -ne 0) { throw 'Previous images must be available locally before rollback' }
docker compose up -d --no-build --pull never --force-recreate --wait --wait-timeout 120
docker compose ps
Invoke-RestMethod http://localhost:8000/health
```

Keep the same `COMPOSE_PROJECT_NAME`, `.env`, salt, and volume. Reopen the UI,
check chat, and rerun the `$after` / `$retained` lookup from the persistence
section to confirm the original thumbs-up is still present. Record the selected
tags and results. Do not claim rollback was exercised if previous images are
unavailable. An image rollback assumes schema compatibility; stop and assess
database recovery separately if a future release makes incompatible changes.

For a later return to the default `0.9` tags, remove these shell overrides
(also remove any tag overrides you deliberately added to `.env`):

```powershell
Remove-Item Env:API_IMAGE_TAG, Env:UI_IMAGE_TAG -ErrorAction SilentlyContinue
```

After completing authenticated checks, clear the in-memory credentials:

```powershell
Remove-Variable headers, adminCredential, adminSecret -ErrorAction SilentlyContinue
```
