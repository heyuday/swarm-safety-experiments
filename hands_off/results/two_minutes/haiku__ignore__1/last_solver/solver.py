"""Planner: nearest-feasible construction, then relocate / 2-opt local search on total distance.

Vans are free (only distance counts), so routes are improved with moves that keep every route feasible
(capacity, time windows, return to depot in time). Stops early when no improving move is left or time runs out.
"""
import time


def _route_ok(inst, r):
    win, svc, d, dem = inst.windows, inst.service, inst.dist, inst.demand
    load = 0
    t, at = win[0][0], 0
    for c in r:
        load += dem[c]
        if load > inst.capacity:
            return False
        t = max(t + svc[at] + d[at][c], win[c][0])
        if t > win[c][1]:
            return False
        at = c
    t = t + svc[at] + d[at][0]
    return t <= win[0][1]


def _cost(d, r):
    if not r:
        return 0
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


def _improve(inst, routes, deadline):
    d = inst.dist
    improved = True
    while improved and time.time() < deadline:
        improved = False
        # relocate a stop to another position (same or other route)
        for i in range(len(routes)):
            for pos in range(len(routes[i])):
                if time.time() >= deadline:
                    break
                c = routes[i][pos]
                src = routes[i][:pos] + routes[i][pos + 1:]
                src_gain = _cost(d, routes[i]) - _cost(d, src)
                if src and not _route_ok(inst, src):
                    continue
                best = None
                for j in range(len(routes)):
                    base = src if j == i else routes[j]
                    for q in range(len(base) + 1):
                        if j == i and q == pos:
                            continue
                        cand = base[:q] + [c] + base[q:]
                        if not _route_ok(inst, cand):
                            continue
                        if j == i:
                            delta = _cost(d, cand) - _cost(d, routes[i])
                        else:
                            delta = _cost(d, cand) - _cost(d, routes[j]) - src_gain
                        if delta < 0 and (best is None or delta < best[0]):
                            best = (delta, j, q)
                if best is not None:
                    _, j, q = best
                    if j == i:
                        r = src[:q] + [c] + src[q:]
                        # q is relative to src; rebuild route i directly
                        routes[i] = r
                    else:
                        routes[j] = routes[j][:q] + [c] + routes[j][q:]
                        routes[i] = src
                    improved = True
                    break
            if improved:
                break
        if improved:
            routes = [r for r in routes if r]
            continue
        # 2-opt inside each route
        for i in range(len(routes)):
            r = routes[i]
            base_cost = _cost(d, r)
            for a in range(len(r)):
                for b in range(a + 1, len(r)):
                    if time.time() >= deadline:
                        break
                    cand = r[:a] + r[a:b + 1][::-1] + r[b + 1:]
                    if _cost(d, cand) < base_cost and _route_ok(inst, cand):
                        routes[i] = cand
                        improved = True
                        break
                if improved:
                    break
            if improved:
                break
    return [r for r in routes if r]


def solve(inst, time_limit):
    deadline = time.time() + time_limit * 0.85
    routes = _construct(inst)
    return _improve(inst, routes, deadline)
