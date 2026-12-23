"""One test for each point of the story, on tiny files in tests/fixtures/."""
from pathlib import Path

import pandas as pd

from src.combine_networks import clean, read_fixed, read_sensor

FIX = Path(__file__).parent / 'fixtures'


def run():
    readings = pd.concat([read_fixed(FIX / 'fixed.csv'), read_sensor(FIX / 'sensor.csv')], ignore_index=True)
    return clean(readings, pd.read_csv(FIX / 'stations.csv'))


def test_ac1_one_sensor_line_becomes_three_readings():
    readings = read_sensor(FIX / 'sensor.csv')
    assert len(readings) == 3
    assert set(readings['reading_time']) == {pd.Timestamp('2025-11-05 08:00')}
    kept, rejected, _ = run()
    sensor = kept[kept['network'] == 'Sensor']
    assert dict(zip(sensor['station_code'], sensor['pm25'])) == {'AQ04': 61, 'AQ05': 74}
    blank = rejected[rejected['station_code'] == 'AQ06']
    assert list(blank['reason']) == ['missing_value']


def test_ac2_bad_readings_are_set_aside_with_a_reason():
    kept, rejected, _ = run()
    fixed = rejected[rejected['network'] == 'Fixed']
    assert dict(zip(zip(fixed['station_code'], fixed['reading_time']), fixed['reason'])) == {
        ('AQ99', '2025-11-05 08:00'): 'unknown_station',
        ('AQ01', '2025-11-05 09:00'): 'missing_value',
        ('AQ01', '2025-11-05 10:00'): 'bad_value',
        ('AQ01', '2025-11-05 11:00'): 'bad_value',
    }
    assert {0, 900} <= set(kept['pm25'])          # the two limits themselves are fine


def test_ac3_a_repeated_reading_is_kept_once():
    kept, _, counts = run()
    same = kept[(kept['station_code'] == 'AQ01') & (kept['reading_time'] == '2025-11-05 08:00')]
    assert len(same) == 1
    assert counts['Fixed']['repeats_removed'] == 1


def test_ac4_the_counts_add_up_for_each_network():
    _, _, counts = run()
    assert counts['Fixed']['readings_read'] == 8 and counts['Sensor']['readings_read'] == 3
    for c in counts.values():
        assert c['readings_read'] == c['repeats_removed'] + c['rejected'] + c['kept']
