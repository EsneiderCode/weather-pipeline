import asyncio

import httpx
from pydantic import ValidationError
from tenacity import retry, retry_if_exception, stop_after_attempt, wait_exponential
from models import Weather
import pyarrow as pa
import pyarrow.parquet as pq
import json
from datetime import datetime
from pathlib import Path

    # un diccionario -> una línea de texto

CITIES = {
    "Berlin":   (52.52, 13.41),
    "Leipzig":  (51.34, 12.37),
    "Chemnitz": (50.83, 12.92),
}

URL = "https://api.open-meteo.com/v1/forecast"

def is_temporary(error):
    if isinstance(error, httpx.HTTPStatusError):
        code = error.response.status_code
        return code >= 500 or code == 429      # server error, or too many requests
    return isinstance(error, httpx.TransportError)   # timeout, dropped connection

@retry(
    retry=retry_if_exception(is_temporary),        # retry only temporary errors
    stop=stop_after_attempt(3),                    # at most 3 attempts in total
    wait=wait_exponential(multiplier=1, max=10),   # wait 1 s, then 2 s, 4 s... up to 10
    reraise=True,                                  # once attempts run out, raise the original error
)
async def fetch_city(client, city, lat, lon):
    print(f"requesting {city}")
    params = {"latitude": lat, "longitude": lon, "current": "temperature_2m"}
    response = await client.get(URL, params=params)
    response.raise_for_status()                       # raise if the API answers 4xx/5xx
    data = response.json()
    return {"city": city, "temperature": data["current"]["temperature_2m"], "measured_at": data["current"]["time"],}

async def main():
    accepted = []
    rejected = []
    async with httpx.AsyncClient(timeout=10) as client:
        tasks = [fetch_city(client, city, lat, lon) for city, (lat, lon) in CITIES.items()]
        results = await asyncio.gather(*tasks, return_exceptions=True)  # wait for every task to finish

    for city, result in zip(CITIES, results):
        if isinstance(result, Exception):
            rejected.append({"city": city, "error": str(result)})
        else:
            try:
                weather = Weather.model_validate(result)
                accepted.append(weather)
            except ValidationError as err:
                rejected.append({"city": city, "error": str(err)})

    print(f"Accepted: {len(accepted)} | Rejected: {len(rejected)}")
   
       # 1. Valid rows -> Parquet
    Path("data/weather").mkdir(parents=True, exist_ok=True)

    if accepted:
        rows = [weather.model_dump() for weather in accepted]
        table = pa.Table.from_pylist(rows)
        path_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        pq.write_table(table, f"data/weather/weather_{path_id}.parquet")
        print(f"Saved {table.num_rows} rows to data/weather/weather_{path_id}.parquet")
    else:
        print("No valid rows, nothing saved")

    # 2. Rejected rows -> quarantine
    if rejected:
        with open("data/quarantine.jsonl", "a") as file:
            for record in rejected:
                record["rejected_at"] = datetime.now().isoformat()
                file.write(json.dumps(record) + "\n")
        print(f"Sent {len(rejected)} rows to data/quarantine.jsonl")

if __name__ == "__main__":
    asyncio.run(main())
