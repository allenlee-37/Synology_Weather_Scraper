import os
from dataclasses import dataclass
from typing import Optional


@dataclass
class Settings:
    latitude: float
    longitude: float
    csv_path: str
    api_url: str = "https://api.open-meteo.com/v1/forecast"
    timeout_seconds: int = 10
    retries: int = 3
    user_agent: Optional[str] = None


def load_settings() -> Settings:
    try:
        latitude = float(os.getenv("LATITUDE", "0"))
        longitude = float(os.getenv("LONGITUDE", "0"))
    except ValueError as exc:
        raise RuntimeError("LATITUDE and LONGITUDE must be numeric") from exc

    csv_path = os.getenv("CSV_PATH", "/data/weather.csv")
    user_agent = os.getenv("USER_AGENT")

    return Settings(
        latitude=latitude,
        longitude=longitude,
        csv_path=csv_path,
        user_agent=user_agent,
    )
