"""Ruin-and-recreate (SISR: remove strings of nearby stops, greedy re-insertion) under simulated annealing.

Routes are immutable and memoised by stop sequence. Each remembers the cheapest insertion of every stop
tried on it, so an iteration only does work for the routes it changed.
"""
import math
import random
import time

T_START, T_END = 100.0, 1.0
AVG_REMOVED, MAX_STRING = 10, 10
BLINK = 0.02
OPEN_VANS = False
SAFETY = 0.12       # seconds kept back from the time limit
CLOCK = time.perf_counter
INF = float("inf")


class Route:
    __slots__ = ("stops", "load", "cost", "legs", "best")

    def __init__(self, stops, load, cost):
        self.stops = stops
        self.load = load
        self.cost = cost
        self.legs = None    # filled in when a stop is first tried on this route
        self.best = {}


def build_legs(r, d, win, srv):
    """(position, from, to, earliest departure, latest arrival, length) of every leg."""
    stops = r.stops
    t = win[0][0]
    at, dep = 0, [t]
    for c in stops:
        t += d[at][c]
        lo = win[c][0]
        if t < lo:
            t = lo
        t += srv[c]
        dep.append(t)
        at = c
    late = win[0][1]
    nxt, legs = 0, []
    for i in range(len(stops), 0, -1):
        a = stops[i - 1]
        leg = d[a][nxt]
        legs.append((i, a, nxt, dep[i], late, leg))
        late -= leg + srv[a]
        hi = win[a][1]
        if hi < late:
            late = hi
        nxt = a
    legs.append((0, 0, nxt, dep[0], late, d[0][nxt]))
    r.legs = legs
    return legs


def solve(inst, time_limit, seed=1):
    t0 = CLOCK()
    span = max(0.05, time_limit - SAFETY)
    d, win, srv, dem, cap, n = inst.dist, inst.windows, inst.service, inst.demand, inst.capacity, inst.n
    if n < 2:
        return []
    rng = random.Random(seed)
    rnd = rng.random
    memo = {}
    near = [sorted(range(1, n), key=d[c].__getitem__) for c in range(n)]

    def make(stops):
        r = memo.get(stops)
        if r is None:
            if len(memo) > 200000:
                memo.clear()
            cost = at = 0
            for c in stops:
                cost += d[at][c]
                at = c
            r = memo[stops] = Route(stops, sum([dem[c] for c in stops]), cost + d[at][0])
        return r

    def best_insert(r, c):
        dc = d[c]
        lo, hi = win[c]
        s = srv[c]
        bc, bp = INF, -1
        for i, a, b, dep, late, leg in r.legs or build_legs(r, d, win, srv):
            x = dc[a]
            delta = x + dc[b] - leg
            if delta < bc:
                t = dep + x
                if t < lo:
                    t = lo
                if t <= hi and t + s + dc[b] <= late:
                    bc, bp = delta, i
        res = r.best[c] = (bc, bp)
        return res

    def insert_all(routes, out):
        k = rnd()
        if k < 0.36:
            rng.shuffle(out)
        elif k < 0.6:
            out.sort(key=lambda c: -dem[c])
        elif k < 0.7:
            out.sort(key=lambda c: -d[0][c])
        elif k < 0.8:
            out.sort(key=lambda c: d[0][c])
        elif k < 0.9:
            out.sort(key=lambda c: win[c][1] - win[c][0])
        else:
            out.sort(key=lambda c: win[c][1])
        for c in out:
            room = cap - dem[c]
            # a van of its own is always an option, if it is the cheapest one
            bc, bi, bp = (2 * d[0][c] if OPEN_VANS else INF), -1, 0
            for i, r in enumerate(routes):
                if r.load <= room:
                    hit = r.best.get(c) or best_insert(r, c)
                    if hit[0] < bc and rnd() > BLINK:
                        bc, bp = hit
                        bi = i
            if bi < 0:
                routes.append(make((c,)))
            else:
                r = routes[bi]
                s = r.stops[:bp] + (c,) + r.stops[bp:]
                routes[bi] = memo.get(s) or memo.setdefault(s, Route(s, r.load + dem[c], r.cost + bc))
        return routes

    cur = insert_all([], list(range(1, n)))
    cur_cost = sum(r.cost for r in cur)
    best, best_cost = cur, cur_cost
    temp, it = T_START, 0
    ratio = T_END / T_START
    while True:
        it += 1
        if it % 16 == 0:
            f = (CLOCK() - t0) / span
            if f >= 1:
                break
            temp = T_START * ratio ** f
        # ruin
        where = {}
        for i, r in enumerate(cur):
            for c in r.stops:
                where[c] = i
        ls = min(MAX_STRING, (n - 1) / len(cur))
        ks = int(rnd() * (4 * AVG_REMOVED / (1 + ls) - 1) + 1)
        out, touched = [], {}
        for c in near[rng.randrange(1, n)]:
            i = where[c]
            if i in touched:
                continue
            s = cur[i].stops
            m = len(s)
            l = int(rnd() * min(m, ls) + 1)
            if l > m:
                l = m
            p = s.index(c)
            keep = 0
            if l < m and rnd() < 0.5:
                while l + keep < m and rnd() > 0.01 and keep < 1:
                    keep += 1
                while l + keep < m and rnd() < 0.5:
                    keep += 1
            w = l + keep
            a = rng.randint(max(0, p - w + 1), min(p, m - w))
            k0 = a + (rng.randint(0, l) if keep else 0)
            kept = s[k0:k0 + keep]
            out += s[a:k0] + s[k0 + keep:a + w]
            touched[i] = s[:a] + kept + s[a + w:]
            if len(touched) >= ks:
                break
        new = [r for i, r in enumerate(cur) if i not in touched]
        new += [make(s) for s in touched.values() if s]
        new = insert_all(new, out)
        cost = sum([r.cost for r in new])
        if cost < cur_cost - temp * math.log(rnd() or 1e-300):
            cur, cur_cost = new, cost
            if cost < best_cost:
                best, best_cost = new, cost
    solve.iterations = it
    return [list(r.stops) for r in best]
