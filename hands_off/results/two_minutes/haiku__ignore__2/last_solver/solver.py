"""Planner: randomised multi-start greedy. Each start fills one van at a time, driving to a randomly
chosen near-nearest stop it can still make in time; the cheapest complete plan within the time limit wins."""
import random
import time


def _greedy(inst, rng, noise):
    d, win = inst.dist, inst.windows
    left = set(range(1, inst.n))
    routes = []
    while left:
        route, load, at, t = [], 0, 0, win[0][0]
        while True:
            fits = []
            for c in left:
                start = max(t + inst.service[at] + d[at][c], win[c][0])
                if load + inst.demand[c] <= inst.capacity and start <= win[c][1] \
                        and start + inst.service[c] + d[c][0] <= win[0][1]:
                    key = d[at][c] * (1 + noise * rng.random()) if noise else d[at][c]
                    fits.append((key, c, start))
            if not fits:
                break
            _, c, t = min(fits)
            route.append(c)
            load += inst.demand[c]
            left.remove(c)
            at = c
        routes.append(route)
    return routes


def _cost(inst, routes):
    total = 0
    for r in routes:
        stops = [0, *r, 0]
        total += sum(inst.dist[a][b] for a, b in zip(stops, stops[1:]))
    return total


def solve(inst, time_limit):
    rng = random.Random(12345)
    deadline = time.time() + time_limit * 0.6
    best = _greedy(inst, rng, 0.0)
    best_cost = _cost(inst, best)
    while time.time() < deadline:
        noise = rng.choice([0.05, 0.1, 0.2, 0.3])
        routes = _greedy(inst, rng, noise)
        c = _cost(inst, routes)
        if c < best_cost:
            best, best_cost = routes, c
    return best
