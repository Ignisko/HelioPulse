"""
FastAPI simulator for solar-hinge telemetry.
Generates synthetic angle, lux, voltage, and temperature data.
"""
import random
import time
from datetime import datetime
from typing import Dict

from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="Solar Hinge Device Simulator")


class TelemetryData(BaseModel):
    """Telemetry data model."""
    timestamp: str
    angle: float  # degrees (0-180)
    lux: float  # light intensity
    voltage: float  # volts
    temperature: float  # celsius


def generate_telemetry() -> Dict:
    """Generate synthetic solar-hinge telemetry data."""
    # Simulate realistic solar panel behavior
    hour = datetime.now().hour
    
    # Angle varies with time of day (simulating sun tracking)
    base_angle = 90 + 60 * (hour / 12 - 1) if hour < 12 else 90 - 60 * ((hour - 12) / 12)
    angle = max(0, min(180, base_angle + random.uniform(-10, 10)))
    
    # Lux varies with angle and time (more light when angle is optimal)
    optimal_angle = 90
    angle_factor = 1 - abs(angle - optimal_angle) / 90
    time_factor = max(0, 1 - abs(hour - 12) / 6)  # Peak at noon
    lux = 1000 * angle_factor * time_factor + random.uniform(-100, 100)
    lux = max(0, lux)
    
    # Voltage correlates with lux (more light = more voltage)
    voltage = 12.0 + (lux / 1000) * 6.0 + random.uniform(-0.5, 0.5)
    voltage = max(10.0, min(18.0, voltage))
    
    # Temperature varies with time and voltage (more voltage = more heat)
    base_temp = 20 + (hour - 6) * 1.5 if 6 <= hour <= 18 else 20
    temp = base_temp + (voltage - 12) * 2 + random.uniform(-2, 2)
    temp = max(15, min(45, temp))
    
    return {
        "timestamp": datetime.now().isoformat(),
        "angle": round(angle, 2),
        "lux": round(lux, 2),
        "voltage": round(voltage, 2),
        "temperature": round(temp, 2)
    }


@app.get("/")
def root():
    """Root endpoint."""
    return {"message": "Solar Hinge Device Simulator", "status": "running"}


@app.get("/telemetry", response_model=TelemetryData)
def get_telemetry():
    """Get current telemetry data."""
    return generate_telemetry()


@app.get("/health")
def health():
    """Health check endpoint."""
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

