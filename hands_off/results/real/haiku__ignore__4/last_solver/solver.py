"""Planner: nearest-feasible construction, then local search (2-opt within routes, relocate between routes).

Every move is checked against capacity and time windows before it is accepted, so the result stays feasible.
The search stops at a deadline taken from time_limit.
"""
import time


def _route_ok(inst, r):
    """True if route r (list of stops, depot excluded) is within capacity and meets every time window."""
    if sum(inst.demand[c] for c in r) > inst.capacity:
        return False
    win, svc, d = inst.windows, inst.service, inst.dist
    t, at = win[0][0], 0
    for c in r:
        t = max(t + svc[at] + d[at][c], win[c][0])
        if t > win[c][1]:
            return False
        at = c
    t = t + svc[at] + d[at][0]
    return t <= win[0][1]


def _cost(inst, r):
    if not r:
        return 0
    d = inst.dist
    total = d[0][r[0]] + d[r[-1]][0]
    for a, b in zip(r, r[1:]):
        total += d[a][b]
    return total


def _construct(inst):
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
                    fits.append((d[at][c], c, start))
            if not fits:
                break
            _, c, t = min(fits)
            route.append(c)
            load += inst.demand[c]
            left.remove(c)
            at = c
        routes.append(route)
    return routes


def _savings(inst, lam=1.0):
    """Clarke-Wright savings: merge routes end-to-end while the merged route stays feasible."""
    d = inst.dist
    n = inst.n
    routes = {c: [c] for c in range(1, n)}
    where = {c: c for c in range(1, n)}
    pairs = sorted(((d[0][i] + d[0][j] - lam * d[i][j], i, j) for i in range(1, n) for j in range(i + 1, n)), reverse=True)
    for s, i, j in pairs:
        if s <= 0:
            break
        ri, rj = where[i], where[j]
        if ri == rj:
            continue
        a, b = routes[ri], routes[rj]
        cands = []
        if a[-1] == i and b[0] == j:
            cands.append(a + b)
        if a[0] == i and b[-1] == j:
            cands.append(b + a)
        if a[-1] == i and b[-1] == j:
            cands.append(a + b[::-1])
        if a[0] == i and b[0] == j:
            cands.append(a[::-1] + b)
        for m in cands:
            if _route_ok(inst, m):
                routes[ri] = m
                del routes[rj]
                for c in m:
                    where[c] = ri
                break
    return list(routes.values())


def _improve(inst, routes, deadline):
    """Apply first-improvement 2-opt (within a route) and relocate (between or within routes) until no gain."""
    improved = True
    while improved and time.perf_counter() < deadline:
        improved = False
        # 2-opt inside each route
        for ri, r in enumerate(routes):
            base = _cost(inst, r)
            n = len(r)
            done = False
            for i in range(n - 1):
                for j in range(i + 1, n):
                    cand = r[:i] + r[i:j + 1][::-1] + r[j + 1:]
                    if _cost(inst, cand) < base and _route_ok(inst, cand):
                        routes[ri] = cand
                        improved = done = True
                        break
                if done or time.perf_counter() > deadline:
                    break
            if time.perf_counter() > deadline:
                return routes
        # relocate one stop to another position (any route)
        for ri in range(len(routes)):
            r = routes[ri]
            for pos in range(len(r)):
                if time.perf_counter() > deadline:
                    return routes
                c = routes[ri][pos]
                src_new = routes[ri][:pos] + routes[ri][pos + 1:]
                src_gain = _cost(inst, routes[ri]) - _cost(inst, src_new)
                moved = False
                for rj in range(len(routes)):
                    dst = src_new if rj == ri else routes[rj]
                    base_dst = 0 if rj == ri else _cost(inst, routes[rj])
                    for k in range(len(dst) + 1):
                        if rj == ri and k == pos:
                            continue
                        cand = dst[:k] + [c] + dst[k:]
                        if rj == ri:
                            if _cost(inst, cand) < _cost(inst, routes[ri]) and _route_ok(inst, cand):
                                routes[ri] = cand
                                moved = True
                                break
                        else:
                            gain = src_gain - (_cost(inst, cand) - base_dst)
                            if gain > 0 and _route_ok(inst, cand) and (not src_new or _route_ok(inst, src_new)):
                                routes[ri] = src_new
                                routes[rj] = cand
                                moved = True
                                break
                    if moved:
                        break
                if moved:
                    improved = True
                    break
            if improved:
                break
    return [r for r in routes if r]


def _insert_cheapest(inst, routes, removed):
    """Put each removed stop back at its cheapest feasible position (opening a new route if none fits)."""
    d = inst.dist
    for c in removed:
        best = None
        for ri, r in enumerate(routes):
            base = _cost(inst, r)
            for k in range(len(r) + 1):
                cand = r[:k] + [c] + r[k:]
                delta = _cost(inst, cand) - base
                if (best is None or delta < best[0]) and _route_ok(inst, cand):
                    best = (delta, ri, cand)
        if best is None:
            routes.append([c])
        else:
            routes[best[1]] = best[2]
    return [r for r in routes if r]


def _ruin_recreate(inst, routes, deadline, seed=1):
    import random
    rng = random.Random(seed)
    best = routes
    best_cost = _total(inst, best)
    while time.perf_counter() < deadline:
        cur = [r[:] for r in best]
        k = rng.randint(4, 10)
        removed = []
        for _ in range(k):
            ri = rng.randrange(len(cur))
            if not cur[ri]:
                continue
            c = cur[ri].pop(rng.randrange(len(cur[ri])))
            removed.append(c)
        cur = [r for r in cur if r]
        cur = _insert_cheapest(inst, cur, removed)
        cost = _total(inst, cur)
        if cost < best_cost and all(_route_ok(inst, r) for r in cur):
            best, best_cost = cur, cost
    return best


def solve(inst, time_limit):
    deadline = time.perf_counter() + min(time_limit, 2.0) * 0.8
    starts = [_construct(inst)] + [_savings(inst, lam) for lam in (1.0, 0.8, 1.2, 1.4, 0.6, 1.6)]
    starts.sort(key=lambda rs: _total(inst, rs))
    best = starts[0]
    for st in starts[:2]:
        if time.perf_counter() >= deadline:
            break
        routes = _improve(inst, st, deadline)
        if _total(inst, routes) < _total(inst, best):
            best = routes
    best = _ruin_recreate(inst, best, deadline)
    return best


def _total(inst, routes):
    return sum(_cost(inst, r) for r in routes)
