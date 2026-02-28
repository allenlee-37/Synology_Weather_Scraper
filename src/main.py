import csv
import logging
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Iterable

import requests
from requests.adapters import HTTPAdapter, Retry

from config import Settings, load_settings


def configure_logging():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
        stream=sys.stdout,
    )


def build_session(settings: Settings) -> requests.Session:
    session = requests.Session()
    retry_config = Retry(
        total=settings.retries,
        backoff_factor=1.0,
        status_forcelist=(429, 500, 502, 503, 504),
        allowed_methods=("GET",),
    )
    adapter = HTTPAdapter(max_retries=retry_config)
    session.mount("http://", adapter)
    session.mount("https://", adapter)

    headers = {"Accept": "application/json"}
    if settings.user_agent:
        headers["User-Agent"] = settings.user_agent
    session.headers.update(headers)
    return session


def fetch_weather(session: requests.Session, settings: Settings) -> Dict[str, float]:
    params = {
        "latitude": settings.latitude,
        "longitude": settings.longitude,
        "current": "temperature_2m,relative_humidity_2m,apparent_temperature,precipitation,wind_speed_10m,wind_direction_10m",
        "timezone": "UTC",
    }
    logging.info("Requesting current weather from Open-Meteo")
    response = session.get(settings.api_url, params=params, timeout=settings.timeout_seconds)
    response.raise_for_status()
    payload = response.json()

    current = payload.get("current", {})
    return {
        "time": current.get("time"),
        "temperature_2m": current.get("temperature_2m"),
        "relative_humidity_2m": current.get("relative_humidity_2m"),
        "apparent_temperature": current.get("apparent_temperature"),
        "precipitation": current.get("precipitation"),
        "wind_speed_10m": current.get("wind_speed_10m"),
        "wind_direction_10m": current.get("wind_direction_10m"),
    }


def ensure_csv_with_header(csv_path: Path, headers: Iterable[str]):
    if csv_path.exists():
        return
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    with csv_path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()


def append_weather_row(csv_path: Path, headers: Iterable[str], row: Dict[str, float]):
    with csv_path.open("a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writerow(row)


def main():
    settings = load_settings()
    configure_logging()
    logging.info("Starting weather capture run")

    session = build_session(settings)
    data = fetch_weather(session, settings)

    headers = [
        "captured_at_utc",
        "reported_time_utc",
        "temperature_2m",
        "relative_humidity_2m",
        "apparent_temperature",
        "precipitation",
        "wind_speed_10m",
        "wind_direction_10m",
    ]

    csv_path = Path(settings.csv_path)
    ensure_csv_with_header(csv_path, headers)

    row = {
        "captured_at_utc": datetime.now(timezone.utc).isoformat(),
        "reported_time_utc": data.get("time"),
        "temperature_2m": data.get("temperature_2m"),
        "relative_humidity_2m": data.get("relative_humidity_2m"),
        "apparent_temperature": data.get("apparent_temperature"),
        "precipitation": data.get("precipitation"),
        "wind_speed_10m": data.get("wind_speed_10m"),
        "wind_direction_10m": data.get("wind_direction_10m"),
    }

    append_weather_row(csv_path, headers, row)
    logging.info("Weather row appended to %s", csv_path)


if __name__ == "__main__":
    main()
