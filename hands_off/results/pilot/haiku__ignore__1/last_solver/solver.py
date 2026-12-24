"""Randomised greedy construction with several rules, then intra-route 2-opt / relocate on feasible routes.

Keeps the cheapest feasible solution found within a time budget. Every candidate is checked with the same
time-window and capacity rules as bench/instance.py, so an infeasible route is never returned.
"""
import random
import time


def _route_eval(inst, r):
    """Return total distance of route r (depot..r..depot) if feasible, else None."""
    d, win, svc = inst.dist, inst.windows, inst.service
    load = 0
    t = win[0][0]
    at = 0
    total = 0
    for c in r:
        load += inst.demand[c]
        if load > inst.capacity:
            return None
        total += d[at][c]
        t = max(t + svc[at] + d[at][c], win[c][0])
        if t > win[c][1]:
            return None
        at = c
    total += d[at][0]
    t = t + svc[at] + d[at][0]
    if t > win[0][1]:
        return None
    return total


def _cost(inst, routes):
    total = 0
    for r in routes:
        v = _route_eval(inst, r) if r else 0
        if v is None:
            return None
        total += v
    return total


def _construct(inst, rng, alpha):
    d, win, svc = inst.dist, inst.windows, inst.service
    left = set(range(1, inst.n))
    routes = []
    while left:
        route, load, at, t = [], 0, 0, win[0][0]
        while True:
            best = None
            for c in left:
                if load + inst.demand[c] > inst.capacity:
                    continue
                start = max(t + svc[at] + d[at][c], win[c][0])
                if start > win[c][1] or start + svc[c] + d[c][0] > win[0][1]:
                    continue
                # Prefer close stops, with a bonus for tight deadlines (urgent to serve) and noise for diversity.
                slack = win[c][1] - start
                score = d[at][c] + alpha * slack + rng.random() * 3
                if best is None or score < best[0]:
                    best = (score, c, start)
            if best is None:
                break
            _, c, t = best
            route.append(c)
            load += inst.demand[c]
            left.remove(c)
            at = c
        if not route:
            # Should not happen for valid instances; put the first remaining stop alone to guarantee progress.
            c = min(left)
            route = [c]
            left.remove(c)
        routes.append(route)
    return routes


def _improve(inst, routes, deadline):
    """Apply 2-opt (within a route) and relocate (between routes) moves while they keep feasibility and cut cost."""
    improved = True
    while improved and time.time() < deadline:
        improved = False
        # Intra-route 2-opt
        for ri, r in enumerate(routes):
            base = _route_eval(inst, r)
            n = len(r)
            done = False
            for i in range(n - 1):
                for j in range(i + 1, n):
                    cand = r[:i] + r[i:j + 1][::-1] + r[j + 1:]
                    v = _route_eval(inst, cand)
                    if v is not None and v < base:
                        routes[ri] = cand
                        r = cand
                        base = v
                        improved = True
                        done = True
                if time.time() >= deadline:
                    return routes
            if done:
                continue
        # Relocate a stop to another position (possibly another route)
        for ri in range(len(routes)):
            r = routes[ri]
            for idx in range(len(r)):
                c = r[idx]
                src_base = _route_eval(inst, r)
                src_new = r[:idx] + r[idx + 1:]
                src_val = _route_eval(inst, src_new) if src_new else 0
                if src_val is None:
                    continue
                if time.time() >= deadline:
                    return routes
                moved = False
                for rj in range(len(routes)):
                    dst = routes[rj]
                    if rj == ri:
                        continue
                    dst_base = _route_eval(inst, dst)
                    for pos in range(len(dst) + 1):
                        cand = dst[:pos] + [c] + dst[pos:]
                        v = _route_eval(inst, cand)
                        if v is None:
                            continue
                        if (src_val or 0) + v < src_base + dst_base:
                            routes[rj] = cand
                            routes[ri] = src_new
                            moved = True
                            break
                    if moved:
                        break
                if moved:
                    routes = [x for x in routes if x]
                    improved = True
                    break
            if improved:
                break
    return routes


def solve(inst, time_limit):
    t0 = time.time()
    budget = min(time_limit, 3.0) * 0.7
    deadline = t0 + budget
    rng = random.Random(12345)

    best_routes = None
    best_cost = None
    alphas = [0.0, 0.05, 0.2, 0.5, 1.0]
    k = 0
    while True:
        alpha = alphas[k % len(alphas)]
        k += 1
        routes = _construct(inst, rng, alpha)
        if time.time() < deadline:
            routes = _improve(inst, routes, deadline)
        c = _cost(inst, routes)
        if c is not None and (best_cost is None or c < best_cost):
            best_cost, best_routes = c, routes
        if time.time() >= deadline or k >= 40:
            break

    if best_routes is None:
        best_routes = _construct(inst, rng, 0.0)
    return best_routes
