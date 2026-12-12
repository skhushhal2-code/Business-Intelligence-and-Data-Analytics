import os
import time
import requests
import pandas as pd
import streamlit as st

API_URL = os.getenv("API_URL", "http://localhost:8000").rstrip("/")
st.set_page_config(page_title="Predictive Maintenance", page_icon="🏭", layout="wide")
st.title("🏭 Predictive Maintenance Dashboard")
st.caption("Live simulated telemetry • Random Forest • 24-hour failure risk")

with st.sidebar:
    st.header("Dashboard controls")
    refresh = st.slider("Refresh interval (seconds)", 1, 15, 3)
    limit = st.slider("History rows", 20, 300, 100, 20)
    st.caption(f"API: {API_URL}")

placeholder = st.empty()
while True:
    try:
        latest_response = requests.get(f"{API_URL}/latest", timeout=3)
        latest_response.raise_for_status()
        latest = latest_response.json()
        history_response = requests.get(f"{API_URL}/events", params={"limit": limit}, timeout=3)
        history_response.raise_for_status()
        events = history_response.json()

        with placeholder.container():
            if not latest:
                st.info("Waiting for the first sensor reading…")
            else:
                probability = float(latest["failure_probability"])
                alert = bool(latest["alert"])
                c1, c2, c3, c4 = st.columns(4)
                c1.metric("Failure probability (24h)", f"{probability:.1%}")
                c2.metric("Machine", latest["machine_id"])
                c3.metric("Alert status", "⚠️ HIGH RISK" if alert else "✅ Normal")
                c4.metric("Last reading", latest["timestamp"].replace("T", " ")[:19])

                st.subheader("Latest sensor values")
                sensor_cols = st.columns(6)
                units = {"temperature":"°C", "vibration":"mm/s", "pressure":"kPa",
                         "rpm":"RPM", "current":"A", "humidity":"%"}
                for col, (name, value) in zip(sensor_cols, latest["sensors"].items()):
                    col.metric(name.replace("_", " ").title(),
                               "Missing" if value is None else f"{value:g} {units.get(name, '')}")

                st.progress(min(max(probability, 0.0), 1.0),
                            text=f"Risk threshold: {latest['threshold']:.0%}")

            st.subheader("Failure probability history")
            if events:
                history = pd.DataFrame(events)
                history["timestamp"] = pd.to_datetime(history["timestamp"], errors="coerce")
                history = history.sort_values("timestamp")
                st.line_chart(history.set_index("timestamp")[["failure_probability"]])
                st.subheader("Recent sensor telemetry")
                sensor_frame = pd.json_normalize(history["sensors"])
                sensor_frame.index = history["timestamp"]
                st.line_chart(sensor_frame)
                st.subheader("Recent alerts and predictions")
                view = history[["timestamp", "machine_id", "failure_probability", "alert"]].copy()
                view["timestamp"] = view["timestamp"].astype(str)
                st.dataframe(view.tail(30).sort_values("timestamp", ascending=False),
                             use_container_width=True, hide_index=True)
                alert_count = int(history["alert"].sum())
                st.caption(f"{alert_count} threshold-positive readings in the displayed history.")
    except requests.RequestException as exc:
        with placeholder.container():
            st.error(f"Cannot reach API at {API_URL}: {exc}")
    time.sleep(refresh)
