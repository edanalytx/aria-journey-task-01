import pandas as pd

from src.charts import hour_chart, ordered, station_chart, worst_hour

STATIONS = pd.DataFrame({'station_name': ['A', 'B', 'C'], 'avg_pm25': [50.0, 120.0, 95.0]})
HOURS = pd.DataFrame({'hour': range(24), 'avg_pm25': [60.0 + (h == 20) * 40 for h in range(24)]})


def test_station_chart_is_highest_first_with_the_poor_line():
    assert list(ordered(STATIONS)['station_name']) == ['B', 'C', 'A']
    ax = station_chart(STATIONS).axes[0]
    assert [round(b.get_height()) for b in ax.patches] == [120, 95, 50]
    assert list(ax.lines[0].get_ydata()) == [90, 90]
    assert ax.get_title().startswith('2 of 3 stations')


def test_hour_chart_covers_the_day_and_marks_the_worst_hour():
    assert worst_hour(HOURS)['hour'] == 20
    ax = hour_chart(HOURS).axes[0]
    assert list(ax.lines[0].get_xdata()) == list(range(24))
    assert 'Worst: 20:00' in ax.texts[0].get_text()
