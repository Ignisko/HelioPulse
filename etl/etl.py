"""
ETL worker: fetch data from simulator, clean, and write to PostgreSQL.
Demonstrates OOP principles and numpy for data analysis.
"""
import os
import time
from datetime import datetime
from typing import Dict, Optional
from dataclasses import dataclass

import numpy as np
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


@dataclass
class TelemetryData:
    """Data class representing telemetry record."""
    timestamp: datetime
    angle: float
    lux: float
    voltage: float
    temperature: float
    
    def to_dict(self) -> Dict:
        """Convert to dictionary for database insertion."""
        return {
            "timestamp": self.timestamp,
            "angle": self.angle,
            "lux": self.lux,
            "voltage": self.voltage,
            "temperature": self.temperature
        }


class DataCleaner:
    """Class for cleaning and validating telemetry data using numpy."""
    
    # Valid ranges for each metric
    ANGLE_RANGE = (0, 180)
    LUX_RANGE = (0, float('inf'))
    VOLTAGE_RANGE = (0, 30)
    TEMP_RANGE = (-20, 60)
    
    @staticmethod
    def clean_value(value: float, min_val: float, max_val: float) -> float:
        """Clip value to valid range using numpy."""
        return np.clip(value, min_val, max_val)
    
    @classmethod
    def clean(cls, data: Dict) -> TelemetryData:
        """Clean and validate telemetry data."""
        timestamp = datetime.fromisoformat(data["timestamp"].replace("Z", "+00:00"))
        
        return TelemetryData(
            timestamp=timestamp,
            angle=cls.clean_value(float(data["angle"]), *cls.ANGLE_RANGE),
            lux=cls.clean_value(float(data["lux"]), *cls.LUX_RANGE),
            voltage=cls.clean_value(float(data["voltage"]), *cls.VOLTAGE_RANGE),
            temperature=cls.clean_value(float(data["temperature"]), *cls.TEMP_RANGE)
        )


class DatabaseManager:
    """Class for managing PostgreSQL database connections and operations."""
    
    def __init__(self, host: str, port: str, database: str, user: str, password: str):
        self.host = host
        self.port = port
        self.database = database
        self.user = user
        self.password = password
        self._conn: Optional[psycopg2.extensions.connection] = None
    
    def get_connection(self) -> psycopg2.extensions.connection:
        """Get or create database connection."""
        if self._conn is None or self._conn.closed:
            self._conn = psycopg2.connect(
                host=self.host,
                port=self.port,
                database=self.database,
                user=self.user,
                password=self.password
            )
        return self._conn
    
    def init_schema(self):
        """Initialize database schema."""
        conn = self.get_connection()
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
    
    def insert_telemetry(self, data: TelemetryData):
        """Insert telemetry data into database."""
        conn = self.get_connection()
        cur = conn.cursor()
        
        try:
            cur.execute("""
                INSERT INTO telemetry (timestamp, angle, lux, voltage, temperature)
                VALUES (%s, %s, %s, %s, %s)
            """, (
                data.timestamp,
                data.angle,
                data.lux,
                data.voltage,
                data.temperature
            ))
            conn.commit()
            print(f"✓ Inserted: {data.timestamp} | Angle: {data.angle}° | Lux: {data.lux} | Voltage: {data.voltage}V | Temp: {data.temperature}°C")
        except Exception as e:
            conn.rollback()
            print(f"Error writing to database: {e}")
        finally:
            cur.close()
    
    def close(self):
        """Close database connection."""
        if self._conn and not self._conn.closed:
            self._conn.close()


class TelemetryFetcher:
    """Class for fetching telemetry data from simulator API."""
    
    def __init__(self, base_url: str):
        self.base_url = base_url
    
    def fetch(self) -> Optional[Dict]:
        """Fetch telemetry data from simulator."""
        try:
            response = requests.get(f"{self.base_url}/telemetry", timeout=5)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"Error fetching telemetry: {e}")
            return None


class ETLWorker:
    """Main ETL worker class orchestrating the ETL pipeline."""
    
    def __init__(self, simulator_url: str, db_config: Dict):
        self.fetcher = TelemetryFetcher(simulator_url)
        self.cleaner = DataCleaner()
        self.db = DatabaseManager(**db_config)
        self.interval = int(os.getenv("ETL_INTERVAL", "5"))
    
    def run(self):
        """Run the ETL pipeline."""
        print("Starting ETL worker...")
        print(f"Simulator URL: {self.fetcher.base_url}")
        print(f"Database: {self.db.host}:{self.db.port}/{self.db.database}")
        
        # Initialize database
        self.db.init_schema()
        
        print(f"ETL interval: {self.interval} seconds")
        print("Press Ctrl+C to stop\n")
        
        try:
            while True:
                # Extract
                raw_data = self.fetcher.fetch()
                if raw_data:
                    # Transform
                    cleaned_data = self.cleaner.clean(raw_data)
                    # Load
                    self.db.insert_telemetry(cleaned_data)
                else:
                    print("⚠ No data fetched, skipping...")
                
                time.sleep(self.interval)
        except KeyboardInterrupt:
            print("\n\nETL worker stopped")
        finally:
            self.db.close()


def run_etl():
    """Main ETL function - entry point."""
    db_config = {
        "host": DB_HOST,
        "port": DB_PORT,
        "database": DB_NAME,
        "user": DB_USER,
        "password": DB_PASSWORD
    }
    
    worker = ETLWorker(SIMULATOR_URL, db_config)
    worker.run()


if __name__ == "__main__":
    run_etl()

