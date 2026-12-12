import json
import sqlite3
from pathlib import Path
from .config import DATABASE_PATH

def connect():
    Path(DATABASE_PATH).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DATABASE_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with connect() as conn:
        conn.execute('''CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            machine_id TEXT NOT NULL,
            timestamp TEXT NOT NULL,
            sensors_json TEXT NOT NULL,
            failure_probability REAL NOT NULL,
            alert INTEGER NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )''')
        conn.commit()

def insert_event(machine_id, timestamp, sensors, probability, alert):
    with connect() as conn:
        conn.execute(
            "INSERT INTO events(machine_id,timestamp,sensors_json,failure_probability,alert) VALUES(?,?,?,?,?)",
            (machine_id, timestamp, json.dumps(sensors), float(probability), int(alert))
        )
        conn.commit()

def get_events(limit=100):
    with connect() as conn:
        rows = conn.execute(
            "SELECT * FROM events ORDER BY id DESC LIMIT ?", (max(1, min(int(limit), 1000)),)
        ).fetchall()
    output = []
    for row in rows:
        item = dict(row)
        item["sensors"] = json.loads(item.pop("sensors_json"))
        item["alert"] = bool(item["alert"])
        output.append(item)
    return output
