import os
from dotenv import load_dotenv

load_dotenv()

ALERT_THRESHOLD = float(os.getenv("ALERT_THRESHOLD", "0.70"))
DATABASE_PATH = os.getenv("DATABASE_PATH", "data/maintenance.db")
MODEL_PATH = os.getenv("MODEL_PATH", "artifacts/model.joblib")
GENERATOR_INTERVAL_SECONDS = float(os.getenv("GENERATOR_INTERVAL_SECONDS", "2"))
GENERATOR_API_URL = os.getenv("GENERATOR_API_URL", "http://localhost:8000")
WEBHOOK_URL = os.getenv("WEBHOOK_URL", "")
SMTP_HOST = os.getenv("SMTP_HOST", "")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USER = os.getenv("SMTP_USER", "")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "")
ALERT_FROM = os.getenv("ALERT_FROM", "")
ALERT_TO = [x.strip() for x in os.getenv("ALERT_TO", "").split(",") if x.strip()]

SENSOR_COLUMNS = ["temperature", "vibration", "pressure", "rpm", "current", "humidity"]
