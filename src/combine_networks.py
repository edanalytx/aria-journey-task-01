"""Bring the hourly PM2.5 readings of two sensor networks into one clean file."""
import json
from pathlib import Path

import pandas as pd

RAW = Path('data/raw')
OUT = Path('data/processed')
REPORT = Path('reports/data_quality.json')
KEY = ['station_code', 'reading_time']
LOWEST, HIGHEST = 0, 900          # a value outside this range comes from a faulty sensor


def read_fixed(path):
    """The fixed stations already have one row per station and hour."""
    df = pd.read_csv(path)
    df['reading_time'] = pd.to_datetime(df['reading_time'], format='%Y-%m-%d %H:%M')
    df['network'] = 'Fixed'
    return df[['station_code', 'reading_time', 'pm25', 'network']]


def read_sensor(path):
    """The sensor network has one column per station. Turn each cell into one row; blank cells stay as blanks."""
    wide = pd.read_csv(path)
    df = wide.melt(id_vars=['Date', 'Hour'], var_name='station_code', value_name='pm25')
    df['reading_time'] = pd.to_datetime(df['Date'], format='%d/%m/%Y') + pd.to_timedelta(df['Hour'], unit='h')
    df['network'] = 'Sensor'
    return df[['station_code', 'reading_time', 'pm25', 'network']]


def clean(readings, stations):
    """Return (clean rows, rejected rows, counts per network)."""
    rows = readings.drop_duplicates(KEY, keep='first').copy()
    value = pd.to_numeric(rows['pm25'], errors='coerce')
    reason = pd.Series('', index=rows.index)
    reason[(value < LOWEST) | (value > HIGHEST)] = 'bad_value'
    reason[value.isna()] = 'missing_value'
    reason[~rows['station_code'].isin(stations['station_code'])] = 'unknown_station'
    rejected = rows[reason != ''].assign(reason=reason[reason != ''])
    kept = rows[reason == ''].merge(stations[['station_code', 'station_name']], on='station_code', validate='many_to_one')

    counts = {}
    for network in ('Fixed', 'Sensor'):
        read = int((readings['network'] == network).sum())
        unique = int((rows['network'] == network).sum())
        counts[network] = {
            'readings_read': read,
            'repeats_removed': read - unique,
            'rejected': int((rejected['network'] == network).sum()),
            'kept': int((kept['network'] == network).sum()),
        }

    kept['reading_date'] = kept['reading_time'].dt.strftime('%Y-%m-%d')
    kept['hour'] = kept['reading_time'].dt.hour
    for df in (kept, rejected):
        df['reading_time'] = df['reading_time'].dt.strftime('%Y-%m-%d %H:%M')
    kept['pm25'] = kept['pm25'].astype(int)
    kept = kept[['station_code', 'station_name', 'reading_time', 'reading_date', 'hour', 'pm25', 'network']]
    return kept.sort_values(KEY), rejected.sort_values(KEY), counts


def main():
    stations = pd.read_csv(RAW / 'stations.csv')
    readings = pd.concat([read_fixed(RAW / 'network_exports/fixed_stations.csv'),
                          read_sensor(RAW / 'network_exports/sensor_network.csv')], ignore_index=True)
    kept, rejected, counts = clean(readings, stations)
    OUT.mkdir(parents=True, exist_ok=True)
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    kept.to_csv(OUT / 'air_readings.csv', index=False)
    rejected.to_csv(OUT / 'rejected_readings.csv', index=False)
    REPORT.write_text(json.dumps(counts, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(counts))


if __name__ == '__main__':
    main()
