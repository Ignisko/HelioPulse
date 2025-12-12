"""
ETL worker: fetch data from simulator, clean, and write to PostgreSQL.
"""
import os
import time
from datetime import datetime
from typing import Dict, Optional

import psycopg2
import requests
from psycopg2.extras import execute_values

# Configuration
SIMULATOR_URL = os.getenv("SIMULATOR_URL", "http://localhost:8000")
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME", "heliopulse")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD", "postgres")

# PostgreSQL connection
conn: Optional[psycopg2.extensions.connection] = None


def get_db_connection():
    """Get PostgreSQL connection."""
    global conn
    if conn is None or conn.closed:
        conn = psycopg2.connect(
            host=DB_HOST,
            port=DB_PORT,
            database=DB_NAME,
            user=DB_USER,
            password=DB_PASSWORD
        )
    return conn


def init_database():
    """Initialize database schema."""
    conn = get_db_connection()
    cur = conn.cursor()
    
    cur.execute("""
        CREATE TABLE IF NOT EXISTS telemetry (
            id SERIAL PRIMARY KEY,
            timestamp TIMESTAMP NOT NULL,
            angle FLOAT NOT NULL,
            lux FLOAT NOT NULL,
            voltage FLOAT NOT NULL,
            temperature FLOAT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        
        CREATE INDEX IF NOT EXISTS idx_timestamp ON telemetry(timestamp);
    """)
    
    conn.commit()
    cur.close()
    print("Database initialized successfully")


def fetch_telemetry() -> Optional[Dict]:
    """Fetch telemetry data from simulator."""
    try:
        response = requests.get(f"{SIMULATOR_URL}/telemetry", timeout=5)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        print(f"Error fetching telemetry: {e}")
        return None


def clean_data(data: Dict) -> Dict:
    """Clean and validate telemetry data."""
    # Remove outliers and validate ranges
    cleaned = {
        "timestamp": datetime.fromisoformat(data["timestamp"].replace("Z", "+00:00")),
        "angle": max(0, min(180, float(data["angle"]))),
        "lux": max(0, float(data["lux"])),
        "voltage": max(0, min(30, float(data["voltage"]))),
        "temperature": max(-20, min(60, float(data["temperature"])))
    }
    return cleaned


def write_to_db(data: Dict):
    """Write cleaned data to PostgreSQL."""
    conn = get_db_connection()
    cur = conn.cursor()
    
    try:
        cur.execute("""
            INSERT INTO telemetry (timestamp, angle, lux, voltage, temperature)
            VALUES (%s, %s, %s, %s, %s)
        """, (
            data["timestamp"],
            data["angle"],
            data["lux"],
            data["voltage"],
            data["temperature"]
        ))
        conn.commit()
        print(f"✓ Inserted: {data['timestamp']} | Angle: {data['angle']}° | Lux: {data['lux']} | Voltage: {data['voltage']}V | Temp: {data['temperature']}°C")
    except Exception as e:
        conn.rollback()
        print(f"Error writing to database: {e}")
    finally:
        cur.close()


def run_etl():
    """Main ETL loop."""
    print("Starting ETL worker...")
    print(f"Simulator URL: {SIMULATOR_URL}")
    print(f"Database: {DB_HOST}:{DB_PORT}/{DB_NAME}")
    
    # Initialize database
    init_database()
    
    # Main loop: fetch, clean, write
    interval = int(os.getenv("ETL_INTERVAL", "5"))  # seconds
    print(f"ETL interval: {interval} seconds")
    print("Press Ctrl+C to stop\n")
    
    try:
        while True:
            # Fetch
            raw_data = fetch_telemetry()
            if raw_data:
                # Clean
                cleaned_data = clean_data(raw_data)
                # Write
                write_to_db(cleaned_data)
            else:
                print("⚠ No data fetched, skipping...")
            
            time.sleep(interval)
    except KeyboardInterrupt:
        print("\n\nETL worker stopped")
    finally:
        if conn:
            conn.close()


if __name__ == "__main__":
    run_etl()

