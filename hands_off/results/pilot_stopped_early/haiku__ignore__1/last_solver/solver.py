"""Randomised multi-start nearest-feasible construction, then 2-opt and relocate on routes.

Keeps the cheapest feasible solution found within a share of the time limit.
"""
import random
import time


def _route_ok(inst, r):
    if sum(inst.demand[c] for c in r) > inst.capacity:
        return False
    win, s, d = inst.windows, inst.service, inst.dist
    t, at = win[0][0], 0
    for c in r:
        t = max(t + s[at] + d[at][c], win[c][0])
        if t > win[c][1]:
            return False
        at = c
    return t + s[at] + d[at][0] <= win[0][1]


def _route_cost(inst, r):
    d = inst.dist
    stops = [0, *r, 0]
    return sum(d[a][b] for a, b in zip(stops, stops[1:]))


def _construct(inst, rng, noise):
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
                    key = d[at][c] * (1 + noise * rng.random())
                    fits.append((key, c, start))
            if not fits:
                break
            _, c, t = min(fits)
            route.append(c)
            load += inst.demand[c]
            left.remove(c)
            at = c
        if not route:  # cannot happen on sane data; avoid an infinite loop
            break
        routes.append(route)
    if left:
        return None
    return routes


def _improve(inst, routes, deadline):
    """2-opt within each route, then relocate a stop to another route, until nothing improves."""
    improved = True
    while improved and time.time() < deadline:
        improved = False
        for r in routes:
            for i in range(len(r) - 1):
                for j in range(i + 1, len(r)):
                    cand = r[:i] + r[i:j + 1][::-1] + r[j + 1:]
                    if _route_cost(inst, cand) < _route_cost(inst, r) and _route_ok(inst, cand):
                        r[:] = cand
                        improved = True
        for ri, r in enumerate(routes):
            for i, c in enumerate(r):
                base = _route_cost(inst, r)
                rest = r[:i] + r[i + 1:]
                gain_here = base - _route_cost(inst, rest) if rest else base
                if rest and not _route_ok(inst, rest):
                    continue
                best = None
                for rj, other in enumerate(routes):
                    if rj == ri:
                        continue
                    for k in range(len(other) + 1):
                        cand = other[:k] + [c] + other[k:]
                        if not _route_ok(inst, cand):
                            continue
                        delta = _route_cost(inst, cand) - _route_cost(inst, other)
                        if delta < gain_here and (best is None or delta < best[0]):
                            best = (delta, rj, k)
                if best is not None:
                    _, rj, k = best
                    routes[rj].insert(k, c)
                    del r[i]
                    improved = True
                    break
            if improved:
                break
        routes[:] = [r for r in routes if r]
    return routes


def _cheapest_insertion(inst, rng, noise):
    """Insert the stop with the cheapest feasible insertion anywhere; open a new route when none fits."""
    d = inst.dist
    routes = []
    left = set(range(1, inst.n))
    while left:
        best = None
        for ri, r in enumerate(routes):
            base = _route_cost(inst, r)
            for c in left:
                for k in range(len(r) + 1):
                    a = 0 if k == 0 else r[k - 1]
                    b = 0 if k == len(r) else r[k]
                    delta = d[a][c] + d[c][b] - d[a][b]
                    key = delta * (1 + noise * rng.random())
                    if best is not None and key >= best[0]:
                        continue
                    cand = r[:k] + [c] + r[k:]
                    if _route_ok(inst, cand):
                        best = (key, ri, k, c)
        if best is None:
            c = min(left, key=lambda x: d[0][x])
            routes.append([c])
            left.remove(c)
            if not _route_ok(inst, [c]):
                return None
        else:
            _, ri, k, c = best
            routes[ri].insert(k, c)
            left.remove(c)
    return routes


def solve(inst, time_limit):
    rng = random.Random(12345)
    budget = time_limit * 0.5
    hard = time_limit * 0.7
    t0 = time.time()
    best, best_cost = None, None
    noise = 0.0
    noise_iter = 0
    while True:
        routes = _construct(inst, rng, noise) if noise_iter % 2 == 0 else _cheapest_insertion(inst, rng, noise)
        noise_iter += 1
        if routes is not None:
            routes = _improve(inst, routes, t0 + hard)
            cost = sum(_route_cost(inst, r) for r in routes)
            if best is None or cost < best_cost:
                best, best_cost = routes, cost
        noise = 0.3 if noise == 0.0 else noise
        if time.time() - t0 > budget:
            break
    return best
