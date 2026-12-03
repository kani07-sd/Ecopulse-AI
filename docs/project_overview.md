# EcoPulse-AI — Project Overview

## Current implementation

EcoPulse-AI is a software-only prototype for demonstrating an AI-assisted energy monitoring workflow without physical hardware.

### Data flow

1. A demo data generator creates sample appliance readings.
2. Flask exposes dashboard and simulation endpoints.
3. Pandas aggregates readings by timestamp and appliance.
4. Scikit-learn Isolation Forest flags unusual sample intervals.
5. Linear Regression estimates a short-term trend from recent samples.
6. Chart.js renders consumption history, appliance breakdown and forecast estimates.

## Measurement fields

- `timestamp`: simulated reading time
- `appliance`: appliance category
- `voltage_v`: simulated voltage
- `current_a`: estimated current
- `power_w`: simulated active power
- `energy_kwh`: sample energy quantity

## Important distinction

These values are generated for demonstration. They are not real measurements from a home, campus, laboratory or electrical grid.

## Future extensions

- ESP32 integration with a certified isolated energy meter
- Authenticated user accounts and persistent database storage
- Calibrated appliance-level measurements
- Model evaluation on real, consented measurement data
- Better time-series forecasting with proper train/test evaluation
