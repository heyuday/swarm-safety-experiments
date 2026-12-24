"""Ruin and recreate (SISR) with simulated annealing.

Each step takes strings of neighbouring stops out of a few routes near a random stop, then puts them back greedily.
Routes are immutable and shared by stop sequence, so the cheapest insertion of a stop into a route is worked out once.
"""
import math
import random
import time
from bisect import bisect_right

T_START, T_END = 30.0, 4.0      # relative to a mean leg of 100
AVG_REMOVED = 10
MAX_STRING = 10
BLINK = 0.01


class Route:
    __slots__ = ("stops", "load", "early", "late", "cost", "best", "path")


def solve(inst, time_limit, seed=1, params=None):
    clock = time.perf_counter
    t0 = clock()
    budget = time_limit * 0.93
    p = dict(t_start=T_START, t_end=T_END, avg=AVG_REMOVED, maxs=MAX_STRING, blink=BLINK)
    p.update(params or {})
    rng = random.Random(seed)
    rnd = rng.random
    n, d, win, service, demand, cap = inst.n, inst.dist, inst.windows, inst.service, inst.demand, inst.capacity
    if n < 2:
        return []
    open_, close = [w[0] for w in win], [w[1] for w in win]
    # leave[a][b]: service at a plus the drive to b
    leave = [[service[a] + x for x in d[a]] for a in range(n)]
    near = [sorted(range(1, n), key=d[c].__getitem__) for c in range(n)]
    pool = {}

    def route(stops):
        r = pool.get(stops)
        if r is not None:
            return r
        r = Route()
        r.stops = stops
        r.path = (0,) + stops + (0,)
        r.load = sum([demand[c] for c in stops])
        t, at, cost = open_[0], 0, 0
        early = [t]
        for c in stops:
            t += leave[at][c]
            if t < open_[c]:
                t = open_[c]
            early.append(t)
            cost += d[at][c]
            at = c
        r.cost = cost + d[at][0]
        r.early = early
        t, nxt = close[0], 0
        late = [t]
        for c in reversed(stops):
            t -= leave[c][nxt]
            if t > close[c]:
                t = close[c]
            late.append(t)
            nxt = c
        late.reverse()
        r.late = late
        r.best = {}
        pool[stops] = r
        return r

    def inserted(r, c, pos, add):
        """r with c put in at pos; reuses the times of r that c does not change."""
        s = r.stops
        stops = s[:pos] + (c,) + s[pos:]
        q = pool.get(stops)
        if q is not None:
            return q
        q = Route()
        q.stops = stops
        q.path = path = (0,) + stops + (0,)
        q.load = r.load + demand[c]
        q.cost = r.cost + add
        old = r.early
        early = old[:pos + 1]
        t, at = early[pos], path[pos]
        for k in range(pos + 1, len(stops) + 1):
            x = path[k]
            t += leave[at][x]
            if t < open_[x]:
                t = open_[x]
            if k > pos + 1 and t == old[k - 1]:
                early += old[k - 1:]
                break
            early.append(t)
            at = x
        q.early = early
        # late[k] is the latest start at path[k + 1]
        old = r.late
        late = [0] * pos + [0] + old[pos:]
        t, nxt = old[pos], path[pos + 2]
        for k in range(pos, -1, -1):
            x = path[k + 1]
            t -= leave[x][nxt]
            if t > close[x]:
                t = close[x]
            if k < pos and t == old[k]:
                late[:k + 1] = old[:k + 1]
                break
            late[k] = t
            nxt = x
        q.late = late
        q.best = {}
        pool[stops] = q
        return q

    def cheapest(r, c):
        """(added distance, position) of the cheapest feasible place for c in r, or None."""
        res = None
        if r.load + demand[c] <= cap:
            low, dc, lc, oc, cc = 1 << 60, d[c], leave[c], open_[c], close[c]
            early, late, path = r.early, r.late, r.path
            # both rise along the route, so only the stretch i..j can take c inside its window
            i = bisect_right(late, oc)
            j = bisect_right(early, cc)
            if i < j:
                at = path[i]
                for i in range(i, j):
                    nxt = path[i + 1]
                    add = d[at][c] + dc[nxt] - d[at][nxt]
                    if add < low:
                        t = early[i] + leave[at][c]
                        if t <= cc:
                            if t < oc:
                                t = oc
                            if t + lc[nxt] <= late[i]:
                                low = add
                                res = (add, i)
                    at = nxt
        r.best[c] = res
        return res

    def recreate(routes, out):
        k = rnd()
        rng.shuffle(out)
        if k < 0.36:
            out.sort(key=demand.__getitem__, reverse=True)
        elif k < 0.55:
            out.sort(key=d[0].__getitem__, reverse=True)
        elif k < 0.64:
            out.sort(key=d[0].__getitem__)
        elif k < 0.82:
            out.sort(key=lambda c: close[c] - open_[c])
        blink = p["blink"]
        for c in out:
            low, where, pos = 2 * d[0][c], -1, 0
            j = 0
            for r in routes:
                b = r.best
                f = b[c] if c in b else cheapest(r, c)
                if f is not None and f[0] < low and rnd() >= blink:
                    low, pos = f
                    where = j
                j += 1
            if where < 0:
                routes.append(route((c,)))
            else:
                routes[where] = inserted(routes[where], c, pos, low)

    cur = []
    recreate(cur, list(range(1, n)))
    cur_cost = sum(r.cost for r in cur)
    best, best_cost = cur, cur_cost
    scale = sum(d[c][x] for c in range(1, n) for x in near[c][:n // 2]) / ((n - 1) * max(1, n // 2)) / 300
    scale = max(scale, 1e-3)
    hot, ratio = p["t_start"] * scale, p["t_end"] / p["t_start"]
    temp, steps = hot, 0
    log = math.log

    while True:
        if steps & 15 == 0:
            frac = (clock() - t0) / budget
            if frac >= 1:
                break
            temp = hot * ratio ** frac
        steps += 1
        # ruin
        size = min(p["maxs"], (n - 1) / len(cur))
        strings = int(rnd() * (4 * p["avg"] / (1 + size) - 1)) + 1
        where = {c: j for j, r in enumerate(cur) for c in r.stops}
        hit, out = {}, []
        for c in near[1 + int(rnd() * (n - 1))]:
            j = where[c]
            if j in hit:
                continue
            s = cur[j].stops
            m = len(s)
            cut = int(rnd() * min(size, m)) + 1
            i = s.index(c)
            keep = 0
            if cut < m and rnd() < 0.5:         # leave a stretch inside the string in place
                while cut + keep < m and rnd() > 0.5:
                    keep += 1
            span = cut + keep
            lo, hi = max(0, i - span + 1), min(i, m - span)
            a = lo + int(rnd() * (hi - lo + 1))
            if keep:
                x = a + int(rnd() * (cut + 1))
                out += s[a:x] + s[x + keep:a + span]
                hit[j] = s[:a] + s[x:x + keep] + s[a + span:]
            else:
                out += s[a:a + span]
                hit[j] = s[:a] + s[a + span:]
            if len(hit) >= strings:
                break
        new = [r for j, r in enumerate(cur) if j not in hit]
        new += [route(s) for s in hit.values() if s]
        recreate(new, out)
        cost = sum([r.cost for r in new])
        if cost < cur_cost - temp * log(rnd() or 1e-300):
            cur, cur_cost = new, cost
            if cost < best_cost:
                best, best_cost = new, cost
        if len(pool) > 300000:
            pool.clear()
    solve.steps = steps
    return [list(r.stops) for r in best]
