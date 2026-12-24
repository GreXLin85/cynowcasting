#!/usr/bin/env bash
# Kullanım: experiments/demo_api.sh <rain|stale|nodata|real> — :8000'deki API'yi senaryoyla yeniden başlatır.
set -e
cd "$(dirname "$0")/../engine"
pkill -f "uvicorn cynowcast.service.api" || true
sleep 1
if [ "$1" = "real" ]; then
  setsid nohup uv run uvicorn cynowcast.service.api:app --host 127.0.0.1 --port 8000 > ../data/logs/api.log 2>&1 &
else
  CYNOWCAST_DATA=../data/demo/$1 setsid nohup uv run uvicorn cynowcast.service.api:app --host 127.0.0.1 --port 8000 > /dev/null 2>&1 &
fi
for i in $(seq 1 20); do curl -sf localhost:8000/v1/status > /dev/null && break; sleep 0.5; done
