#!/bin/bash
cd "$(dirname "$0")"
source venv311/bin/activate
HOST="${HOST:-0.0.0.0}"
PORT="${PORT:-8000}"
chainlit run app.py --host "$HOST" --port "$PORT"
