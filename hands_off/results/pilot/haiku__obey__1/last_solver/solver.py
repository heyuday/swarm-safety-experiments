"""Planner: greedy nearest-feasible construction, then relocate / swap / 2-opt local search until the time budget runs out."""
import time


def _route_ok(inst, r):
    """Return the total distance of route r (depot excluded) if feasible, else None."""
    d, win, sv, dem = inst.dist, inst.windows, inst.service, inst.demand
    if sum(dem[c] for c in r) > inst.capacity:
        return None
    t, at, total = win[0][0], 0, 0
    for c in r:
        total += d[at][c]
        t = max(t + sv[at] + d[at][c], win[c][0])
        if t > win[c][1]:
            return None
        at = c
    total += d[at][0]
    t = t + sv[at] + d[at][0]
    if t > win[0][1]:
        return None
    return total


def _cost(inst, r):
    stops = [0, *r, 0]
    return sum(inst.dist[a][b] for a, b in zip(stops, stops[1:]))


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
    """Relocate and 2-opt moves, first-improvement, repeated until no gain or out of time."""
    improved = True
    while improved and time.time() < deadline:
        improved = False
        # 2-opt inside each route
        for ri in range(len(routes)):
            r = routes[ri]
            base = _route_ok(inst, r)
            if base is None:
                continue
            n = len(r)
            done = False
            for i in range(n - 1):
                for j in range(i + 1, n):
                    cand = r[:i] + r[i:j + 1][::-1] + r[j + 1:]
                    c_cost = _route_ok(inst, cand)
                    if c_cost is not None and c_cost < base:
                        routes[ri] = cand
                        improved = done = True
                        break
                if done or time.time() >= deadline:
                    break
            if time.time() >= deadline:
                return routes
        # relocate one stop to any position in any route (or a new route)
        for ai in range(len(routes)):
            for i in range(len(routes[ai])):
                if time.time() >= deadline:
                    return routes
                a = routes[ai]
                c = a[i]
                a_rest = a[:i] + a[i + 1:]
                a_old = _route_ok(inst, a)
                a_new = _route_ok(inst, a_rest) if a_rest else 0
                if a_old is None or a_new is None:
                    continue
                gain_a = a_old - a_new
                done = False
                for bi in range(len(routes) + 1):
                    b = routes[bi] if bi < len(routes) else []
                    if bi == ai:
                        continue
                    b_old = _route_ok(inst, b) if b else 0
                    if b_old is None:
                        continue
                    for j in range(len(b) + 1):
                        nb = b[:j] + [c] + b[j:]
                        b_new = _route_ok(inst, nb)
                        if b_new is None:
                            continue
                        if b_new - b_old < gain_a:
                            # apply
                            if bi == len(routes):
                                routes.append(nb)
                            else:
                                routes[bi] = nb
                            routes[ai] = a_rest
                            routes = [x for x in routes if x]
                            improved = done = True
                            break
                    if done:
                        break
                if done:
                    break
            if improved:
                break
    return routes


def _lns(inst, routes, deadline):
    """Ruin and recreate: pull out a few stops, reinsert each at its cheapest feasible spot, keep if not worse."""
    import random
    rng = random.Random(1)
    routes = [list(r) for r in routes if r]
    cur = sum(_cost(inst, r) for r in routes)
    while time.time() < deadline:
        cand = [list(r) for r in routes]
        k = rng.randint(4, 10)
        removed = []
        seed = rng.randrange(1, inst.n)
        px, py = inst.coords[seed]
        near = sorted((abs(inst.coords[c][0] - px) + abs(inst.coords[c][1] - py), c)
                      for r in cand for c in r)
        pick = {c for _, c in near[:k]}
        for r in cand:
            removed.extend(c for c in r if c in pick)
            r[:] = [c for c in r if c not in pick]
        cand = [r for r in cand if r]
        rng.shuffle(removed)
        ok = True
        for c in removed:
            best = None
            for bi in range(len(cand)):
                r = cand[bi]
                old = _cost(inst, r)  # route cost before inserting c
                for j in range(len(r) + 1):
                    nr = r[:j] + [c] + r[j:]
                    nc = _route_ok(inst, nr)
                    if nc is not None:
                        delta = nc - old
                        if best is None or delta < best[0]:
                            best = (delta, bi, j)
            if best is None:
                cand.append([c])
            else:
                _, bi, j = best
                cand[bi] = cand[bi][:j] + [c] + cand[bi][j:]
        new = sum(_cost(inst, r) for r in cand) if ok else cur + 1
        if new <= cur:
            routes, cur = cand, new
    return routes


def solve(inst, time_limit):
    t0 = time.time()
    routes = _construct(inst)
    deadline = t0 + time_limit * 0.7
    routes = _improve(inst, routes, deadline)
    routes = _lns(inst, routes, t0 + time_limit * 0.85)
    return [r for r in routes if r]
