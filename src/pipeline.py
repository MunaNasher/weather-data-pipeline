"""Main pipeline: fetch, validate, store."""

import logging
import os
import sys
import requests  
import pandas as pd
from pydantic import ValidationError

from src.models import WeatherReading
from src.storage import insert_readings, upload_raw_json

logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO"),
    format="%(asctime)s %(levelname)s %(message)s",
)
logging.getLogger("azure").setLevel(logging.WARNING)
log = logging.getLogger(__name__)


def fetch_data() -> list[dict]:
    """Fetch live weather data for Amsterdam, Rotterdam, and Utrecht from Open-Meteo API."""
    url = "https://api.open-meteo.com/v1/forecast"
    
    # Target cities requested by the project requirements
    cities = [
        {"name": "Amsterdam", "lat": 52.3676, "lon": 4.9041},
        {"name": "Rotterdam", "lat": 51.9244, "lon": 4.4777},
        {"name": "Utrecht", "lat": 52.0907, "lon": 5.1214}
    ]
    
    weather_records = []
    
    for city in cities:
        params = {
            "latitude": city["lat"],
            "longitude": city["lon"],
            "current": ["temperature_2m", "relative_humidity_2m"],
            "timezone": "Europe/Amsterdam"
        }
        
        response = requests.get(url, params=params)
        response.raise_for_status()  # Ensure the API request was successful
        data = response.json()
        
        # Format raw API response to match our expected schema
        record = {
            "city": city["name"],
            "timestamp": data["current"]["time"],
            "temperature": data["current"]["temperature_2m"],
            "humidity": data["current"]["relative_humidity_2m"]
        }
        weather_records.append(record)
        
    return weather_records


def validate(raw_records: list[dict]) -> list[WeatherReading]:
    """Validate raw records using Pydantic models."""
    valid = []
    for record in raw_records:
        try:
            valid.append(WeatherReading(**record))
        except ValidationError as e:
            log.warning("Skipping invalid record: %s", e)
    log.info("Validated %d / %d records", len(valid), len(raw_records))
    return valid


def transform(readings: list[WeatherReading]) -> pd.DataFrame:
    """Convert validated records to a DataFrame and apply pandas transformations."""
    # Convert validated Pydantic models into a Pandas DataFrame
    df = pd.DataFrame([r.model_dump() for r in readings])

    # Requirement 1: Parse timestamp strings into proper datetime objects
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    
    # Requirement 2: Derive a new column from existing data based on humidity levels
    df['humidity_status'] = df['humidity'].apply(
        lambda x: 'High (Humid)' if x > 70 else 'Normal'
    )

    log.info("Transformed %d rows with custom pandas features", len(df))
    return df


def run():
    """Run the full pipeline: fetch -> validate -> transform -> store."""
    log.info("Pipeline starting")

    raw = fetch_data()
    readings = validate(raw)

    if not readings:
        log.error("No valid records to store")
        sys.exit(1)

    df = transform(readings)
    insert_readings(df)
    upload_raw_json(raw)

    log.info("Pipeline finished: %d records stored", len(df))


if __name__ == "__main__":
    # Fail fast if required env vars are missing
    for var in ["POSTGRES_URL", "AZURE_STORAGE_CONNECTION_STRING"]:
        if var not in os.environ:
            log.error("Missing required environment variable: %s", var)
            sys.exit(1)

    run()