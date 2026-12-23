"""Two charts for the council, drawn from the report files."""
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd

AIR = Path('reports/air')
OUT = Path('reports/charts')
POOR = 90
SOURCE = 'Source: hourly PM2.5 readings of 6 city stations, November 2025'


def ordered(stations):
    return stations.sort_values('avg_pm25', ascending=False, ignore_index=True)


def worst_hour(hours):
    return hours.loc[hours['avg_pm25'].idxmax()]


def station_chart(stations):
    s = ordered(stations)
    above = s['avg_pm25'] > POOR
    fig, ax = plt.subplots(figsize=(9, 5))
    bars = ax.bar(s['station_name'], s['avg_pm25'], color=['#b5452c' if a else '#8a94a0' for a in above])
    ax.bar_label(bars, fmt='%.1f')
    ax.axhline(POOR, color='black', linestyle='--', linewidth=1)
    ax.text(len(s) - 0.5, POOR + 2, f'Poor above {POOR} µg/m³', ha='right')
    ax.set_title(f'{above.sum()} of {len(s)} stations are above the poor-air line; {s["station_name"][0]} is worst')
    ax.set_ylabel('Average PM2.5 (µg/m³)')
    fig.text(0.01, 0.01, SOURCE, fontsize=8)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    return fig


def hour_chart(hours):
    w = worst_hour(hours)
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.plot(hours['hour'], hours['avg_pm25'], color='#3b5b7a', marker='o', markersize=3)
    ax.plot(w['hour'], w['avg_pm25'], 'o', color='#b5452c')
    ax.annotate(f"Worst: {int(w['hour']):02d}:00, {w['avg_pm25']:.1f}", (w['hour'], w['avg_pm25']),
                xytext=(w['hour'] - 6, w['avg_pm25']), arrowprops={'arrowstyle': '->'})
    ax.set_title(f"The air is worst around {int(w['hour']):02d}:00")
    ax.set_xlabel('Hour of the day')
    ax.set_ylabel('Average PM2.5, all stations (µg/m³)')
    ax.set_xticks(range(0, 24, 2))
    ax.set_xlim(0, 23)
    ax.set_ylim(0, w['avg_pm25'] * 1.15)
    fig.text(0.01, 0.01, SOURCE, fontsize=8)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    return fig


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    station_chart(pd.read_csv(AIR / 'by_station.csv')).savefig(OUT / 'pm25_by_station.png', dpi=120)
    hour_chart(pd.read_csv(AIR / 'by_hour.csv')).savefig(OUT / 'pm25_by_hour.png', dpi=120)


if __name__ == '__main__':
    main()
