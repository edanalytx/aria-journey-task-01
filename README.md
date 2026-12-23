# Air quality review for a city

Brings the hourly PM2.5 readings of two sensor networks into one clean file.

## Run it

```bash
make setup
make data
make test
```

`make data` reads `data/raw/network_exports/` and `data/raw/stations.csv`, and writes:

- `data/processed/air_readings.csv`: one row per station and hour
- `data/processed/rejected_readings.csv`: bad readings, each with a reason
- `reports/data_quality.json`: the counts for each network

A repeat is the same station and hour again; the first one is kept. A reading is rejected when its station is not in `stations.csv`, its value is blank, or its value is below 0 or above 900.

## How to rebuild

On a fresh copy, run `make setup` and then `make data describe`. This makes the clean data, the tables in `reports/air/` and the charts in `reports/charts/` again from `data/raw/`. The note `reports/air_review.md` is written by hand from those reports.
