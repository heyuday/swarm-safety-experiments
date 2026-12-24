"""Nearest-stop construction, then time-bounded relocate and swap local search on distance."""
import time


def _feasible(inst, r):
    if sum(inst.demand[c] for c in r) > inst.capacity:
        return False
    d, win, sv = inst.dist, inst.windows, inst.service
    t, at = win[0][0], 0
    for c in r:
        t = max(t + sv[at] + d[at][c], win[c][0])
        if t > win[c][1]:
            return False
        at = c
    t = t + sv[at] + d[at][0]
    return t <= win[0][1]


def _rcost(d, r):
    if not r:
        return 0
    s = [0] + r + [0]
    return sum(d[a][b] for a, b in zip(s, s[1:]))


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


def solve(inst, time_limit):
    t_end = time.time() + time_limit * 0.8
    d = inst.dist
    routes = _construct(inst)
    improved = True
    while improved and time.time() < t_end:
        improved = False
        for i in range(len(routes)):
            p = 0
            while p < len(routes[i]):
                if time.time() > t_end:
                    return [r for r in routes if r]
                ri = routes[i]
                c = ri[p]
                rem = ri[:p] + ri[p + 1:]
                gain = _rcost(d, ri) - _rcost(d, rem)
                moved = False
                for j in range(len(routes)):
                    rj = rem if j == i else routes[j]
                    base = _rcost(d, rj)
                    for q in range(len(rj) + 1):
                        if j == i and q == p:
                            continue
                        nr = rj[:q] + [c] + rj[q:]
                        if _rcost(d, nr) - base < gain - 1e-9 and _feasible(inst, nr) \
                                and (j == i or _feasible(inst, rem)):
                            if j == i:
                                routes[i] = nr
                            else:
                                routes[i] = rem
                                routes[j] = nr
                            moved = True
                            break
                    if moved:
                        break
                if moved:
                    improved = True
                else:
                    p += 1
    return [r for r in routes if r]
