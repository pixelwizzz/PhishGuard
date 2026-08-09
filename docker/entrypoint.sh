#!/bin/bash
set -e

echo "Starting PhishGuard FastAPI REST Backend on port 8000..."
uvicorn app.api.main:app --host 0.0.0.0 --port 8000 &

echo "Waiting for FastAPI backend to initialize..."
sleep 3

echo "Starting PhishGuard Streamlit UI on port 7860..."
exec streamlit run app/streamlit/app.py --server.port 7860 --server.address 0.0.0.0
