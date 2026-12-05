from datetime import datetime, timezone
from fastavro import writer, reader, parse_schema

schema = parse_schema({
    "type": "record",
    "name": "Weather",
    "fields": [
        {"name": "city", "type": "string"},
        {"name": "temperature", "type": "double"},
        {"name": "measured_at", "type": {"type": "long", "logicalType": "timestamp-millis"}},
    ],
})

records = [
    {"city": "Berlin", "temperature": -1.2, "measured_at": datetime(2026, 12, 5, 17, 0, tzinfo=timezone.utc)},
    {"city": "Leipzig", "temperature": -1.6, "measured_at": datetime(2026, 12, 5, 17, 0, tzinfo=timezone.utc)},
]

with open("data/weather.avro", "wb") as file:     # "wb" = escribir en binario
    writer(file, schema, records)

with open("data/weather.avro", "rb") as file:     # "rb" = leer en binario
    for record in reader(file):
        print(record)