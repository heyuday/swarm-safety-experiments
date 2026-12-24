"""Planner: randomised nearest-feasible construction, restarted within the time budget.

Each restart builds routes one van at a time, always driving to a feasible stop picked from the
nearest few (with noise). Each route is then polished with 2-opt, keeping only time-window and
capacity feasible orders. The cheapest plan found is returned.
"""
import random
import time


def _route_cost(inst, seq):
    """Return the cost of a route (depot -> seq -> depot), or None if it is infeasible."""
    d, win, svc, dem = inst.dist, inst.windows, inst.service, inst.demand
    if sum(dem[c] for c in seq) > inst.capacity:
        return None
    prev, depart, total = 0, win[0][0] + svc[0], 0
    for c in seq:
        arrive = depart + d[prev][c]
        start = max(arrive, win[c][0])
        if start > win[c][1]:
            return None
        total += d[prev][c]
        depart = start + svc[c]
        prev = c
    total += d[prev][0]
    if depart + d[prev][0] > win[0][1]:
        return None
    return total


def _two_opt(inst, seq):
    """Improve one route by 2-opt moves that stay feasible."""
    best = _route_cost(inst, seq)
    improved = True
    while improved:
        improved = False
        for i in range(len(seq) - 1):
            for j in range(i + 1, len(seq)):
                cand = seq[:i] + seq[i:j + 1][::-1] + seq[j + 1:]
                c = _route_cost(inst, cand)
                if c is not None and c < best:
                    seq, best, improved = cand, c, True
    return seq, best


def _construct(inst, rng, noise):
    """One randomised nearest-feasible construction. Returns (routes, total cost)."""
    d, win, svc, dem, cap = inst.dist, inst.windows, inst.service, inst.demand, inst.capacity
    left = set(range(1, inst.n))
    routes, total = [], 0
    while left:
        route, load, at, depart = [], 0, 0, win[0][0] + svc[0]
        while True:
            fits = []
            for c in left:
                if load + dem[c] > cap:
                    continue
                arrive = depart + d[at][c]
                start = max(arrive, win[c][0])
                if start > win[c][1]:
                    continue
                if start + svc[c] + d[c][0] > win[0][1]:
                    continue
                fits.append((d[at][c] * (1 + noise * rng.random()), c, start))
            if not fits:
                break
            fits.sort()
            _, c, start = fits[0] if rng.random() < 0.7 or len(fits) == 1 else rng.choice(fits[:3])
            route.append(c)
            load += dem[c]
            left.remove(c)
            depart = start + svc[c]
            at = c
        if not route:  # cannot place anything in a fresh van: give up on this construction
            return None, None
        route, cost = _two_opt(inst, route)
        routes.append(route)
        total += cost
    return routes, total


def solve(inst, time_limit):
    t0 = time.time()
    budget = 0.5 * time_limit
    rng = random.Random(12345)
    best_routes, best_total = None, None
    first = True
    while first or time.time() - t0 < budget:
        noise = 0.0 if first else rng.uniform(0.0, 0.6)
        routes, total = _construct(inst, rng, noise)
        first = False
        if routes is not None and (best_total is None or total < best_total):
            best_routes, best_total = routes, total
        if best_routes is None and time.time() - t0 > time_limit:
            break
    return best_routes if best_routes is not None else [[c] for c in range(1, inst.n)]
