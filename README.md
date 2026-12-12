# Predictive Maintenance Dashboard

An end-to-end, locally runnable predictive-maintenance demo using simulated streaming sensor data, a Random Forest classifier, FastAPI model serving, a Streamlit dashboard, webhook/email alerts, and Docker Compose.

## Architecture

```text
Synthetic sensor generator
        |
        v
 FastAPI ingestion API <---- Streamlit dashboard (live polling)
        |
        +--> feature validation / missing-value handling
        |
        +--> Random Forest model (failure within next 24h)
        |
        +--> alert threshold (default 0.70) --> webhook and/or SMTP
        |
        +--> SQLite event store
```

The generator is used instead of Kafka so the complete project runs on a laptop without a broker. The ingestion API is the stream boundary; it can later be replaced with a Kafka consumer without changing model inference or dashboard code.

## Features

- Six sensor metrics: temperature, vibration, pressure, rotational speed, current, and humidity.
- Synthetic historical labeled data and a trained Random Forest binary classifier.
- Prediction probability for failure within 24 hours.
- FastAPI endpoints for health, metrics, predictions, events, and manual ingestion.
- Streamlit dashboard with live values, probability, status, recent history, and alert feed.
- Threshold-based alerts to a webhook and/or SMTP email.
- Input validation, missing-value imputation, clipping, model artifact persistence, and SQLite event history.
- Docker Compose deployment and basic tests.

> This is an educational demo using synthetic data. Its probabilities are not suitable for safety-critical maintenance decisions without real labeled data, validation, monitoring, and engineering review.

## Quick start (Docker)

1. Install Docker Desktop / Docker Engine and Docker Compose.
2. Copy `.env.example` to `.env` and adjust values if needed.
3. Run:

   ```bash
   docker compose up --build
   ```

4. Open:
   - Dashboard: http://localhost:8501
   - API docs: http://localhost:8000/docs
   - Health: http://localhost:8000/health

The generator begins sending readings automatically. The model is trained on startup if `artifacts/model.joblib` does not exist.

## Run locally without Docker

Requires Python 3.11+.

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
source .venv/bin/activate
pip install -r requirements.txt
python -m src.train
```

Terminal 1:
```bash
uvicorn src.api:app --host 0.0.0.0 --port 8000
```

Terminal 2:
```bash
python -m src.generator
```

Terminal 3:
```bash
streamlit run dashboard/app.py
```

## API

- `GET /health` – service and model status.
- `GET /latest` – latest sensor reading and prediction.
- `GET /events?limit=100` – recent readings and predictions.
- `POST /ingest` – submit a sensor reading and receive prediction.

Example:

```bash
curl -X POST http://localhost:8000/ingest \
  -H "Content-Type: application/json" \
  -d '{
    "machine_id":"press-01",
    "timestamp":"2026-12-12T10:00:00Z",
    "temperature":91.2,
    "vibration":8.4,
    "pressure":72.0,
    "rpm":1450,
    "current":18.2,
    "humidity":55.0
  }'
```

## Alert configuration

Set these in `.env`:

- `ALERT_THRESHOLD=0.70`
- `WEBHOOK_URL=` optional HTTP endpoint receiving a JSON POST.
- `SMTP_HOST=`, `SMTP_PORT=587`, `SMTP_USER=`, `SMTP_PASSWORD=`
- `ALERT_FROM=`, `ALERT_TO=` (comma-separated recipients)

Alerts fire when probability is greater than or equal to the threshold. To avoid alert storms, the API sends an alert only when a machine crosses from below-threshold to above-threshold; it can alert again after probability falls below threshold and crosses again.

For webhook testing, use a service such as webhook.site and put its generated URL in `WEBHOOK_URL`. Never commit real credentials.

## Training on real data

Replace `src/data.py:create_training_data()` with a loader for historical, timestamped machine data. Required target:

- `failure_within_24h`: 1 if a failure occurred within the next 24 hours, otherwise 0.

Use only features available at prediction time. Avoid leakage from future measurements or maintenance outcomes. Validate chronologically (time-based split), evaluate precision, recall, F1, ROC-AUC, and calibration, and select the alert threshold based on maintenance capacity and the relative costs of missed failures vs false alarms.

## Operational runbook

### Deploy
1. Review `.env.example`; provide secrets through deployment secrets, not source control.
2. Build and start: `docker compose up --build -d`.
3. Verify `GET /health` reports `model_loaded: true`.
4. Open the dashboard and confirm sensor timestamps advance.
5. Send a test reading to `/ingest` and verify it appears in the dashboard and `/events`.

### Monitor
- API availability and request errors.
- Sensor freshness and missing-value rate.
- Probability distribution and alert volume per machine.
- Model performance once actual outcomes are available (precision/recall and drift).
- Disk usage for SQLite; use managed PostgreSQL/TimescaleDB for production scale.

### Troubleshoot
- Model missing: run `python -m src.train` or rebuild the API container.
- Dashboard cannot connect: confirm API is healthy and `API_URL` is `http://api:8000` inside Compose; use `http://localhost:8000` outside Docker.
- No alerts: check threshold, webhook/SMTP settings, and API logs.
- Stale readings: check generator logs and `GET /latest`.

### Stop / reset
```bash
docker compose down
```
To remove the local database and model artifacts, delete `data/maintenance.db` and `artifacts/model.joblib` after stopping the services.

## Project structure

```text
.
├── dashboard/app.py
├── src/
│   ├── api.py
│   ├── config.py
│   ├── data.py
│   ├── features.py
│   ├── generator.py
│   ├── notifier.py
│   ├── storage.py
│   └── train.py
├── tests/test_features.py
├── artifacts/.gitkeep
├── data/.gitkeep
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── .env.example
└── .gitignore
```
