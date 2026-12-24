"""Ruin and recreate (SISR style) under simulated annealing.

Routes are immutable once built: [stops incl. depots, earliest starts, latest starts, load, cost, cache].
The cache holds the cheapest feasible insertion of each stop, so untouched routes cost nothing to re-check.
"""
import math
import random
import time


HEAT = 0.002
COOL = 100
LMAX = 10
CBAR = 10
BLINK = 0.02
MEMO = True
BAIL = True
SEED = 1


def solve(inst, time_limit):
    t0 = time.perf_counter()
    budget = time_limit * 0.93
    rnd = random.Random(SEED)
    rand = rnd.random
    n = inst.n
    d = [[int(x) for x in r] for r in inst.dist]
    lo = [int(w[0]) for w in inst.windows]
    hi = [int(w[1]) for w in inst.windows]
    dem = [int(x) for x in inst.demand]
    sv = [int(x) for x in inst.service]
    cap = inst.capacity
    if n <= 1:
        return []
    ds = [[sv[i] + x for x in d[i]] for i in range(n)]
    near = [sorted(range(1, n), key=d[i].__getitem__) for i in range(n)]
    INF = float("inf")

    memo = {}

    def make(seq):
        key = tuple(seq)
        r = memo.get(key)
        if r is None:
            r = build(seq)
            if MEMO:
                if len(memo) > 60000:
                    memo.clear()
                memo[key] = r
        return r

    def build(seq):
        m = len(seq)
        e = [lo[0]] * m
        cost = 0
        t = lo[0]
        a = 0
        for i in range(1, m):
            b = seq[i]
            t += ds[a][b]
            if t < lo[b]:
                t = lo[b]
            e[i] = t
            cost += d[a][b]
            a = b
        l = [hi[0]] * m
        t = hi[0]
        for i in range(m - 2, -1, -1):
            a = seq[i]
            t -= ds[a][seq[i + 1]]
            if t > hi[a]:
                t = hi[a]
            l[i] = t
        return [seq, e, l, sum([dem[x] for x in seq]), cost, {}]

    def best_in(r, c):
        seq, e, l = r[0], r[1], r[2]
        dc, dsc = d[c], ds[c]
        loc, hic = lo[c], hi[c]
        best, pos = INF, 0
        a = 0
        ea = e[0]
        for i in range(1, len(seq)):
            b = seq[i]
            s = ea + ds[a][c]
            if s > hic:
                break
            x = dc[a] + dc[b] - d[a][b]
            if x < best:
                if s < loc:
                    s = loc
                if s + dsc[b] <= l[i]:
                    best, pos = x, i
            a = b
            ea = e[i]
        r[5][c] = res = (best, pos)
        return res

    def recreate(routes, missing, limit):
        total = sum([r[4] for r in routes])
        k = rnd.randrange(11)
        if k < 4:
            rnd.shuffle(missing)
        elif k < 8:
            missing.sort(key=lambda c: -dem[c])
        elif k < 10:
            missing.sort(key=lambda c: -d[0][c])
        elif rand() < 0.5:
            missing.sort(key=lambda c: hi[c] - lo[c])
        else:
            missing.sort(key=lambda c: hi[c])
        for c in missing:
            if total >= limit:
                return None
            room = cap - dem[c]
            best, where, pos = INF, -1, 0
            for q, r in enumerate(routes):
                if r[3] <= room:
                    got = r[5].get(c) or best_in(r, c)
                    if got[0] < best and rand() > BLINK:
                        best, pos = got
                        where = q
            if where < 0 or best > 2 * d[0][c]:
                routes.append(make([0, c, 0]))
                total += 2 * d[0][c]
            else:
                s = routes[where][0]
                routes[where] = make(s[:pos] + [c] + s[pos:])
                total += best
        return total

    def ruin(routes):
        at = {}
        for q, r in enumerate(routes):
            for c in r[0]:
                at[c] = q
        avg = (n - 1) / len(routes)
        lmax = min(LMAX, avg)
        ks = 4 * CBAR / (1 + lmax) - 1
        k = int(rand() * ks + 1)
        gone, hit = [], set()
        for c in near[rnd.randrange(1, n)]:
            q = at[c]
            if q in hit:
                continue
            hit.add(q)
            seq = routes[q][0]
            m = len(seq) - 2
            size = int(1 + rand() * min(lmax, m))
            if size > m:
                size = m
            p = seq.index(c)
            keep = 0
            if rand() < 0.5 and size < m:
                keep = 1
                while size + keep < m and rand() > 0.5:
                    keep += 1
            span = size + keep
            first = rnd.randint(max(1, p - span + 1), min(p, m - span + 1))
            block = seq[first:first + span]
            if keep:
                h = rnd.randint(0, size)
                gone += block[:h] + block[h + keep:]
                rest = seq[:first] + block[h:h + keep] + seq[first + span:]
            else:
                gone += block
                rest = seq[:first] + seq[first + span:]
            routes[q] = make(rest) if len(rest) > 2 else None
            if len(hit) >= k:
                break
        return [r for r in routes if r], gone

    cur = []
    recreate(cur, list(range(1, n)), INF)
    ccost = sum(r[4] for r in cur)
    best, bcost = cur, ccost
    T0 = HEAT * ccost
    T1 = T0 / COOL
    T = T0
    its = 0
    while True:
        if not its & 15:
            f = (time.perf_counter() - t0) / budget
            if f >= 1:
                break
            T = T0 * (T1 / T0) ** f
        its += 1
        new, gone = ruin(cur[:])
        limit = ccost - T * math.log(rand() or 1e-9)
        c = recreate(new, gone, limit if BAIL else INF)
        if c is not None and c < limit:
            cur, ccost = new, c
            if c < bcost:
                best, bcost = new, c
    solve.iterations = its
    return [r[0][1:-1] for r in best]
