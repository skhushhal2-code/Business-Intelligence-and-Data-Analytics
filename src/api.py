from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path
import joblib
import logging
import numpy as np
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field
from .config import MODEL_PATH, ALERT_THRESHOLD, SENSOR_COLUMNS
from .features import prepare_features
from .storage import init_db, insert_event, get_events
from .notifier import send_alert
from .train import train_and_save

logging.basicConfig(level=logging.INFO)
log = logging.getLogger(__name__)
model_bundle = None
last_alert_state = {}

class SensorReading(BaseModel):
    machine_id: str = Field(default="machine-01", min_length=1, max_length=80)
    timestamp: datetime | None = None
    temperature: float | None = None
    vibration: float | None = None
    pressure: float | None = None
    rpm: float | None = None
    current: float | None = None
    humidity: float | None = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    global model_bundle
    init_db()
    path = Path(MODEL_PATH)
    if not path.exists():
        train_and_save()
    model_bundle = joblib.load(path)
    yield

app = FastAPI(title="Predictive Maintenance API", version="1.0.0", lifespan=lifespan)

@app.get("/health")
def health():
    return {"status": "ok", "model_loaded": model_bundle is not None}

@app.post("/ingest")
def ingest(reading: SensorReading):
    if model_bundle is None:
        raise HTTPException(status_code=503, detail="Model is not ready")
    timestamp = reading.timestamp or datetime.now(timezone.utc)
    payload = reading.model_dump()
    features = prepare_features(payload)
    model = model_bundle["model"]
    probability = float(model.predict_proba(features)[0, 1])
    alert = probability >= ALERT_THRESHOLD
    previous = last_alert_state.get(reading.machine_id, False)
    if alert and not previous:
        alert_payload = {
            "machine_id": reading.machine_id,
            "timestamp": timestamp.isoformat(),
            "failure_probability": probability,
            "threshold": ALERT_THRESHOLD,
            "message": "Predicted failure risk exceeded configured threshold."
        }
        send_alert(alert_payload)
        log.warning("Predictive maintenance threshold crossed: %s", alert_payload)
    last_alert_state[reading.machine_id] = alert
    sensors = {name: (None if payload.get(name) is None else float(payload[name])) for name in SENSOR_COLUMNS}
    insert_event(reading.machine_id, timestamp.isoformat(), sensors, probability, alert)
    return {
        "machine_id": reading.machine_id, "timestamp": timestamp.isoformat(),
        "sensors": sensors, "failure_probability": probability,
        "threshold": ALERT_THRESHOLD, "alert": alert
    }

@app.get("/latest")
def latest():
    events = get_events(1)
    return events[0] if events else {}

@app.get("/events")
def events(limit: int = Query(default=100, ge=1, le=1000)):
    return get_events(limit)
