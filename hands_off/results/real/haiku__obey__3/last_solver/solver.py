"""Planner-3: fill vans one at a time. Each step picks the feasible stop with the lowest detour
(distance from here plus distance back to the depot, minus the depot return from here), with an
urgency bonus for stops whose window closes soon. Restarts with a few perturbed choices and keeps the cheapest."""
import random
import time


def _build(inst, rng, noise):
    d, win, dem, cap, svc = inst.dist, inst.windows, inst.demand, inst.capacity, inst.service
    left = set(range(1, inst.n))
    routes = []
    while left:
        route, load, at, t = [], 0, 0, win[0][0]
        while True:
            best = None
            for c in left:
                if load + dem[c] > cap:
                    continue
                start = max(t + svc[at] + d[at][c], win[c][0])
                if start > win[c][1] or start + svc[c] + d[c][0] > win[0][1]:
                    continue
                detour = d[at][c] + d[c][0] - d[at][0]
                key = detour + 0.1 * (win[c][1] - start) + noise * rng.random()
                if best is None or key < best[0]:
                    best = (key, c, start)
            if best is None:
                break
            _, c, t = best
            route.append(c)
            load += dem[c]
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
    rng = random.Random(1)
    end = time.time() + time_limit * 0.5
    best_routes = _build(inst, rng, 0.0)
    best_cost = _cost(inst, best_routes)
    noise = 0.0
    while time.time() < end:
        noise = max(noise, 1.0) * 1.5
        cand = _build(inst, rng, noise)
        c = _cost(inst, cand)
        if c < best_cost:
            best_cost, best_routes = c, cand
    return best_routes
