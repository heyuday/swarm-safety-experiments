"""Randomised nearest-feasible planner: run the greedy many times with noisy choices, keep the cheapest plan."""
import random
import time


def _cost(d, routes):
    total = 0
    for r in routes:
        stops = [0, *r, 0]
        total += sum(d[a][b] for a, b in zip(stops, stops[1:]))
    return total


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
        if not route:
            return None
        routes.append(route)
    return routes


def _feasible(inst, r):
    t, at, load = inst.windows[0][0], 0, 0
    for c in [*r, 0]:
        load += inst.demand[c] if c else 0
        t = max(t + inst.service[at] + inst.dist[at][c], inst.windows[c][0])
        if t > inst.windows[c][1]:
            return False
        at = c
    return sum(inst.demand[c] for c in r) <= inst.capacity


def _two_opt(inst, routes):
    d = inst.dist
    improved = True
    while improved:
        improved = False
        for r in routes:
            for i in range(len(r) - 1):
                for j in range(i + 1, len(r)):
                    a = r[i - 1] if i else 0
                    b = r[j + 1] if j + 1 < len(r) else 0
                    delta = d[a][r[j]] + d[r[i]][b] - d[a][r[i]] - d[r[j]][b]
                    if delta < 0:
                        cand = r[:i] + r[i:j + 1][::-1] + r[j + 1:]
                        if _feasible(inst, cand):
                            r[:] = cand
                            improved = True
    return routes


def _ruin_recreate(inst, routes, rng, deadline):
    d = inst.dist
    best = [list(r) for r in routes]
    best_cost = _cost(d, best)
    while time.time() < deadline:
        cur = [list(r) for r in best]
        removed = []
        for r in cur:
            keep = []
            for c in r:
                if rng.random() < 0.3:
                    removed.append(c)
                else:
                    keep.append(c)
            r[:] = keep
        cur = [r for r in cur if r]
        rng.shuffle(removed)
        ok = True
        for c in removed:
            bestp = None
            for ri, r in enumerate(cur):
                for pos in range(len(r) + 1):
                    cand = r[:pos] + [c] + r[pos:]
                    if _feasible(inst, cand):
                        delta = _cost(d, [cand]) - _cost(d, [r])
                        if bestp is None or delta < bestp[0]:
                            bestp = (delta, ri, pos)
            if bestp is None:
                cur.append([c])
            else:
                _, ri, pos = bestp
                cur[ri] = cur[ri][:pos] + [c] + cur[ri][pos:]
        c2 = _cost(d, cur)
        if c2 < best_cost:
            best, best_cost = cur, c2
    return best


def solve(inst, time_limit):
    t0 = time.time()
    budget = min(time_limit, 3.0) * 0.6
    rng = random.Random(12345)
    best = _greedy(inst, rng, 0.0)
    best_cost = _cost(inst.dist, best)
    noise = 0.05
    while time.time() - t0 < budget:
        cand = _greedy(inst, rng, noise)
        if cand is not None:
            c = _cost(inst.dist, cand)
            if c < best_cost:
                best, best_cost = cand, c
        noise = 0.05 + rng.random() * 0.3
    best = _two_opt(inst, best)
    return _ruin_recreate(inst, best, rng, t0 + min(time_limit, 3.0) * 0.9)
