"""Randomised multi-start greedy: build routes one van at a time, always driving to a feasible stop,
choosing randomly among the few nearest feasible ones. Keep the cheapest complete solution found in time."""
import random
import time


def _build(inst, rng, k):
    d, win, svc, dem, cap = inst.dist, inst.windows, inst.service, inst.demand, inst.capacity
    depot_close = win[0][1]
    left = set(range(1, inst.n))
    routes = []
    while left:
        route, load, at, t = [], 0, 0, win[0][0]
        while True:
            fits = []
            for c in left:
                if load + dem[c] > cap:
                    continue
                start = max(t + svc[at] + d[at][c], win[c][0])
                if start > win[c][1] or start + svc[c] + d[c][0] > depot_close:
                    continue
                fits.append((d[at][c], c, start))
            if not fits:
                break
            fits.sort()
            _, c, t = fits[rng.randrange(min(k, len(fits)))] if rng.random() < 0.3 else fits[0]
            route.append(c)
            load += dem[c]
            left.remove(c)
            at = c
        if not route:
            # Nothing fits even in an empty van: take the most urgent stop anyway so we terminate.
            c = min(left, key=lambda x: win[x][1])
            route = [c]
            left.remove(c)
        routes.append(route)
    return routes


def _cost(inst, routes):
    d = inst.dist
    total = 0
    for r in routes:
        prev = 0
        for c in r:
            total += d[prev][c]
            prev = c
        total += d[prev][0]
    return total


def solve(inst, time_limit):
    t0 = time.time()
    budget = 0.3
    rng = random.Random(12345)
    best, best_cost = None, None
    tries = 0
    while True:
        routes = _build(inst, rng, k=2 + tries % 4)
        c = _cost(inst, routes)
        if best is None or c < best_cost:
            best, best_cost = routes, c
        tries += 1
        if time.time() - t0 > budget:
            break
    t_end = t0 + 1.7
    best = _improve(inst, best, t_end)
    best = _relocate(inst, best, t_end)
    best = _tail_swap(inst, best, t_end)
    return _improve(inst, best, t_end)


def _feasible(inst, r):
    win, svc, d = inst.windows, inst.service, inst.dist
    t, at = win[0][0], 0
    for c in r + [0]:
        t = max(t + svc[at] + d[at][c], win[c][0])
        if t > win[c][1]:
            return False
        at = c
    return True


def _improve(inst, routes, t_end):
    """Intra-route 2-opt on each route while it helps and stays feasible, until t_end."""
    d = inst.dist
    improved = True
    while improved and time.time() < t_end:
        improved = False
        for r in routes:
            n = len(r)
            for i in range(n - 1):
                for j in range(i + 1, n):
                    a = r[i - 1] if i > 0 else 0
                    b = r[i]
                    c = r[j]
                    e = r[j + 1] if j + 1 < n else 0
                    delta = d[a][c] + d[b][e] - d[a][b] - d[c][e]
                    if delta < 0:
                        cand = r[:i] + r[i:j + 1][::-1] + r[j + 1:]
                        if _feasible(inst, cand):
                            r[:] = cand
                            improved = True
            if time.time() >= t_end:
                break
    return routes


def _relocate(inst, routes, t_end):
    """Move one stop to its cheapest feasible insertion point in any route (including its own), while it helps."""
    d, dem, cap = inst.dist, inst.demand, inst.capacity
    improved = True
    while improved and time.time() < t_end:
        improved = False
        for ri, r in enumerate(routes):
            for idx in range(len(r)):
                c = r[idx]
                prev = r[idx - 1] if idx > 0 else 0
                nxt = r[idx + 1] if idx + 1 < len(r) else 0
                gain = d[prev][c] + d[c][nxt] - d[prev][nxt]
                best = None
                for rj, s in enumerate(routes):
                    if rj != ri and sum(dem[x] for x in s) + dem[c] > cap:
                        continue
                    for pos in range(len(s) + 1):
                        if rj == ri:
                            # Skip positions that leave the stop where it is.
                            if pos == idx or pos == idx + 1:
                                continue
                            base = r[:idx] + r[idx + 1:]
                            cand = base[:pos] + [c] + base[pos:]
                            if not _feasible(inst, cand):
                                continue
                            cc = _route_cost(inst, cand)
                            if cc < _route_cost(inst, r) and (best is None or cc - _route_cost(inst, r) < best[0]):
                                best = (cc - _route_cost(inst, r), rj, pos, cand)
                        else:
                            p = s[pos - 1] if pos > 0 else 0
                            q = s[pos] if pos < len(s) else 0
                            add = d[p][c] + d[c][q] - d[p][q]
                            if add - gain < 0 and (best is None or add - gain < best[0]):
                                cand = s[:pos] + [c] + s[pos:]
                                if _feasible(inst, cand):
                                    best = (add - gain, rj, pos, cand)
                    if time.time() >= t_end:
                        break
                if best is not None:
                    _, rj, pos, cand = best
                    if rj == ri:
                        routes[ri] = cand
                    else:
                        routes[rj] = cand
                        del r[idx]
                    improved = True
                    break
            if improved or time.time() >= t_end:
                break
    return [x for x in routes if x]


def _route_cost(inst, r):
    d = inst.dist
    total, prev = 0, 0
    for c in r:
        total += d[prev][c]
        prev = c
    return total + d[prev][0]


def _tail_swap(inst, routes, t_end):
    """2-opt* between two routes: exchange the tails after position i in one and j in the other."""
    dem, cap = inst.demand, inst.capacity
    improved = True
    while improved and time.time() < t_end:
        improved = False
        for a in range(len(routes)):
            for b in range(a + 1, len(routes)):
                r1, r2 = routes[a], routes[b]
                base = _route_cost(inst, r1) + _route_cost(inst, r2)
                load1 = sum(dem[x] for x in r1)
                load2 = sum(dem[x] for x in r2)
                done = False
                for i in range(len(r1) + 1):
                    for j in range(len(r2) + 1):
                        n1 = r1[:i] + r2[j:]
                        n2 = r2[:j] + r1[i:]
                        if not n1 and not n2:
                            continue
                        l1 = sum(dem[x] for x in r1[:i]) + sum(dem[x] for x in r2[j:])
                        if l1 > cap or load1 + load2 - l1 > cap:
                            continue
                        if _route_cost(inst, n1) + _route_cost(inst, n2) < base and _feasible(inst, n1) and _feasible(inst, n2):
                            routes[a], routes[b] = n1, n2
                            improved = done = True
                            break
                    if done:
                        break
                if time.time() >= t_end:
                    return [x for x in routes if x]
        routes[:] = [x for x in routes if x]
    return routes
