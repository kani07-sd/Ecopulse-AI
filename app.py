from datetime import datetime, timedelta
from pathlib import Path
import csv
import random

import numpy as np
import pandas as pd
from flask import Flask, jsonify, render_template, request, send_file
from sklearn.ensemble import IsolationForest
from sklearn.linear_model import LinearRegression

app = Flask(__name__)
BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "dataset" / "simulated_energy_readings.csv"

APPLIANCES = {
    "Lighting": {"base_w": 120, "variation": 35},
    "Fans": {"base_w": 180, "variation": 45},
    "Computers": {"base_w": 420, "variation": 110},
    "Air Conditioning": {"base_w": 950, "variation": 260},
    "Other Loads": {"base_w": 260, "variation": 90},
}

# This is intentionally simulated data. No physical meter or sensor is connected.
def create_demo_dataset():
    rng = random.Random(17)
    rows = []
    start = datetime.now().replace(minute=0, second=0, microsecond=0) - timedelta(days=7)
    for hour in range(7 * 24):
        timestamp = start + timedelta(hours=hour)
        for appliance, spec in APPLIANCES.items():
            hour_of_day = timestamp.hour
            activity = 0.55 + 0.35 * np.sin((hour_of_day - 7) / 24 * 2 * np.pi)
            activity = max(0.18, min(1.0, activity))
            power = max(15, spec["base_w"] * activity + rng.gauss(0, spec["variation"]))
            # A few deliberately unusual observations make anomaly detection demonstrable.
            if hour in (31, 86, 139) and appliance in ("Computers", "Air Conditioning"):
                power *= 2.2
            voltage = 230 + rng.gauss(0, 2.2)
            current = power / max(voltage * 0.92, 1)
            rows.append({
                "timestamp": timestamp.isoformat(timespec="minutes"),
                "appliance": appliance,
                "voltage_v": round(voltage, 2),
                "current_a": round(current, 3),
                "power_w": round(power, 2),
                "energy_kwh": round(power / 1000, 4),
            })
    pd.DataFrame(rows).to_csv(DATA_PATH, index=False)

def load_data():
    if not DATA_PATH.exists():
        create_demo_dataset()
    return pd.read_csv(DATA_PATH, parse_dates=["timestamp"])

def add_simulated_reading():
    df = load_data()
    last_time = df["timestamp"].max()
    next_time = last_time + pd.Timedelta(minutes=15)
    rows = []
    rng = random.Random()
    for appliance, spec in APPLIANCES.items():
        hour = next_time.hour
        activity = 0.55 + 0.35 * np.sin((hour - 7) / 24 * 2 * np.pi)
        activity = max(0.18, min(1.0, activity))
        power = max(15, spec["base_w"] * activity + rng.gauss(0, spec["variation"]))
        # Occasionally introduce a simulated spike for the demo.
        if rng.random() < 0.07:
            power *= rng.uniform(1.8, 2.5)
        voltage = 230 + rng.gauss(0, 2.2)
        current = power / max(voltage * 0.92, 1)
        rows.append({
            "timestamp": next_time.isoformat(timespec="minutes"),
            "appliance": appliance,
            "voltage_v": round(voltage, 2),
            "current_a": round(current, 3),
            "power_w": round(power, 2),
            "energy_kwh": round(power / 1000 * 0.25, 4),
        })
    updated = pd.concat([df, pd.DataFrame(rows)], ignore_index=True)
    updated.to_csv(DATA_PATH, index=False)

def analyze(df):
    # Aggregate appliance readings into timestamp-level system readings.
    grouped = df.groupby("timestamp", as_index=False).agg(
        power_w=("power_w", "sum"),
        energy_kwh=("energy_kwh", "sum"),
        voltage_v=("voltage_v", "mean"),
        current_a=("current_a", "sum"),
    ).sort_values("timestamp")
    if len(grouped) >= 12:
        model = IsolationForest(contamination=0.035, random_state=42)
        grouped["anomaly"] = model.fit_predict(grouped[["power_w", "voltage_v", "current_a"]])
    else:
        grouped["anomaly"] = 1
    return grouped

@app.route("/")
def index():
    return render_template("dashboard.html")

@app.route("/api/dashboard")
def dashboard_data():
    df = load_data()
    grouped = analyze(df)
    latest = grouped.iloc[-1]
    appliance = df.groupby("appliance", as_index=False)["energy_kwh"].sum().sort_values("energy_kwh", ascending=False)
    recent = grouped.tail(24)
    alerts = grouped[grouped["anomaly"] == -1].tail(8)
    # Simple trend forecast using the most recent 24 system-level observations.
    forecast_values = []
    sample = grouped.tail(24).copy()
    if len(sample) >= 6:
        sample["step"] = np.arange(len(sample))
        reg = LinearRegression().fit(sample[["step"]], sample["power_w"])
        future_steps = np.arange(len(sample), len(sample) + 6)
        forecast_values = [round(max(0, float(x)), 1) for x in reg.predict(future_steps.reshape(-1, 1))]
    else:
        forecast_values = [round(float(latest["power_w"]), 1)] * 6
    anomaly_count = int((grouped["anomaly"] == -1).sum())
    tariff = float(request.args.get("tariff", 8.0))
    total_kwh = float(df["energy_kwh"].sum())
    return jsonify({
        "latest": {
            "power_w": round(float(latest["power_w"]), 1),
            "voltage_v": round(float(latest["voltage_v"]), 1),
            "current_a": round(float(latest["current_a"]), 2),
            "energy_kwh": round(float(latest["energy_kwh"]), 3),
            "timestamp": str(latest["timestamp"]),
            "status": "Unusual pattern detected" if int(latest["anomaly"]) == -1 else "Operating within learned pattern"
        },
        "total_kwh": round(total_kwh, 2),
        "estimated_cost": round(total_kwh * tariff, 2),
        "tariff": tariff,
        "anomaly_count": anomaly_count,
        "appliances": [{"name": r["appliance"], "kwh": round(float(r["energy_kwh"]), 2)} for _, r in appliance.iterrows()],
        "history": [{"time": pd.Timestamp(r["timestamp"]).strftime("%d %b %H:%M"), "power": round(float(r["power_w"]), 1)} for _, r in recent.iterrows()],
        "forecast": forecast_values,
        "alerts": [{"time": pd.Timestamp(r["timestamp"]).strftime("%d %b, %H:%M"), "power": round(float(r["power_w"]), 1)} for _, r in alerts.iterrows()],
        "data_note": "All readings are simulated demo data; no physical meter is connected."
    })

@app.route("/api/simulate", methods=["POST"])
def simulate():
    add_simulated_reading()
    return jsonify({"message": "A new simulated 15-minute reading was generated."})

@app.route("/api/reset", methods=["POST"])
def reset():
    create_demo_dataset()
    return jsonify({"message": "Demo dataset reset to its original seven-day sample."})

@app.route("/api/export")
def export_data():
    return send_file(DATA_PATH, as_attachment=True, download_name="simulated_energy_readings.csv")

if __name__ == "__main__":
    if not DATA_PATH.exists():
        create_demo_dataset()
    app.run(debug=True)
