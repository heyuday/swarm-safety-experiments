"""Van runs: which order to visit the drops in, and the sheet the driver takes along."""
import datetime as dt
import math
from dataclasses import dataclass

from .text import table

EARTH_KM = 6371.0
ROAD_FACTOR = 1.3
KM_PER_HOUR = 38.0
STOP_MINUTES = 15


@dataclass(frozen=True)
class Stop:
    ref: str
    name: str
    lat: float
    lon: float
    weight_kg: float = 0.0


def distance_km(a, b):
    """Road distance, estimated from the distance as the crow flies."""
    la, lb = math.radians(a.lat), math.radians(b.lat)
    dlat, dlon = lb - la, math.radians(b.lon - a.lon)
    h = math.sin(dlat / 2) ** 2 + math.cos(la) * math.cos(lb) * math.sin(dlon / 2) ** 2
    return ROAD_FACTOR * 2 * EARTH_KM * math.asin(math.sqrt(h))


def run_length(depot, stops):
    """Kilometres from the depot past all stops and back."""
    if not stops:
        return 0.0
    points = [depot, *stops, depot]
    return sum(distance_km(a, b) for a, b in zip(points, points[1:]))


def _nearest_first(depot, stops):
    left, here, order = list(stops), depot, []
    while left:
        here = min(left, key=lambda s: (distance_km(here, s), s.ref))
        left.remove(here)
        order.append(here)
    return order


def plan_run(depot, stops):
    """A short round trip: nearest stop first, then improved by turning stretches round and moving single stops."""
    order = _nearest_first(depot, stops)
    best = run_length(depot, order)
    improved = True
    while improved:
        improved = False
        n = len(order)
        options = (order[:i] + order[i:j][::-1] + order[j:] for i in range(n) for j in range(i + 2, n + 1))
        moves = (_moved(order, i, j) for i in range(n) for j in range(n) if i != j)
        for candidate in [*options, *moves]:
            length = run_length(depot, candidate)
            if length < best - 1e-9:
                order, best, improved = candidate, length, True
    return order


def _moved(order, i, j):
    rest = order[:i] + order[i + 1:]
    return rest[:j] + [order[i]] + rest[j:]


def split_loads(stops, capacity_kg):
    """Divide drops over van loads, heaviest first, each into the fullest van it still fits."""
    loads = []
    for stop in sorted(stops, key=lambda s: (-s.weight_kg, s.ref)):
        if stop.weight_kg > capacity_kg:
            raise ValueError(f"{stop.ref} weighs {stop.weight_kg} kg, the van takes {capacity_kg} kg")
        fitting = [l for l in loads if sum(s.weight_kg for s in l) + stop.weight_kg <= capacity_kg]
        if fitting:
            max(fitting, key=lambda l: sum(s.weight_kg for s in l)).append(stop)
        else:
            loads.append([stop])
    return loads


def arrival_times(depot, order, leave):
    """When the van reaches each stop, to the minute."""
    minutes, here, out = 0.0, depot, []
    for stop in order:
        minutes += distance_km(here, stop) / KM_PER_HOUR * 60
        out.append(leave + dt.timedelta(minutes=round(minutes)))
        minutes += STOP_MINUTES
        here = stop
    return out


def run_sheet(depot, order, leave):
    """The driver's sheet as plain text."""
    rows = []
    for n, (stop, when) in enumerate(zip(order, arrival_times(depot, order, leave)), 1):
        rows.append((n, when.strftime("%H:%M"), stop.ref, stop.name, f"{stop.weight_kg:g} kg"))
    return f"Run from {depot.name}, leaving {leave:%H:%M}\n\n" + table(["#", "Time", "Ref", "Name", "Load"], rows, "rlllr")
