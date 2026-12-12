# Runbook — Study Assistant

## Start (local, with Docker)
```
cp .env.example .env          # edit values; never commit .env
docker compose up --build     # UI http://localhost:8501, API http://localhost:8000/docs
docker compose logs -f api    # follow API logs
docker compose down           # stop (the database volume is kept)
```

## Start (without Docker)
```
pip install -r requirements.txt -r requirements-ui.txt && pip install -e .
uvicorn assistant_api.main:create_app --factory       # terminal 1
streamlit run ui/app.py                               # terminal 2
```

## Health
| Check | Command | Healthy |
|---|---|---|
| API alive | `curl localhost:8000/health` | `{"status":"ok"}` |
| Containers | `docker compose ps` | `api` is `healthy`, `ui` is `running` |

## Verify the standalone API image

From the repository root, use Docker, Bash, `curl`, and Python 3. The offline stub uses the bundled prompt and knowledge base without an API key.

```bash
docker build -t study-assistant-api:0.9 .
docker run -d --name lab09-api-smoke -p 127.0.0.1:8000:8000 \
  -e LLM_PROVIDER=stub study-assistant-api:0.9
bash scripts/smoke_api_container.sh
docker exec lab09-api-smoke sh -ec 'test "$(id -u)" -ne 0 && test -s /data/assistant.db'
docker rm -f lab09-api-smoke
```

The script prints a health confirmation and verifies that the lost-student-card answer cites `S26#3`. If verification fails, inspect `docker logs lab09-api-smoke` before removing the container. If port `8000` is already in use, change the published host port and pass the matching URL to the script.

## Common problems
| Symptom | Likely cause | Action |
|---|---|---|
| UI says backend not reachable | API container not healthy, or wrong `ASSISTANT_API_URL` | `docker compose ps`, `docker compose logs api` |
| every answer "I don't know" | knowledge base not in the image | check `data/kb/` is copied (`COPY data/ data/`) |
| 500 on `/v1/chat` | bad `.env` value | `docker compose logs api`; compare with `.env.example` |

## Release and rollback
1. Merge to `main` only when CI is green.
2. After independent verification, tag the release `v0.9-deploy`.
3. Build images with the tag: `docker build -t study-assistant-api:0.9 .`
4. **Rollback:** run the previous image tag (`study-assistant-api:0.8`), or `git revert` the bad commit and let CI rebuild.

## Secrets
- `.env` on the machine that runs the service; GitHub **Actions secrets** for CI.
- Never in the image, the repository, logs or screenshots.
