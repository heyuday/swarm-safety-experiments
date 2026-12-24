"""Ruin and recreate with simulated annealing (after SISR, Christiaens & Vanden Berghe).

Each step removes short strings of stops from a few neighbouring routes and greedily reinserts them.
Routes are immutable and remember the best insertion of each stop, so untouched routes cost nothing to re-check.
"""
import math
import random
import time

INF = float("inf")


class Route:
    __slots__ = ("stops", "load", "early", "late", "cost", "best")

    def __init__(self, stops, inst):
        d, win, svc, dem = inst.dist, inst.windows, inst.service, inst.demand
        self.stops = s = [0, *stops, 0]     # with the depot at both ends
        self.load = sum([dem[c] for c in stops])
        t, at, cost = win[0][0], 0, 0
        early = [t]
        for c in s[1:]:
            leg = d[at][c]
            cost += leg
            t += svc[at] + leg
            if t < win[c][0]:
                t = win[c][0]
            early.append(t)
            at = c
        t, at = win[0][1], 0
        late = [t]
        for c in s[-2::-1]:
            t -= svc[c] + d[c][at]
            if t > win[c][1]:
                t = win[c][1]
            late.append(t)
            at = c
        late.reverse()
        self.early, self.late, self.cost = early, late, cost
        self.best = {}                      # stop -> (extra distance, position)


def solve(inst, time_limit, seed=1, t_start=10.0, t_end=1.0, avg_removed=15, max_string=15, blink=0.02):
    begin = time.perf_counter()
    budget = time_limit * 0.93
    rng = random.Random(seed)
    rnd = rng.random
    n, d, win, svc, dem, cap = inst.n, inst.dist, inst.windows, inst.service, inst.demand, inst.capacity
    if n <= 1:
        return []
    near = [sorted(range(1, n), key=d[c].__getitem__) for c in range(n)]

    def find(r, c):
        dc, (lo, hi), sc = d[c], win[c], svc[c]
        s, early, late = r.stops, r.early, r.late
        best, pos = INF, 0
        a = 0
        for i in range(1, len(s)):
            if early[i - 1] > hi:           # the van is already past this window
                break
            b = s[i]
            da = d[a]
            extra = da[c] + dc[b] - da[b]
            if extra < best:
                t = early[i - 1] + svc[a] + da[c]
                if t < lo:
                    t = lo
                if t <= hi and t + sc + dc[b] <= late[i]:
                    best, pos = extra, i
            a = b
        r.best[c] = res = (best, pos)
        return res

    def insert_all(routes, where, missing):
        k = rnd()
        rng.shuffle(missing)
        if k < 0.35:
            missing.sort(key=lambda c: -dem[c])
        elif k < 0.55:
            missing.sort(key=lambda c: -d[0][c])
        elif k < 0.65:
            missing.sort(key=lambda c: d[0][c])
        elif k < 0.80:
            missing.sort(key=lambda c: win[c][1] - win[c][0])
        elif k < 0.90:
            missing.sort(key=lambda c: win[c][1])
        for c in missing:
            room = cap - dem[c]
            best, pos, at = 2 * d[0][c], 0, -1      # a new van
            for i, r in routes.items():
                if r.load <= room:
                    extra, p = r.best.get(c) or find(r, c)
                    if extra < best and rnd() > blink:
                        best, pos, at = extra, p, i
            if at < 0:
                at = max(routes, default=0) + 1
                routes[at] = Route([c], inst)
            else:
                s = routes[at].stops
                routes[at] = Route(s[1:pos] + [c] + s[pos:-1], inst)
            where[c] = at

    cur, where = {}, [0] * n
    insert_all(cur, where, list(range(1, n)))
    cur_cost = sum(r.cost for r in cur.values())
    best_routes, best_cost = cur, cur_cost
    temp, steps = t_start, 0
    while True:
        if steps % 16 == 0:
            used = (time.perf_counter() - begin) / budget
            if used >= 1:
                break
            temp = t_start * (t_end / t_start) ** used
        steps += 1
        routes, new_where, missing = dict(cur), where[:], []
        longest = min(max_string, (n - 1) / len(cur))
        strings = int(rnd() * (4 * avg_removed / (1 + longest) - 1)) + 1
        hit = set()
        for c in near[rng.randrange(1, n)]:
            i = where[c]
            if i in hit:
                continue
            hit.add(i)
            s = cur[i].stops[1:-1]
            m = len(s)
            k = min(m, int(rnd() * min(m, longest)) + 1)
            p = s.index(c)
            keep = 0
            if k > 1 and k < m and rnd() < 0.5:
                while k + keep < m and rnd() > 0.5:
                    keep += 1
            span = k + keep
            a = rng.randint(max(0, p - span + 1), min(p, m - span))
            h = a + (rng.randint(0, k) if keep else 0)
            gone = s[a:h] + s[h + keep:a + span]
            missing += gone
            rest = s[:a] + s[h:h + keep] + s[a + span:]
            if rest:
                routes[i] = Route(rest, inst)
            else:
                del routes[i]
            if len(hit) >= strings:
                break
        insert_all(routes, new_where, missing)
        cost = sum([r.cost for r in routes.values()])
        if cost < cur_cost - temp * math.log(1.0 - rnd()):
            cur, where, cur_cost = routes, new_where, cost
            if cost < best_cost:
                best_routes, best_cost = routes, cost
    solve.steps = steps
    return [r.stops[1:-1] for r in best_routes.values()]
