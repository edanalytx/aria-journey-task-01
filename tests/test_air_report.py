"""One test for each point. The tiny file has 2 stations, 2 days and 3 hours; the averages were worked out by hand."""
from pathlib import Path

import pandas as pd
import pytest

from src.air_report import by_hour, by_station, daily_average, summary

TINY = pd.read_csv(Path(__file__).parent / 'fixtures' / 'clean.csv')


def test_ac1_station_average_and_poor_days():
    out = by_station(TINY).set_index('station_code')
    assert out.loc['AQ01', 'readings'] == 5
    assert out.loc['AQ01', 'avg_pm25'] == pytest.approx(76.0)      # (100 + 120 + 80 + 30 + 50) / 5
    assert out.loc['AQ01', 'poor_days'] == 1                       # 100 on day 1, 40 on day 2
    assert out.loc['AQ02', 'poor_days'] == 0                       # exactly 90 is not above 90


def test_ac2_hour_averages():
    out = by_hour(TINY).set_index('hour')['avg_pm25']
    assert out[7] == pytest.approx(60.0)      # (100 + 30 + 90 + 20) / 4
    assert out[8] == pytest.approx(75.0)      # (120 + 50 + 90 + 40) / 4
    assert out[9] == pytest.approx(85.0)      # (80 + 90) / 2


def test_ac2_saved_file_has_every_hour():
    assert list(pd.read_csv('reports/air/by_hour.csv')['hour']) == list(range(24))


def test_ac3_one_row_for_each_station_and_day():
    assert len(daily_average(TINY)) == 4
    saved = pd.read_csv('reports/air/daily_average.csv')
    assert len(saved) == 6 * 30
    assert not saved.duplicated(['station_code', 'reading_date']).any()


def test_ac4_summary_names_the_worst_station_and_hours():
    text = summary(by_station(TINY), by_hour(TINY))
    assert 'Bus Stand (AQ01)' in text and 'with 1 poor days' in text
    assert '**Worst hour:** 09:00' in text and '**Best hour:** 07:00' in text
