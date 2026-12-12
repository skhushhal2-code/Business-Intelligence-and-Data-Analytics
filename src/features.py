import pandas as pd
from .config import SENSOR_COLUMNS

# Broad physical plausibility bounds prevent extreme corrupt telemetry from dominating.
BOUNDS = {
    "temperature": (0, 180), "vibration": (0, 30), "pressure": (0, 250),
    "rpm": (0, 6000), "current": (0, 150), "humidity": (0, 100)
}

def prepare_features(payload: dict) -> pd.DataFrame:
    row = {}
    for name in SENSOR_COLUMNS:
        value = payload.get(name)
        try:
            value = float(value) if value is not None else float("nan")
        except (TypeError, ValueError):
            value = float("nan")
        low, high = BOUNDS[name]
        if value == value:  # not NaN
            value = min(max(value, low), high)
        row[name] = value
    return pd.DataFrame([row], columns=SENSOR_COLUMNS)

def clean_training_frame(frame: pd.DataFrame) -> pd.DataFrame:
    result = frame[SENSOR_COLUMNS].copy()
    for col in SENSOR_COLUMNS:
        low, high = BOUNDS[col]
        result[col] = pd.to_numeric(result[col], errors="coerce").clip(low, high)
        result[col] = result[col].fillna(result[col].median())
    return result
