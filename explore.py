import polars as pl
df = pl.read_parquet("data/weather/*.parquet")
result = (
    df
    .unique(subset=["city", "measured_at"])
    .group_by("city")
    .agg(
        pl.col("temperature").max().alias("max_temperature"),
        pl.col("temperature").min().alias("min_temperature")
        )
    .sort("city")
)

print(result)