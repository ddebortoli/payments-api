#!/bin/bash

echo "Starting bot service with auto-reload..."
uvicorn main:app --host 0.0.0.0 --port 8000 --reload --reload-dir /app
