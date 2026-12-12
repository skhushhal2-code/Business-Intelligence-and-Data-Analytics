import logging
import smtplib
from email.message import EmailMessage
import requests
from .config import WEBHOOK_URL, SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASSWORD, ALERT_FROM, ALERT_TO

log = logging.getLogger(__name__)

def send_alert(payload: dict):
    sent = False
    if WEBHOOK_URL:
        try:
            response = requests.post(WEBHOOK_URL, json=payload, timeout=5)
            response.raise_for_status()
            sent = True
        except requests.RequestException:
            log.exception("Webhook alert failed")
    if SMTP_HOST and ALERT_FROM and ALERT_TO:
        try:
            message = EmailMessage()
            message["Subject"] = f"Predictive maintenance alert: {payload['machine_id']}"
            message["From"] = ALERT_FROM
            message["To"] = ", ".join(ALERT_TO)
            message.set_content(
                f"Machine: {payload['machine_id']}\n"
                f"Failure probability within 24h: {payload['failure_probability']:.1%}\n"
                f"Threshold: {payload['threshold']:.1%}\n"
                f"Timestamp: {payload['timestamp']}\n"
            )
            with smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=10) as server:
                server.starttls()
                if SMTP_USER:
                    server.login(SMTP_USER, SMTP_PASSWORD)
                server.send_message(message)
            sent = True
        except Exception:
            log.exception("Email alert failed")
    if not sent:
        log.warning("Alert raised (no alert transport configured): %s", payload)
    return sent
