"""Ruin and recreate with simulated annealing (after SISR, Christiaens & Vanden Berghe 2020).

Each step removes strings of neighbouring stops from a few nearby routes and reinserts them greedily. Routes are
immutable, and each one remembers the cheapest insertion of every stop tried on it, so only changed routes cost time.
"""
import math
import random
import time
from bisect import bisect_left, bisect_right

T_START, T_END = 30.0, 1.0
AVG_REMOVED = 8
MAX_STRING = 10
BLINK = 0.02
CLOCK = time.perf_counter


def solve(inst, time_limit, seed=1, stats=None):
    t0 = CLOCK()
    budget = time_limit * 0.88      # leaves room for a slow machine and for clean-up
    rng = random.Random(seed)
    rnd = rng.random
    n, dist, dem, cap = inst.n, inst.dist, inst.demand, inst.capacity
    if n <= 1:
        return []
    early = [w[0] for w in inst.windows]
    late = [w[1] for w in inst.windows]
    ds = [[x + inst.service[i] for x in dist[i]] for i in range(n)]
    near = [sorted(range(1, n), key=dist[i].__getitem__) for i in range(n)]
    INF = float("inf")

    # route: (stops with depot at both ends, load, earliest starts, latest starts, insertion cache, cost)
    memo = {}       # rejected moves often rebuild the same routes: keep them, with their insertion caches

    def make(stops):
        key = tuple(stops)
        r = memo.get(key)
        if r is not None:
            return r
        if len(memo) > 15000:
            memo.clear()
        t = early[0]
        E = [t]
        load = cost = 0
        a = 0
        for b in stops[1:]:
            t += ds[a][b]
            if t < early[b]:
                t = early[b]
            E.append(t)
            load += dem[b]
            cost += dist[a][b]
            a = b
        t = late[0]
        L = [t]
        b = 0
        for a in stops[-2::-1]:
            t -= ds[a][b]
            if t > late[a]:
                t = late[a]
            L.append(t)
            b = a
        L.reverse()
        r = memo[key] = (stops, load, E, L, {}, cost)
        return r

    def best_insert(r, c):
        stops, _, E, L, cache, _ = r
        dc, dsc, ec, lc = dist[c], ds[c], early[c], late[c]
        best, pos = INF, 0
        # only gaps that can be reached before the window closes, and left after it opens
        lo, hi = bisect_left(L, ec + inst.service[c], 1), bisect_right(E, lc, 0, len(E) - 1)
        a = stops[lo - 1] if lo <= hi else 0
        for i in range(lo, hi + 1):
            b = stops[i]
            delta = dc[a] + dc[b] - dist[a][b]
            if delta < best:
                t = E[i - 1] + ds[a][c]
                if t < ec:
                    t = ec
                if t <= lc and t + dsc[b] <= L[i]:
                    best, pos = delta, i
            a = b
        cache[c] = res = (best, pos)
        return res

    # start: one van per stop; a greedy start gets stuck and ends up clearly worse
    cur = {c: make([0, c, 0]) for c in range(1, n)}
    next_id = n
    where = {c: rid for rid, r in cur.items() for c in r[0]}      # stop -> route id
    cur_cost = sum(r[5] for r in cur.values())
    best_cost, best = cur_cost, [r[0] for r in cur.values()]
    orders = (lambda c: -dem[c], lambda c: -dist[0][c], lambda c: dist[0][c],
              lambda c: late[c] - early[c], lambda c: early[c], lambda c: -late[c])
    weights = (4, 4, 1, 3, 1, 1)
    T, ratio, its = T_START, T_END / T_START, 0
    while True:
        its += 1
        if its & 3 == 0:
            f = (CLOCK() - t0) / budget
            if f >= 1:
                break
            T = T_START * ratio ** f
        # ruin
        new = dict(cur)
        avg_len = (n - 1) / len(cur)
        ls = min(MAX_STRING, avg_len)
        ks = 4 * AVG_REMOVED / (1 + ls) - 1
        k = int(rnd() * max(ks, 1) + 1)
        hit, removed = set(), []
        for c in near[rng.randrange(1, n)]:
            rid = where[c]
            if rid in hit:
                continue
            hit.add(rid)
            stops = cur[rid][0]
            m = len(stops) - 2
            l = int(rnd() * min(m, ls) + 1)
            if l > m:
                l = m
            p = stops.index(c)
            keep = 0
            if l < m and rnd() < 0.5:
                keep = 1
                while l + keep < m and rnd() > 0.5:
                    keep += 1
            span = l + keep
            lo, hi = max(1, p - span + 1), min(p, m - span + 1)
            s = lo + int(rnd() * (hi - lo + 1))
            if keep:
                q = s + int(rnd() * (l + 1))
                gone = stops[s:q] + stops[q + keep:s + span]
                rest = stops[:s] + stops[q:q + keep] + stops[s + span:]
            else:
                gone = stops[s:s + l]
                rest = stops[:s] + stops[s + l:]
            removed += gone
            if len(rest) > 2:
                new[rid] = make(rest)
            else:
                del new[rid]
            if len(hit) >= k:
                break
        # recreate
        rng.shuffle(removed)
        key = rng.choices(orders, weights)[0] if rnd() < 0.7 else None
        if key:
            removed.sort(key=key)
        touched = set(hit)
        # insertions only add distance (bar rounding), so stop once the move is sure to be rejected
        limit = cur_cost - T * math.log(rnd() or 1e-300)
        partial = cur_cost + sum((new[rid][5] if rid in new else 0) - cur[rid][5] for rid in hit)
        for c in removed:
            room = cap - dem[c]
            best_d, best_r, best_p = INF, None, 0
            for rid, r in new.items():
                if r[1] <= room:
                    x = r[4].get(c) or best_insert(r, c)
                    if x[0] < best_d and rnd() > BLINK:
                        best_d, best_p = x
                        best_r = rid
            if best_r is None:
                new[next_id] = make([0, c, 0])
                touched.add(next_id)
                next_id += 1
                partial += 2 * dist[0][c]
            else:
                partial += best_d
                stops = new[best_r][0]
                new[best_r] = make(stops[:best_p] + [c] + stops[best_p:])
                touched.add(best_r)
            if partial >= limit:
                break
        else:
            cost = partial
            for rid in touched:
                if rid in new:
                    for c in new[rid][0]:
                        where[c] = rid
            cur, cur_cost = new, cost
            if cost < best_cost:
                best_cost, best = cost, [r[0] for r in cur.values()]
    if stats is not None:
        stats["its"] = its
    return [r[1:-1] for r in best]
