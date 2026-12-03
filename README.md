# EcoPulse-AI — Intelligent Energy Monitoring System

**EcoPulse-AI** is a hardware-free software prototype that demonstrates how energy usage data can be monitored, visualised and analysed using Python, machine learning and a web dashboard.

> **Important:** This repository currently runs in simulation mode. All voltage, current, power and energy values are generated demo readings. No ESP32, physical energy meter or electrical sensor is connected.

## Problem

Energy users may not have an easy way to understand consumption patterns, identify unusual usage or estimate energy costs from a central dashboard.

## Proposed solution

EcoPulse-AI provides a software simulation of an intelligent energy monitoring workflow. It generates sample appliance readings, aggregates energy usage, applies an anomaly-detection model and displays trends and estimated costs.

## Features

- Simulated voltage, current, power and energy readings
- Appliance-wise energy breakdown
- Interactive consumption charts
- Isolation Forest anomaly detection
- Linear-regression trend estimate for upcoming intervals
- Configurable electricity tariff and estimated cost
- Generate additional simulated readings
- Resettable demo dataset

## Technology stack

- Python
- Flask
- Pandas and NumPy
- Scikit-learn
- HTML, CSS and JavaScript
- Chart.js

## Run locally

1. Install Python 3.10 or newer.
2. Create and activate a virtual environment.
3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Start the application:

   ```bash
   python app.py
   ```

5. Open `http://127.0.0.1:5000` in your browser.

The demo dataset is created automatically in `dataset/` the first time the application runs.

## Project scope and limitations

This version is intended for learning, demonstration and software development. The dashboard's readings and model results are based on generated sample data. The forecasting component is a simple trend estimate, not a validated long-term forecasting system. The anomaly detector identifies statistical outliers in the sample and should not be treated as an electrical safety device.

A future hardware integration could connect an appropriately isolated, certified energy measurement module to an ESP32 and send readings to the Flask backend. That integration is not included in this software-only version.

## Project direction

**Monitor intelligently. Understand consumption. Use energy mindfully.**
