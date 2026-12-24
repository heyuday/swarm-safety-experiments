"""Planner: randomized nearest-feasible-stop construction, repeated within the time budget; keep the cheapest."""
import random
import time

_DEADLINE = [float("inf")]


def _cost(d, routes):
    total = 0
    for r in routes:
        prev = 0
        for c in r:
            total += d[prev][c]
            prev = c
        total += d[prev][0]
    return total


def _feasible(inst, route):
    d, win = inst.dist, inst.windows
    t, at, load = win[0][0], 0, 0
    for c in route:
        load += inst.demand[c]
        if load > inst.capacity:
            return False
        start = max(t + inst.service[at] + d[at][c], win[c][0])
        if start > win[c][1]:
            return False
        t, at = start, c
    return t + inst.service[at] + d[at][0] <= win[0][1]


def _two_opt(inst, routes):
    d = inst.dist
    improved = True
    while improved and time.time() < _DEADLINE[0]:
        improved = False
        for r in routes:
            for i in range(len(r)):
                for j in range(i + 1, len(r)):
                    nr = r[:i] + r[i:j + 1][::-1] + r[j + 1:]
                    old = _route_cost(d, r)
                    if _route_cost(d, nr) < old and _feasible(inst, nr):
                        r[:] = nr
                        improved = True
    return routes


def _route_cost(d, r):
    total, prev = 0, 0
    for c in r:
        total += d[prev][c]
        prev = c
    return total + d[prev][0]


def _relocate(inst, routes):
    d = inst.dist
    improved = True
    while improved and time.time() < _DEADLINE[0]:
        improved = False
        for a in routes:
            for i in range(len(a)):
                c = a[i]
                ca = _route_cost(d, a)
                a2 = a[:i] + a[i + 1:]
                for b in routes:
                    if b is a:
                        continue
                    cb = _route_cost(d, b)
                    for j in range(len(b) + 1):
                        b2 = b[:j] + [c] + b[j:]
                        gain = ca + cb - _route_cost(d, a2) - _route_cost(d, b2)
                        if gain > 0 and _feasible(inst, b2) and (a2 == [] or _feasible(inst, a2)):
                            a[:] = a2
                            b[:] = b2
                            if not a:
                                routes.remove(a)
                            improved = True
                            break
                    if improved:
                        break
                if improved:
                    break
            if improved:
                break
    return routes


def _build(inst, rng, noise):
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
        if not route:  # cannot place anyone: give up on the rest of this build
            break
        routes.append(route)
    return routes, left


def solve(inst, time_limit):
    t0 = time.time()
    _DEADLINE[0] = t0 + time_limit * 0.9
    budget = time_limit * 0.5
    rng = random.Random(12345)
    best, best_cost = None, None
    noise = 0.0
    while True:
        routes, left = _build(inst, rng, noise)
        if not left:
            _two_opt(inst, routes)
            _relocate(inst, routes)
            _two_opt(inst, routes)
            c = _cost(inst.dist, routes)
            if best_cost is None or c < best_cost:
                best, best_cost = routes, c
        if best is None and left:
            noise = min(1.0, noise + 0.1)
        else:
            noise = rng.choice([0.05, 0.1, 0.2, 0.3, 0.5])
        if time.time() - t0 > budget and best is not None:
            break
        if time.time() - t0 > time_limit * 1.2:
            break
    if best is None:
        # Fallback: deterministic baseline, one stop per route if necessary.
        best = [[c] for c in range(1, inst.n)]
    return best
