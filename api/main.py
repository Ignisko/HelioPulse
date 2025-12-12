"""
FastAPI analytics service exposing endpoints for telemetry data.
"""
import os
from datetime import datetime, timedelta
from typing import List, Optional

import psycopg2
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# Configuration
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME", "heliopulse")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD", "postgres")

app = FastAPI(title="HelioPulse Analytics API")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class TelemetryRecord(BaseModel):
    """Telemetry record model."""
    id: int
    timestamp: str
    angle: float
    lux: float
    voltage: float
    temperature: float
    created_at: str


class AnomalyRecord(BaseModel):
    """Anomaly record model."""
    timestamp: str
    angle: float
    lux: float
    voltage: float
    temperature: float
    anomaly_type: str
    severity: str


def get_db_connection():
    """Get PostgreSQL connection."""
    return psycopg2.connect(
        host=DB_HOST,
        port=DB_PORT,
        database=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD
    )


@app.get("/")
def root():
    """Root endpoint."""
    return {
        "message": "HelioPulse Analytics API",
        "endpoints": ["/latest", "/history", "/anomalies"]
    }


@app.get("/latest", response_model=TelemetryRecord)
def get_latest():
    """Get the latest telemetry record."""
    conn = get_db_connection()
    cur = conn.cursor()
    
    try:
        cur.execute("""
            SELECT id, timestamp, angle, lux, voltage, temperature, created_at
            FROM telemetry
            ORDER BY timestamp DESC
            LIMIT 1
        """)
        
        row = cur.fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="No telemetry data found")
        
        return TelemetryRecord(
            id=row[0],
            timestamp=row[1].isoformat(),
            angle=row[2],
            lux=row[3],
            voltage=row[4],
            temperature=row[5],
            created_at=row[6].isoformat()
        )
    finally:
        cur.close()
        conn.close()


@app.get("/history", response_model=List[TelemetryRecord])
def get_history(
    hours: Optional[int] = 24,
    limit: Optional[int] = 1000
):
    """Get telemetry history."""
    conn = get_db_connection()
    cur = conn.cursor()
    
    try:
        since = datetime.now() - timedelta(hours=hours)
        cur.execute("""
            SELECT id, timestamp, angle, lux, voltage, temperature, created_at
            FROM telemetry
            WHERE timestamp >= %s
            ORDER BY timestamp DESC
            LIMIT %s
        """, (since, limit))
        
        records = []
        for row in cur.fetchall():
            records.append(TelemetryRecord(
                id=row[0],
                timestamp=row[1].isoformat(),
                angle=row[2],
                lux=row[3],
                voltage=row[4],
                temperature=row[5],
                created_at=row[6].isoformat()
            ))
        
        return records
    finally:
        cur.close()
        conn.close()


@app.get("/anomalies", response_model=List[AnomalyRecord])
def get_anomalies(hours: Optional[int] = 24):
    """Detect and return anomalies in telemetry data."""
    conn = get_db_connection()
    cur = conn.cursor()
    
    try:
        since = datetime.now() - timedelta(hours=hours)
        cur.execute("""
            SELECT timestamp, angle, lux, voltage, temperature
            FROM telemetry
            WHERE timestamp >= %s
            ORDER BY timestamp DESC
        """, (since,))
        
        records = cur.fetchall()
        if not records:
            return []
        
        # Calculate statistics for anomaly detection
        angles = [r[1] for r in records]
        luxes = [r[2] for r in records]
        voltages = [r[3] for r in records]
        temps = [r[4] for r in records]
        
        def mean(values):
            return sum(values) / len(values) if values else 0
        
        def std(values):
            m = mean(values)
            return (sum((x - m) ** 2 for x in values) / len(values)) ** 0.5 if values else 0
        
        angle_mean, angle_std = mean(angles), std(angles)
        lux_mean, lux_std = mean(luxes), std(luxes)
        voltage_mean, voltage_std = mean(voltages), std(voltages)
        temp_mean, temp_std = mean(temps), std(temps)
        
        anomalies = []
        threshold = 2.5  # 2.5 standard deviations
        
        for record in records:
            timestamp, angle, lux, voltage, temp = record
            anomaly_types = []
            severity = "low"
            
            # Check for anomalies
            if abs(angle - angle_mean) > threshold * angle_std:
                anomaly_types.append("angle")
                severity = "high" if abs(angle - angle_mean) > 3 * angle_std else "medium"
            
            if abs(lux - lux_mean) > threshold * lux_std:
                anomaly_types.append("lux")
                severity = "high" if abs(lux - lux_mean) > 3 * lux_std else "medium"
            
            if abs(voltage - voltage_mean) > threshold * voltage_std:
                anomaly_types.append("voltage")
                severity = "high" if abs(voltage - voltage_mean) > 3 * voltage_std else "medium"
            
            if abs(temp - temp_mean) > threshold * temp_std:
                anomaly_types.append("temperature")
                severity = "high" if abs(temp - temp_mean) > 3 * temp_std else "medium"
            
            if anomaly_types:
                anomalies.append(AnomalyRecord(
                    timestamp=timestamp.isoformat(),
                    angle=angle,
                    lux=lux,
                    voltage=voltage,
                    temperature=temp,
                    anomaly_type=", ".join(anomaly_types),
                    severity=severity
                ))
        
        return anomalies
    finally:
        cur.close()
        conn.close()


@app.get("/health")
def health():
    """Health check endpoint."""
    try:
        conn = get_db_connection()
        conn.close()
        return {"status": "healthy", "database": "connected"}
    except Exception as e:
        return {"status": "unhealthy", "error": str(e)}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)

