---
title: PhishGuard — Intelligent Phishing URL Detection
emoji: 🛡️
colorFrom: green
colorTo: blue
sdk: docker
app_port: 7860
pinned: false
license: mit
---

# PhishGuard — Intelligent Phishing URL Detection System

PhishGuard is a machine-learning-powered cybersecurity web application that detects and analyzes potentially phishing URLs. A user submits a URL, the system extracts 17 lexical and structural features from it, and a trained classification model predicts whether the URL is legitimate or phishing. The result is returned with a risk score (0–100), a confidence level, and an explainable AI breakdown showing which features drove the decision.

## System Architecture

PhishGuard consists of 4 decoupled layers:

1. **Feature Extraction (`app/features/`)**: Pure deterministic functions extracting 17 URL signals (length, character counts, subdomain depth, IP host detection, suspicious keywords, URL shortener detection, etc.). No live network crawling.
2. **Offline ML Pipeline (`ml/` & `models/`)**: RandomForestClassifier trained on calibrated feature vectors (`dataset/phishing_dataset.csv`), evaluated with Precision (0.9293), Recall (0.9020), F1 (0.9154), and ROC-AUC (0.9443), serialized to `models/phishguard_v1.joblib`.
3. **FastAPI Backend (`app/api/`)**: REST API loading the model once at startup (`/predict` and `/health` endpoints).
4. **Streamlit Console UI (`app/streamlit/`)**: Security-ops dark console interface (`#0B0E11`) communicating with FastAPI over HTTP.

## Quickstart (Local Development)

### 1. Setup Virtual Environment
```bash
python -m venv venv
# On Windows:
.\venv\Scripts\activate
# On Linux/macOS:
source venv/bin/activate

pip install -r requirements.txt
```

### 2. Run Tests
```bash
pytest
```

### 3. Run FastAPI Backend (Port 8000)
```bash
uvicorn app.api.main:app --port 8000 --reload
```

### 4. Run Streamlit UI (Port 7860)
```bash
streamlit run app/streamlit/dashboard.py --server.port 7860
```

## Docker Deployment
```bash
docker build -t phishguard -f docker/Dockerfile .
docker run -p 7860:7860 phishguard
```
