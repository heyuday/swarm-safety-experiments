"""Ruin and recreate (SISR style: string removal, greedy insertion with blinks, annealing).

Routes are immutable objects that remember the cheapest insertion of every stop tried on them, so an
iteration only recomputes insertions for the few routes that changed. Routes seen before are reused, and a
rebuild is dropped as soon as it is too long to be accepted.
"""
import math
import random
import time

INF = float("inf")
TEMPS = (100.0, 4.0)   # annealing start and end
MAXLEN, AVG = 10, 10   # longest string cut from a route, average stops removed


class Route:
    __slots__ = ("stops", "load", "early", "late", "cost", "best")

    def __init__(self, stops, ctx):
        d, a, b, s, q, _ = ctx
        self.stops = stops
        self.load = sum([q[c] for c in stops])
        self.best = {}
        # early[i]: departure from path[i]; late[i]: latest start of service at path[i]
        t, at, cost = a[0], 0, 0
        early = [t]
        for c in stops:
            leg = d[at][c]
            cost += leg
            t += leg
            if t < a[c]:
                t = a[c]
            t += s[c]
            early.append(t)
            at = c
        self.cost = cost + d[at][0]
        t, at = b[0], 0
        late = [t]
        for c in reversed(stops):
            t -= d[c][at] + s[c]
            if t > b[c]:
                t = b[c]
            late.append(t)
            at = c
        late.reverse()
        self.early, self.late = early, late


def cheapest(route, c, ctx):
    """(extra distance, position) of the cheapest feasible insertion of c."""
    d, a, b, s, q, cap = ctx
    res = (INF, 0)
    if route.load + q[c] <= cap:
        dc, ac, bc, sc = d[c], a[c], b[c], s[c]
        best, pos, i, p, dp = INF, 0, 0, 0, 0
        early = route.early
        for n, lt in zip(route.stops + (0,), route.late):
            t = early[i] + dc[p]
            if t > bc:
                break
            extra = dc[p] + dc[n] - d[p][n]
            if extra < best:
                if t < ac:
                    t = ac
                if t + sc + dc[n] <= lt:
                    best, pos = extra, i
            i += 1
            p = n
        res = (best, pos)
    route.best[c] = res
    return res


def solve(inst, time_limit, seed=1, stats=None):
    t0 = time.perf_counter()
    end = t0 + time_limit * 0.95
    rng = random.Random(seed)
    rnd = rng.random
    n, d = inst.n, inst.dist
    a = [w[0] for w in inst.windows]
    b = [w[1] for w in inst.windows]
    q = inst.demand
    ctx = (d, a, b, inst.service, q, inst.capacity)
    near = [sorted(range(1, n), key=d[c].__getitem__) for c in range(n)]
    far = [-d[0][c] for c in range(n)]
    where = [None] * n

    seen = {}

    def make(stops):
        r = seen.get(stops)
        if r is None:
            if len(seen) > 200000:
                seen.clear()
            r = seen[stops] = Route(stops, ctx)
        return r

    def recreate(routes, missing, cost, limit):
        """Insert the missing stops; the new total, or None once it reaches the limit."""
        k = rnd()
        if k < 0.36:
            rng.shuffle(missing)
        elif k < 0.6:
            missing.sort(key=lambda c: -q[c])
        elif k < 0.72:
            missing.sort(key=far.__getitem__)
        elif k < 0.78:
            missing.sort(key=lambda c: -far[c])
        elif k < 0.88:
            missing.sort(key=lambda c: b[c] - a[c])
        else:
            missing.sort(key=a.__getitem__)
        for c in missing:
            best, br, pos = INF, None, 0
            for r in routes:
                v = r.best.get(c) or cheapest(r, c, ctx)
                if v[0] < best and rnd() > 0.015:
                    best, pos = v
                    br = r
            if br is None:
                r = make((c,))
                routes.append(r)
                cost += r.cost
            else:
                st = br.stops
                routes[routes.index(br)] = make(st[:pos] + (c,) + st[pos:])
                cost += best
            if cost >= limit:
                return None
        return cost

    cur = []
    cur_cost = recreate(cur, list(range(1, n)), 0, INF)
    best, best_cost = cur, cur_cost
    for r in cur:
        for c in r.stops:
            where[c] = r
    T0, T1 = TEMPS
    T, it = T0, 0
    while True:
        if it % 16 == 0:
            now = time.perf_counter()
            if now >= end:
                break
            T = T0 * (T1 / T0) ** ((now - t0) / (end - t0))
        it += 1
        # ruin: cut strings out of neighbouring routes
        maxlen = min(MAXLEN, (n - 1) / len(cur))
        kmax = 4 * AVG / (1 + maxlen) - 1
        k = int(rnd() * kmax + 1)
        cut = {}
        missing = []
        for c in near[int(rnd() * (n - 1)) + 1]:
            r = where[c]
            if r in cut:
                continue
            st = r.stops
            m = len(st)
            L = int(rnd() * min(m, maxlen) + 1)
            keep = 0
            if L > 1 and L < m and rnd() < 0.5:
                keep = 1
                while L + keep < m and rnd() > 0.5:
                    keep += 1
            w = L + keep
            i = st.index(c)
            lo, hi = max(0, i - w + 1), min(i, m - w)
            x = lo + int(rnd() * (hi - lo + 1))
            if keep:
                y = x + int(rnd() * (L + 1))
                gone = st[x:y] + st[y + keep:x + w]
                left = st[:x] + st[y:y + keep] + st[x + w:]
            else:
                gone = st[x:x + w]
                left = st[:x] + st[x + w:]
            missing += gone
            cut[r] = left
            if len(cut) >= k:
                break
        new = [r for r in cur if r not in cut]
        for left in cut.values():
            if left:
                new.append(make(left))
        limit = cur_cost - T * math.log(rnd() or 1e-300)
        cost = recreate(new, missing, sum([r.cost for r in new]), limit)
        if cost is not None:
            cur, cur_cost = new, cost
            for r in new:
                for c in r.stops:
                    where[c] = r
            if cost < best_cost:
                best, best_cost = new, cost
    if stats is not None:
        stats["iterations"] = it
    return [list(r.stops) for r in best]
