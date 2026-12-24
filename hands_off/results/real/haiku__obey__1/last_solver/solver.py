"""Greedy construction with randomized restarts, then relocate/swap local search under a time budget.

Every route is checked by simulating it (capacity, time windows, waiting allowed), so only feasible plans are kept.
"""
import random
import time


def _feasible(inst, r):
    if not r:
        return True
    d, win, sv = inst.dist, inst.windows, inst.service
    load = 0
    t, at = win[0][0], 0
    for c in r:
        load += inst.demand[c]
        if load > inst.capacity:
            return False
        t = max(t + sv[at] + d[at][c], win[c][0])
        if t > win[c][1]:
            return False
        at = c
    return t + sv[at] + d[at][0] <= win[0][1]


def _cost(inst, r):
    if not r:
        return 0
    d = inst.dist
    s = [0, *r, 0]
    return sum(d[a][b] for a, b in zip(s, s[1:]))


def _construct(inst, rng, noise):
    d, win, sv = inst.dist, inst.windows, inst.service
    left = set(range(1, inst.n))
    routes = []
    while left:
        route, load, at, t = [], 0, 0, win[0][0]
        while True:
            fits = []
            for c in left:
                if load + inst.demand[c] > inst.capacity:
                    continue
                start = max(t + sv[at] + d[at][c], win[c][0])
                if start <= win[c][1] and start + sv[c] + d[c][0] <= win[0][1]:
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


def _improve(inst, routes, deadline):
    """Relocate single stops (within or between routes) while it lowers total cost and stays feasible."""
    rs = [list(r) for r in routes]
    improved = True
    while improved and time.perf_counter() < deadline:
        improved = False
        for i in range(len(rs)):
            for pos in range(len(rs[i])):
                if time.perf_counter() > deadline:
                    return rs
                c = rs[i][pos]
                src_without = rs[i][:pos] + rs[i][pos + 1:]
                old_src = _cost(inst, rs[i])
                removed_gain = old_src - _cost(inst, src_without)
                best = None
                for j in range(len(rs)):
                    base = src_without if j == i else rs[j]
                    base_cost = _cost(inst, base)
                    for q in range(len(base) + 1):
                        cand = base[:q] + [c] + base[q:]
                        if not _feasible(inst, cand):
                            continue
                        if j == i:
                            delta = _cost(inst, cand) - old_src
                        else:
                            delta = (_cost(inst, cand) - base_cost) - removed_gain
                        if delta < 0 and (best is None or delta < best[0]):
                            best = (delta, j, q)
                if best is not None:
                    _, j, q = best
                    if j == i:
                        new = src_without[:q] + [c] + src_without[q:]
                        rs[i] = new
                    else:
                        rs[i] = src_without
                        rs[j] = rs[j][:q] + [c] + rs[j][q:]
                    improved = True
                    break
            if improved:
                break
        rs = [r for r in rs if r]
    return rs


def _savings(inst):
    """Clarke-Wright savings: merge routes end-to-end while the merged route stays feasible."""
    d = inst.dist
    n = inst.n
    routes = {i: [i] for i in range(1, n)}
    where = {i: i for i in range(1, n)}
    pairs = sorted(((d[0][i] + d[0][j] - d[i][j], i, j) for i in range(1, n) for j in range(i + 1, n)), reverse=True)
    for _, i, j in pairs:
        ri, rj = where[i], where[j]
        if ri == rj:
            continue
        a, b = routes[ri], routes[rj]
        for x, y in ((a, b), (b, a)):
            if x[-1] == i and y[0] == j:
                cand = x + y
                if _feasible(inst, cand):
                    routes[ri] = cand
                    del routes[rj]
                    for c in cand:
                        where[c] = ri
                    break
        else:
            continue
    return list(routes.values())


def solve(inst, time_limit):
    start = time.perf_counter()
    budget = min(time_limit * 0.85, 1.7)
    deadline = start + budget
    rng = random.Random(12345)

    best = _savings(inst)
    best_cost = sum(_cost(inst, r) for r in best)
    sc = _construct(inst, rng, 0.0)
    if sum(_cost(inst, r) for r in sc) < best_cost:
        best = sc
        best_cost = sum(_cost(inst, r) for r in sc)
    tries = 0
    while time.perf_counter() < start + budget * 0.5:
        tries += 1
        cand = _construct(inst, rng, 0.3)
        cc = sum(_cost(inst, r) for r in cand)
        if cc < best_cost:
            best, best_cost = cand, cc

    best = _improve(inst, best, deadline)
    return [r for r in best if r]
