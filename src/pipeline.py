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
    """Fetch data from Open-Meteo API for Amsterdam, Rotterdam, and Utrecht."""
    url = "https://api.open-meteo.com/v1/forecast?latitude=52.374,51.924,52.090&longitude=4.889,4.478,5.122&current_weather=true"
    response = requests.get(url)
    response.raise_for_status()
    data = response.json()
    return data if isinstance(data, list) else [data]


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
    """Convert validated records to a DataFrame and apply transformations."""
    df = pd.DataFrame([r.model_dump() for r in readings])
    log.info("Transformed %d rows", len(df))
    return df


def run():
    """Run the full pipeline: fetch -> validate -> transform -> store."""
    log.info("Pipeline starting")

    raw = fetch_data()
    log.info("Successfully fetched data: %s", str(raw)[:200]) 
    
    readings = validate(raw)

    if not readings:
        log.error("No valid records to store")
        sys.exit(0)

    df = transform(readings)
    insert_readings(df)
    upload_raw_json(raw)

    log.info("Pipeline finished: %d records stored", len(df))


if __name__ == "__main__":
    run()