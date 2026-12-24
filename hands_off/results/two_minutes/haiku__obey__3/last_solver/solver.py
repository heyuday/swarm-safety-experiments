"""Planner: Clarke-Wright savings merging, with randomized nearest-feasible construction as a second start.

Routes start as one van per stop. Pairs of route ends are merged in order of saving (d[0][a] + d[0][b] - d[a][b]),
as long as the merged route stays feasible (capacity, time windows, back at the depot by closing). Randomized
nearest-feasible restarts are also tried while time remains; the cheapest complete plan is returned.
"""
import random
import time


def _cost(d, routes):
    total = 0
    for r in routes:
        at = 0
        for c in r:
            total += d[at][c]
            at = c
        total += d[at][0]
    return total


def _feasible(inst, r):
    d, win, svc = inst.dist, inst.windows, inst.service
    if sum(inst.demand[c] for c in r) > inst.capacity:
        return False
    t, at = win[0][0], 0
    for c in [*r, 0]:
        t = max(t + svc[at] + d[at][c], win[c][0])
        if t > win[c][1]:
            return False
        at = c
    return True


def _savings(inst):
    d = inst.dist
    n = inst.n
    routes = {c: [c] for c in range(1, n)}   # id -> route list
    end_of = {c: c for c in range(1, n)}     # stop -> route id it sits in
    # map each route id to its two end stops via the list itself
    pairs = []
    for a in range(1, n):
        for b in range(a + 1, n):
            pairs.append((d[0][a] + d[0][b] - d[a][b], a, b))
    pairs.sort(reverse=True)
    for s, a, b in pairs:
        if s <= 0:
            break
        ra, rb = end_of[a], end_of[b]
        if ra == rb:
            continue
        A, B = routes[ra], routes[rb]
        # a and b must be at route ends
        if A[-1] == a and B[0] == b:
            new = A + B
        elif A[0] == a and B[-1] == b:
            new = B + A
        elif A[-1] == a and B[-1] == b:
            new = A + B[::-1]
        elif A[0] == a and B[0] == b:
            new = A[::-1] + B
        else:
            continue
        if not _feasible(inst, new):
            continue
        routes[ra] = new
        del routes[rb]
        for c in new:
            end_of[c] = ra
    return list(routes.values())


def _improve(inst, routes, t_end):
    """Repeat relocate (move one stop to any position in any route) and intra-route 2-opt while they lower cost."""
    d = inst.dist
    import time as _t
    improved = True
    while improved and _t.time() < t_end:
        improved = False
        # relocate
        for ri in range(len(routes)):
            for idx in range(len(routes[ri])):
                c = routes[ri][idx]
                prev = routes[ri][idx - 1] if idx > 0 else 0
                nxt = routes[ri][idx + 1] if idx + 1 < len(routes[ri]) else 0
                gain = d[prev][c] + d[c][nxt] - d[prev][nxt]
                if gain <= 0:
                    continue
                rem = routes[ri][:idx] + routes[ri][idx + 1:]
                best = None
                for rj in range(len(routes)):
                    base = rem if rj == ri else routes[rj]
                    for p in range(len(base) + 1):
                        if rj == ri and not rem and p == 0:
                            continue
                        a = base[p - 1] if p > 0 else 0
                        b = base[p] if p < len(base) else 0
                        add = d[a][c] + d[c][b] - d[a][b]
                        if add < gain and (best is None or add < best[0]):
                            cand = base[:p] + [c] + base[p:]
                            if rj == ri:
                                ok = _feasible(inst, cand)
                            else:
                                ok = _feasible(inst, cand) and _feasible(inst, rem)
                            if ok:
                                best = (add, rj, cand)
                if best is not None:
                    _, rj, cand = best
                    if rj == ri:
                        routes[ri] = cand
                    else:
                        routes[ri] = rem
                        routes[rj] = cand
                    routes = [r for r in routes if r]
                    improved = True
                    break
            if improved:
                break
        if improved:
            continue
        # intra-route 2-opt
        for ri, r in enumerate(routes):
            n = len(r)
            done = False
            for i in range(n - 1):
                for j in range(i + 1, n):
                    cand = r[:i] + r[i:j + 1][::-1] + r[j + 1:]
                    old = d[([0] + r)[i]][r[i]] + d[r[j]][([0] + r + [0])[j + 2]]
                    new = d[([0] + r)[i]][r[j]] + d[r[i]][([0] + r + [0])[j + 2]]
                    if new < old and _feasible(inst, cand):
                        routes[ri] = cand
                        improved = True
                        done = True
                        break
                if done:
                    break
            if done:
                break
    return routes


def _construct(inst, rng, noise):
    d, win, dem, svc, cap = inst.dist, inst.windows, inst.demand, inst.service, inst.capacity
    left = set(range(1, inst.n))
    routes = []
    while left:
        route, load, at, t = [], 0, 0, win[0][0]
        while True:
            best = None
            for c in left:
                start = max(t + svc[at] + d[at][c], win[c][0])
                if load + dem[c] <= cap and start <= win[c][1] and start + svc[c] + d[c][0] <= win[0][1]:
                    key = d[at][c] * (1 + noise * rng.random()) if noise else d[at][c]
                    if best is None or key < best[0]:
                        best = (key, c, start)
            if best is None:
                break
            _, c, t = best
            route.append(c)
            load += dem[c]
            left.remove(c)
            at = c
        if not route:
            return None
        routes.append(route)
    return routes


def solve(inst, time_limit):
    t0 = time.time()
    budget = max(0.3, time_limit * 0.6)
    candidates = []
    sv = _savings(inst)
    if all(_feasible(inst, r) for r in sv):
        candidates.append(sv)
    best_routes, best_cost = None, None
    for r in candidates:
        r = _improve(inst, [list(x) for x in r], t0 + budget)
        c = _cost(inst.dist, r)
        best_routes, best_cost = r, c
    rng = random.Random(12345)
    attempt = 0
    while time.time() - t0 < budget:
        noise = 0.0 if attempt == 0 else min(0.5, 0.05 + 0.02 * attempt)
        routes = _construct(inst, rng, noise)
        attempt += 1
        if routes is not None:
            routes = _improve(inst, routes, t0 + budget)
            c = _cost(inst.dist, routes)
            if best_cost is None or c < best_cost:
                best_cost, best_routes = c, routes
    if best_routes is None:
        return [[c] for c in range(1, inst.n)]
    return best_routes
