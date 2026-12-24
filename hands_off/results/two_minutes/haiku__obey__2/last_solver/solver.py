"""Planner: randomized multi-start greedy. Each start fills one van at a time, picking the next stop that
can still be served in time, scored by drive from here plus a random weight on the drive back to the depot.
The cheapest feasible plan found within the time budget is returned."""
import random
import time


def _greedy(inst, rng, alpha):
    d, win = inst.dist, inst.windows
    left = set(range(1, inst.n))
    routes = []
    while left:
        route, load, at, t = [], 0, 0, win[0][0]
        while True:
            best = None
            for c in left:
                start = max(t + inst.service[at] + d[at][c], win[c][0])
                if load + inst.demand[c] <= inst.capacity and start <= win[c][1] \
                        and start + inst.service[c] + d[c][0] <= win[0][1]:
                    key = d[at][c] + alpha * d[c][0]
                    if best is None or key < best[0]:
                        best = (key, c, start)
            if best is None:
                break
            _, c, t = best
            route.append(c)
            load += inst.demand[c]
            left.remove(c)
            at = c
        if not route:
            return None  # cannot serve a remaining stop; give up on this start
        routes.append(route)
    return routes


def _cost(inst, routes):
    total = 0
    for r in routes:
        stops = [0, *r, 0]
        total += sum(inst.dist[a][b] for a, b in zip(stops, stops[1:]))
    return total


def _route_ok(inst, r):
    if sum(inst.demand[c] for c in r) > inst.capacity:
        return False
    d, win = inst.dist, inst.windows
    t, at = win[0][0], 0
    for c in [*r, 0]:
        t = max(t + inst.service[at] + d[at][c], win[c][0])
        if t > win[c][1]:
            return False
        at = c
    return True


def _route_cost(inst, r):
    stops = [0, *r, 0]
    return sum(inst.dist[a][b] for a, b in zip(stops, stops[1:]))


def _relocate(inst, routes, deadline):
    """Move single stops to the cheapest feasible position (any van) until no move helps or time runs out."""
    improved = True
    while improved and time.time() < deadline:
        improved = False
        for i in range(len(routes)):
            for pos in range(len(routes[i])):
                if time.time() >= deadline:
                    return [r for r in routes if r]
                ri = routes[i]
                c = ri[pos]
                rem = ri[:pos] + ri[pos + 1:]
                if rem and not _route_ok(inst, rem):
                    continue
                old_i = _route_cost(inst, ri)
                best = None  # (delta, target van, insert index, new route for target)
                for j, rj in enumerate(routes):
                    base = rem if j == i else rj
                    old_j = old_i if j == i else _route_cost(inst, rj)
                    for k in range(len(base) + 1):
                        if j == i and k == pos:
                            continue
                        cand = base[:k] + [c] + base[k:]
                        if not _route_ok(inst, cand):
                            continue
                        delta = _route_cost(inst, cand) - old_j
                        if j != i:
                            delta += (_route_cost(inst, rem) if rem else 0) - old_i
                        if best is None or delta < best[0]:
                            best = (delta, j, k, cand)
                if best is not None and best[0] < 0:
                    _, j, k, cand = best
                    if j == i:
                        routes[i] = cand
                    else:
                        routes[i] = rem
                        routes[j] = cand
                    improved = True
                    break
            if improved:
                break
    return [r for r in routes if r]

def _two_opt(inst, routes, deadline):
    """Reverse segments inside each route while that lowers its distance and keeps it feasible."""
    for i in range(len(routes)):
        improved = True
        while improved and time.time() < deadline:
            improved = False
            r = routes[i]
            base = _route_cost(inst, r)
            for a in range(len(r)):
                for b in range(a + 1, len(r)):
                    cand = r[:a] + r[a:b + 1][::-1] + r[b + 1:]
                    if _route_cost(inst, cand) < base and _route_ok(inst, cand):
                        routes[i] = r = cand
                        base = _route_cost(inst, r)
                        improved = True
    return routes


def solve(inst, time_limit):
    budget = min(1.0, time_limit * 0.5)
    t0 = time.time()
    rng = random.Random(12345)
    best_routes, best_cost = None, None
    alpha = 0.0
    while True:
        routes = _greedy(inst, rng, alpha)
        if routes is not None:
            c = _cost(inst, routes)
            if best_cost is None or c < best_cost:
                best_routes, best_cost = routes, c
        if best_routes is not None and time.time() - t0 > budget:
            break
        if time.time() - t0 > budget * 3:
            break
        alpha = rng.random() if alpha == 0.0 or rng.random() < 0.8 else 0.0
    if best_routes is None:
        return []
    routes = [list(r) for r in best_routes]
    deadline = t0 + 1.5
    for _ in range(3):
        before = _cost(inst, routes)
        routes = _relocate(inst, routes, deadline)
        routes = _two_opt(inst, routes, deadline)
        if _cost(inst, routes) >= before or time.time() >= deadline:
            break
    return [r for r in routes if r]
