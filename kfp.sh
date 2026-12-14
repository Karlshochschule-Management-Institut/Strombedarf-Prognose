#!/bin/bash
# Führt ein Python-Skript mit dem KFP SDK 2.18.2 in einem Container aus.
# Aufruf: ./kfp.sh taxi_pipeline.py   oder   ./kfp.sh starten.py taxi_pipeline.yaml baeume=10
# Beim ersten Aufruf baut es einmal ein kleines Image kfp-sdk:2.18.2, das dauert etwa eine Minute.
set -e
if ! docker image inspect kfp-sdk:2.18.2 >/dev/null 2>&1; then
  printf 'FROM python:3.14-slim\nRUN pip install --no-cache-dir -q kfp==2.18.2\n' | docker build -q -t kfp-sdk:2.18.2 -
fi
docker run --rm --network host --mount "type=bind,src=$PWD,target=/work" -w /work kfp-sdk:2.18.2 python "$@"
