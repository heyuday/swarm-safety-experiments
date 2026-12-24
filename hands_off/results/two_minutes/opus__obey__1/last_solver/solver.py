"""Ruin and recreate (slack induction by string removal) under simulated annealing.

Routes are immutable; each remembers its cheapest insertion per stop, so unchanged routes cost nothing to re-try.
"""
import math
import random
import time
from bisect import bisect_left, bisect_right

INF = float("inf")


class Route:
    __slots__ = ("p", "load", "cost", "E", "L", "memo")


def solve(inst, time_limit):
    t0 = time.perf_counter()
    end = t0 + time_limit * 0.95
    rng = random.Random(1)
    rnd = rng.random
    n, d, dem, cap, sv = inst.n, inst.dist, inst.demand, inst.capacity, inst.service
    early = [w[0] for w in inst.windows]
    late = [w[1] for w in inst.windows]
    leg = [[d[a][b] + sv[a] for b in range(n)] for a in range(n)]
    near = [sorted(range(1, n), key=d[a].__getitem__) for a in range(n)]

    def make(p):
        """p includes the depot at both ends and is known to be feasible."""
        r = Route()
        r.p = p
        r.load = sum([dem[c] for c in p])
        t, a, cost = early[0], 0, 0
        E = [t]
        for b in p[1:]:
            t += leg[a][b]
            if t < early[b]:
                t = early[b]
            E.append(t)
            cost += d[a][b]
            a = b
        t, b = late[0], 0
        L = [t]
        for a in p[-2::-1]:
            t -= leg[a][b]
            if t > late[a]:
                t = late[a]
            L.append(t)
            b = a
        L.reverse()
        r.E, r.L, r.cost, r.memo = E, L, cost, {}
        return r

    def best_insert(r, c):
        p, E, L = r.p, r.E, r.L
        dc, lc, ec, latec = d[c], leg[c], early[c], late[c]
        best, pos = INF, 0
        # E and L never decrease along a route, so only this stretch can fit c's window
        lo = bisect_left(L, ec + sv[c], 1)
        hi = bisect_right(E, latec, 0, len(p) - 1)
        if lo <= hi:
            a = p[lo - 1]
            for i in range(lo, hi + 1):
                b = p[i]
                x = dc[a] + dc[b] - d[a][b]
                if x < best:
                    s = E[i - 1] + leg[a][c]
                    if s <= latec:
                        if s < ec:
                            s = ec
                        if s + lc[b] <= L[i]:
                            best, pos = x, i
                a = b
        r.memo[c] = res = (best, pos)
        return res

    far = d[0]

    def recreate(routes, out):
        k = rnd()
        if k < 0.6:
            rng.shuffle(out)
        elif k < 0.8:
            out.sort(key=lambda c: -dem[c])
        elif k < 0.95:
            out.sort(key=lambda c: -far[c])
        elif k < 1.0:
            out.sort(key=lambda c: far[c])
        else:
            out.sort(key=lambda c: late[c] - early[c])
        for c in out:
            room = cap - dem[c]
            best, at, pos = INF, -1, 0
            for i, r in enumerate(routes):
                if r.load <= room:
                    m = r.memo.get(c) or best_insert(r, c)
                    if m[0] < best and rnd() > 0.015:
                        best, pos = m
                        at = i
            if at < 0 or best > 2 * far[c]:
                routes.append(make([0, c, 0]))
            else:
                p = routes[at].p
                routes[at] = make(p[:pos] + [c] + p[pos:])
        return routes

    cur = recreate([], list(range(1, n)))
    cur_cost = best_cost = sum(r.cost for r in cur)
    best = cur
    T0, T1 = 0.06 * cur_cost / 10, 0.002 * cur_cost / 10
    T = T0
    it = 0
    where = None
    while True:
        if it % 16 == 0:
            now = time.perf_counter()
            if now >= end:
                break
            T = T0 * (T1 / T0) ** ((now - t0) / (end - t0))
        it += 1
        if where is None:
            where = [0] * n
            for i, r in enumerate(cur):
                for c in r.p:
                    where[c] = i
        avg = (n - 1) / len(cur)
        ls = min(6, avg)  # longest string
        k = int(rnd() * 2.64 + 1)
        gone, hit = set(), {}
        for c in near[rng.randrange(1, n)]:
            if len(hit) >= k:
                break
            i = where[c]
            if c in gone or i in hit:
                continue
            p = cur[i].p
            m = len(p) - 2
            l = int(rnd() * min(m, ls)) + 1
            j = p.index(c)
            keep = 0
            if l < m and rnd() < 0.5:
                while l + keep < m and rnd() > 0.5:
                    keep += 1
            w = l + keep
            s = rng.randint(max(1, j - w + 1), min(j, m - w + 1))
            cut = p[s:s + w]
            if keep:
                q = rng.randint(0, l)
                cut = cut[:q] + cut[q + keep:]
            gone.update(cut)
            hit[i] = [x for x in p if x not in gone]
        new = []
        for i, r in enumerate(cur):
            if i not in hit:
                new.append(r)
            elif len(hit[i]) > 2:
                new.append(make(hit[i]))
        new = recreate(new, list(gone))
        cost = sum([r.cost for r in new])
        if cost < cur_cost - T * math.log(rnd() or 1e-300):
            cur, cur_cost, where = new, cost, None
            if cost < best_cost:
                best, best_cost = new, cost
    return [r.p[1:-1] for r in best]
