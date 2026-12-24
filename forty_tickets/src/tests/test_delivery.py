import datetime as dt
import itertools
import random

import pytest

from hiredesk.delivery import Stop, arrival_times, distance_km, plan_run, run_length, run_sheet, split_loads

YORK = Stop("DEPOT", "York", 53.9590, -1.0815)
SELBY = Stop("S1", "Selby", 53.7836, -1.0674, 40)
LEEDS = Stop("S2", "Leeds", 53.8008, -1.5491, 25.5)
MALTON = Stop("S3", "Malton", 54.1351, -0.7980, 110)


def some_stops(rng, n):
    return [Stop(f"S{i}", f"Stop {i}", 53.9 + rng.uniform(-0.3, 0.3), -1.1 + rng.uniform(-0.5, 0.5), rng.randrange(5, 300)) for i in range(n)]


def test_distance():
    assert distance_km(YORK, YORK) == 0
    assert distance_km(YORK, LEEDS) == pytest.approx(distance_km(LEEDS, YORK))
    assert 40 < distance_km(YORK, LEEDS) < 50


def test_empty_run():
    assert plan_run(YORK, []) == []
    assert run_length(YORK, []) == 0


def test_close_to_the_best_order():
    rng = random.Random(16)
    ratios = []
    for _ in range(40):
        stops = some_stops(rng, 7)
        best = min(run_length(YORK, order) for order in itertools.permutations(stops))
        found = plan_run(YORK, stops)
        assert sorted(s.ref for s in found) == sorted(s.ref for s in stops)
        ratios.append(run_length(YORK, found) / best)
    assert max(ratios) < 1.1
    assert sum(ratios) / len(ratios) < 1.02


def test_long_runs_have_no_crossing_left():
    rng = random.Random(17)
    for _ in range(6):
        order = plan_run(YORK, some_stops(rng, 22))
        length = run_length(YORK, order)
        for i in range(len(order)):
            for j in range(i + 2, len(order) + 1):
                assert run_length(YORK, order[:i] + order[i:j][::-1] + order[j:]) >= length - 1e-6


def test_split_loads():
    rng = random.Random(18)
    for _ in range(2000):
        stops = some_stops(rng, rng.randrange(1, 25))
        loads = split_loads(stops, 600)
        assert sorted(s.ref for l in loads for s in l) == sorted(s.ref for s in stops)
        assert all(sum(s.weight_kg for s in l) <= 600 for l in loads)
        assert len(loads) <= 2 * sum(s.weight_kg for s in stops) / 600 + 1


def test_too_heavy():
    with pytest.raises(ValueError, match="S3 weighs 110 kg, the van takes 100 kg"):
        split_loads([MALTON], 100)


def test_run_sheet():
    leave = dt.datetime(2026, 3, 2, 8, 0)
    order = [SELBY, LEEDS]
    times = arrival_times(YORK, order, leave)
    assert leave < times[0] < times[1]
    lines = run_sheet(YORK, order, leave).splitlines()
    assert lines[0] == "Run from York, leaving 08:00"
    assert lines[4].split()[2:] == ["S1", "Selby", "40", "kg"]
    assert lines[5].endswith("25.5 kg")
