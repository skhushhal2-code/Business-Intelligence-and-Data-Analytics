import logging
import random
import time
from datetime import datetime, timezone
import requests
from .config import GENERATOR_API_URL, GENERATOR_INTERVAL_SECONDS

logging.basicConfig(level=logging.INFO)
log = logging.getLogger(__name__)

def generate_reading():
    # Slow degradation plus noise produces occasional high-risk readings.
    stress = random.random()
    return {
        "machine_id": "press-01",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "temperature": round(random.gauss(68 + stress * 23, 4), 2),
        "vibration": round(max(0, random.gauss(2.1 + stress * 5.2, 0.7)), 2),
        "pressure": round(random.gauss(88 - stress * 17, 5), 2),
        "rpm": round(random.gauss(1500 - stress * 130, 45), 2),
        "current": round(random.gauss(12 + stress * 7, 1.2), 2),
        "humidity": round(min(100, max(0, random.gauss(45 + stress * 8, 6))), 2)
    }

def main():
    endpoint = GENERATOR_API_URL.rstrip("/") + "/ingest"
    log.info("Sending simulated sensor data to %s", endpoint)
    while True:
        try:
            response = requests.post(endpoint, json=generate_reading(), timeout=5)
            response.raise_for_status()
            result = response.json()
            log.info("%s probability=%.3f alert=%s", result["machine_id"],
                     result["failure_probability"], result["alert"])
        except requests.RequestException:
            log.exception("Could not send sensor reading")
        time.sleep(GENERATOR_INTERVAL_SECONDS)

if __name__ == "__main__":
    main()
