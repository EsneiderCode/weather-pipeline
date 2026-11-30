# weather-pipeline

A small, async data ingestion pipeline: it pulls current weather for several cities
from the [Open-Meteo API](https://open-meteo.com/), validates every record and stores
the valid ones as a Parquet file.

```
Open-Meteo API
  -> httpx + asyncio     all cities requested concurrently
  -> tenacity            retries only temporary failures (timeouts, 5xx, 429)
  -> pydantic            validates each response against a schema
       -> accepted  -> weather.parquet (PyArrow)
       -> rejected  -> quarantine, with the reason it failed
```

## Design decisions

- **One failure does not sink the batch.** `asyncio.gather(..., return_exceptions=True)`
  keeps the successful cities when one request fails.
- **Retry only what can succeed later.** A `400 Bad Request` is never retried;
  timeouts, `5xx` and `429` are retried with exponential backoff (max 3 attempts).
- **Never invent data.** A record without `measured_at` is rejected, not filled with
  the current time.
- **Typed storage.** Parquet keeps the schema, so `measured_at` is read back as a
  timestamp, not as text.

## Run it

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python pipeline.py
```

Query the result with DuckDB:

```sql
SELECT * FROM 'weather.parquet';
```

## Layout

| File | Purpose |
|---|---|
| `pipeline.py` | Fetch, validate and store |
| `models.py` | `Weather` schema (pydantic) |
| `exercises/` | Learning exercises: async basics, event validation |
