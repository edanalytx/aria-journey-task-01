"""Answer the health officer's questions from the clean readings: worst station, worst hours, poor days."""
from pathlib import Path

import pandas as pd

CLEAN = Path('data/processed/air_readings.csv')
OUT = Path('reports/air')
POOR = 90          # a day is poor when its exact average PM2.5 is above this


def daily_average(readings):
    """Exact average for each station and day (rounded only when it is saved)."""
    return readings.groupby(['station_code', 'station_name', 'reading_date'], as_index=False)['pm25'].mean().rename(
        columns={'pm25': 'avg_pm25'})


def by_station(readings):
    out = readings.groupby(['station_code', 'station_name'], as_index=False).agg(
        readings=('pm25', 'size'), avg_pm25=('pm25', 'mean'))
    daily = daily_average(readings)
    poor = daily[daily['avg_pm25'] > POOR].groupby('station_code').size()
    out['poor_days'] = out['station_code'].map(poor).fillna(0).astype(int)
    return out


def by_hour(readings):
    return readings.groupby('hour', as_index=False)['pm25'].mean().rename(columns={'pm25': 'avg_pm25'})


def summary(stations, hours):
    worst = stations.loc[stations['avg_pm25'].idxmax()]
    high, low = hours.loc[hours['avg_pm25'].idxmax()], hours.loc[hours['avg_pm25'].idxmin()]
    return '\n'.join([
        '# Air quality, November 2025', '',
        f"- **Worst station:** {worst['station_name']} ({worst['station_code']}), average PM2.5 "
        f"{worst['avg_pm25']:.1f} µg/m³, with {worst['poor_days']} poor days.",
        f"- **Worst hour:** {int(high['hour']):02d}:00, average {high['avg_pm25']:.1f} µg/m³.",
        f"- **Best hour:** {int(low['hour']):02d}:00, average {low['avg_pm25']:.1f} µg/m³.", '',
        f'A day is poor at a station when its average PM2.5 is above {POOR} µg/m³.', ''])


def main():
    readings = pd.read_csv(CLEAN)
    stations, hours, daily = by_station(readings), by_hour(readings), daily_average(readings)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / 'summary.md').write_text(summary(stations, hours), encoding='utf-8')
    for name, df in (('by_station', stations), ('by_hour', hours), ('daily_average', daily)):
        df.assign(avg_pm25=df['avg_pm25'].round(1)).to_csv(OUT / f'{name}.csv', index=False)
    print(summary(stations, hours))


if __name__ == '__main__':
    main()
