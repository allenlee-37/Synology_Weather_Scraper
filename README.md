# Synology Weather Scraper

A simple Python script to run daily on a Synology NAS (via Docker) that fetches current weather from the free Open-Meteo API and appends it to a CSV file.

## How it works

- Reads coordinates from environment variables.
- Calls Open-Meteo for current conditions (no API key needed).
- Appends a row to a CSV (default `/data/weather.csv`).
- Intended to be triggered once per day by Synology Task Scheduler (runs the container once).

## Configuration

Set these environment variables when running the container:

| Variable     | Required | Default             | Description                                    |
| ------------ | -------- | ------------------- | ---------------------------------------------- |
| `LATITUDE`   | Yes      | —                   | Decimal latitude, e.g. `37.5665` (Seoul)       |
| `LONGITUDE`  | Yes      | —                   | Decimal longitude, e.g. `126.9780` (Seoul)     |
| `CSV_PATH`   | No       | `/data/weather.csv` | Where to write the CSV (should be on a volume) |
| `USER_AGENT` | No       | unset               | Custom User-Agent if your network requires it  |

## Build and run locally

```bash
# from the repo root
docker build -t synology-weather-scraper .
mkdir -p data

# run once
docker run --rm \
  -e LATITUDE=37.5665 \
  -e LONGITUDE=126.9780 \
  -v "$(pwd)/data:/data" \
  synology-weather-scraper
```

The CSV will be at `./data/weather.csv` with headers:

```
captured_at_utc,reported_time_utc,temperature_2m,relative_humidity_2m,apparent_temperature,precipitation,wind_speed_10m,wind_direction_10m
```

## Synology DSM setup (Task Scheduler)

1. Build and push the image to a registry you can access from the NAS, or build it directly on the NAS.
2. Create a shared folder (e.g. `weather-data`) and note its path (e.g. `/volume1/weather-data`).
3. Open **Control Panel → Task Scheduler → Create → Scheduled Task → User-defined script**.
4. Set a daily run time.
5. In the **Task Settings → Run command**, use something like:
   ```bash
   docker run --rm \
     -e LATITUDE=37.5665 \
     -e LONGITUDE=126.9780 \
     -v /volume1/weather-data:/data \
     synology-weather-scraper:latest
   ```
6. Save and enable the task.

## Notes

- The script uses a small retry policy for transient network errors.
- All timestamps are stored in UTC to keep the CSV consistent.
- If you change `CSV_PATH`, ensure the parent directory exists or is inside the mounted volume.
