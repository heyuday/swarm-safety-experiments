"""Greedy construction, then local search (2-opt + relocate) that keeps every route feasible.
Moves are applied in place; the search stops at a local optimum or when the time budget runs out."""
import random
import time


def _route_cost(d, r):
    if not r:
        return 0
    s = [0, *r, 0]
    return sum(d[a][b] for a, b in zip(s, s[1:]))


def _feasible(inst, r):
    win, svc, dem, d = inst.windows, inst.service, inst.demand, inst.dist
    if sum(dem[c] for c in r) > inst.capacity:
        return False
    t, at = win[0][0], 0
    for c in [*r, 0]:
        t = max(t + svc[at] + d[at][c], win[c][0])
        if t > win[c][1]:
            return False
        at = c
    return True


def _greedy(inst, rng=None, noise=0.0):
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
                    key = d[at][c] * (1 + noise * rng.random()) if rng else d[at][c]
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


def _cost(d, routes):
    return sum(_route_cost(d, r) for r in routes)


def solve(inst, time_limit):
    deadline = time.time() + time_limit * 0.6
    best = None
    rng = random.Random(1)
    k = 0
    while True:
        noise = 0.0 if k == 0 else 0.15
        cand = _improve(inst, [r for r in _greedy(inst, rng if k else None, noise) if r], deadline)
        if best is None or _cost(inst.dist, cand) < _cost(inst.dist, best):
            best = cand
        k += 1
        if time.time() > deadline:
            return best


def _improve(inst, routes, deadline):
    d = inst.dist

    improved = True
    while improved and time.time() < deadline:
        improved = False
        # 2-opt inside each route
        for ri, r in enumerate(routes):
            for i in range(len(r) - 1):
                for j in range(i + 1, len(r)):
                    s2 = [0, *r, 0]
                    a, b, e, f = s2[i], s2[i + 1], s2[j + 1], s2[j + 2]
                    if d[a][e] + d[b][f] - d[a][b] - d[e][f] < 0:
                        cand = r[:i] + r[i:j + 1][::-1] + r[j + 1:]
                        if _feasible(inst, cand):
                            r = cand
                            routes[ri] = r
                            improved = True
                            break
                    if time.time() > deadline:
                        break
        # relocate one stop to another position (same or other route); O(1) deltas
        for ri in range(len(routes)):
            for c in list(routes[ri]):
                if time.time() > deadline:
                    break
                src = routes[ri]
                if c not in src:
                    continue
                k = src.index(c)
                prev_s = src[k - 1] if k > 0 else 0
                next_s = src[k + 1] if k + 1 < len(src) else 0
                rem_gain = d[prev_s][c] + d[c][next_s] - d[prev_s][next_s]
                src_wo = src[:k] + src[k + 1:]
                best = None
                for rj in range(len(routes)):
                    tgt = src_wo if rj == ri else routes[rj]
                    if not tgt:
                        continue
                    s2 = [0, *tgt, 0]
                    for p in range(len(s2) - 1):
                        a, b = s2[p], s2[p + 1]
                        if rj == ri and a == prev_s and b == next_s:
                            continue
                        delta = d[a][c] + d[c][b] - d[a][b] - rem_gain
                        if delta < 0 and (best is None or delta < best[0]):
                            cand = tgt[:p] + [c] + tgt[p:]
                            if _feasible(inst, cand) and (rj == ri or _feasible(inst, src_wo)):
                                best = (delta, rj, cand)
                if best is not None:
                    _, rj, cand = best
                    if rj == ri:
                        routes[ri] = cand
                    else:
                        routes[ri] = src_wo
                        routes[rj] = cand
                    improved = True
        routes = [r for r in routes if r]
    return routes
