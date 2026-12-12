#!/usr/bin/env bash
set -euo pipefail

base_url=${1:-http://127.0.0.1:8000}
base_url=${base_url%/}

for attempt in {1..20}; do
  if status=$(curl --silent --max-time 2 --output /dev/null --write-out '%{http_code}' "$base_url/health") &&
    [[ $status == 200 ]]; then
    echo "API health check passed"
    break
  fi
  if [[ $attempt == 20 ]]; then
    echo "API health check did not return HTTP 200 at $base_url/health" >&2
    exit 1
  fi
  sleep 1
done

curl --silent --show-error --fail --max-time 10 \
  --header 'Content-Type: application/json' \
  --data '{"message":"I lost my student card","session_id":"lab09-c1-c2-smoke"}' \
  --write-out '\n%{http_code}' "$base_url/v1/chat" |
  python3 -c '
import json
import sys

body, status = sys.stdin.read().rsplit("\n", 1)
if status != "200":
    sys.exit(f"Expected HTTP 200 from /v1/chat, got {status}")

response = json.loads(body)
source_ids = [source["id"] for source in response["sources"]]
if response["path"] != "llm" or "S26#3" not in source_ids or "Student Affairs" not in response["answer"]:
    sys.exit(f"Expected a Student Affairs answer from the installed prompt and source S26#3, got {response}")

print("Knowledge answer verified (path=llm, source=S26#3, Student Affairs)")
'
