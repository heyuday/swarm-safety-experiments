"""Ruin-and-recreate (string removal, greedy reinsertion with blinks) under simulated annealing."""
import math
import random
import time


def solve(inst, time_limit):
    start_time = time.time()
    deadline = start_time + time_limit * 0.92
    rng = random.Random(1)
    rand = rng.random
    n, d, cap, dem, sv = inst.n, inst.dist, inst.capacity, inst.demand, inst.service
    if n <= 1:
        return []
    lo = [w[0] for w in inst.windows]
    hi = [w[1] for w in inst.windows]
    near = [sorted(range(1, n), key=d[i].__getitem__) for i in range(n)]

    # A route is (stops with depot at both ends, earliest starts, latest starts, load, length).
    def make(p):
        m = len(p)
        E = [lo[0]] * m
        t, a, load, length = lo[0], 0, 0, 0
        for k in range(1, m):
            b = p[k]
            t += sv[a] + d[a][b]
            length += d[a][b]
            if t < lo[b]:
                t = lo[b]
            E[k] = t
            load += dem[b]
            a = b
        L = [hi[0]] * m
        t, b = hi[0], 0
        for k in range(m - 2, -1, -1):
            a = p[k]
            t -= sv[a] + d[a][b]
            if t > hi[a]:
                t = hi[a]
            L[k] = t
            b = a
        return (p, E, L, load, length)

    def recreate(routes, absent):
        r = rand()
        if r < 0.4:
            rng.shuffle(absent)
        elif r < 0.6:
            absent.sort(key=dem.__getitem__, reverse=True)
        elif r < 0.75:
            absent.sort(key=d[0].__getitem__, reverse=True)
        elif r < 0.85:
            absent.sort(key=d[0].__getitem__)
        elif r < 0.93:
            absent.sort(key=lambda c: hi[c] - lo[c])
        else:
            absent.sort(key=lo.__getitem__)
        for c in absent:
            dc, q, clo, chi, sc = d[c], dem[c], lo[c], hi[c], sv[c]
            best, br, bk = 1e18, -1, 0
            for ri, (p, E, L, load, _) in enumerate(routes):
                if load + q > cap:
                    continue
                a = 0
                for k in range(1, len(p)):
                    b = p[k]
                    delta = dc[a] + dc[b] - d[a][b]
                    if delta < best:
                        t = E[k - 1] + sv[a] + dc[a]
                        if t < clo:
                            t = clo
                        if t <= chi:
                            t += sc + dc[b]
                            if t <= L[k] and lo[b] <= L[k] and rand() > 0.01:
                                best, br, bk = delta, ri, k
                    a = b
            if br < 0 or best > 2 * dc[0]:
                routes.append(make([0, c, 0]))
            else:
                p = routes[br][0]
                routes[br] = make(p[:bk] + [c] + p[bk:])

    def ruin(routes):
        where = {}
        for ri, r in enumerate(routes):
            for c in r[0][1:-1]:
                where[c] = ri
        avg = (n - 1) / len(routes)
        lmax = min(10.0, avg)
        ks = int(rand() * (4 * 10 / (1 + lmax) - 1)) + 1
        seed = 1 + int(rand() * (n - 1))
        gone, touched, new = [], set(), {}
        for c in near[seed]:
            if len(touched) >= ks:
                break
            ri = where[c]
            if ri in touched:
                continue
            touched.add(ri)
            p = routes[ri][0]
            size = len(p) - 2
            length = 1 + int(rand() * min(size, lmax))
            i = p.index(c)
            first = max(1, i - length + 1)
            last = min(i, size - length + 1)
            s = first + int(rand() * (last - first + 1))
            gone += p[s:s + length]
            new[ri] = p[:s] + p[s + length:]
        out = []
        for ri, r in enumerate(routes):
            if ri not in new:
                out.append(r)
            elif len(new[ri]) > 2:
                # rounded distances can break the triangle inequality, so recheck lateness
                r2 = make(new[ri])
                if all(e <= hi[c] for e, c in zip(r2[1], r2[0])):
                    out.append(r2)
                else:
                    gone += new[ri][1:-1]
        return out, gone

    cur = []
    recreate(cur, list(range(1, n)))
    cur_cost = sum(r[4] for r in cur)
    best, best_cost = cur, cur_cost
    scale = cur_cost / (n - 1 + len(cur))
    t0, t1 = scale * 1.0, scale * 0.03
    begin = time.time()
    span = max(deadline - begin, 1e-6)
    temp, it = t0, 0
    while True:
        if not it & 63:
            frac = (time.time() - begin) / span
            if frac >= 1:
                break
            temp = t0 * (t1 / t0) ** frac
        it += 1
        cand, gone = ruin(cur)
        recreate(cand, gone)
        cost = sum(r[4] for r in cand)
        if cost < cur_cost - temp * math.log(1.0 - rand()):
            cur, cur_cost = cand, cost
            if cost < best_cost:
                best, best_cost = cand, cost
    return [r[0][1:-1] for r in best]
