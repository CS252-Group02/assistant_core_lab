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
