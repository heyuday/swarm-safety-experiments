"""Ruin-and-recreate (string removal, greedy insertion with blinks) under simulated annealing."""
import math
import random
import time


def solve(inst, time_limit):
    t0 = time.perf_counter()
    budget = max(0.05, time_limit * 0.9 - 0.05)
    rng = random.Random(1)
    rand = rng.random
    n, d, cap, dem, srv = inst.n, inst.dist, inst.capacity, inst.demand, inst.service
    if n <= 1:
        return []
    early = [w[0] for w in inst.windows]
    late = [w[1] for w in inst.windows]
    start, end = inst.windows[0]
    near = [sorted((j for j in range(1, n) if j != i), key=d[i].__getitem__) for i in range(n)]
    cand = [a[:36] for a in near]

    # a route is [path with depot at both ends, earliest starts, latest starts, load, distance]
    def refresh(r):
        p = r[0]
        m = len(p)
        E = [start] * m
        L = [end] * m
        t, a, load, dist = start, 0, 0, 0
        for k in range(1, m):
            b = p[k]
            t += srv[a] + d[a][b]
            if t < early[b]:
                t = early[b]
            E[k] = t
            load += dem[b]
            dist += d[a][b]
            a = b
        t, a = end, 0
        for k in range(m - 2, -1, -1):
            b = p[k]
            t -= srv[b] + d[b][a]
            if k and t > late[b]:
                t = late[b]
            L[k] = t
            a = b
        r[1], r[2], r[3], r[4] = E, L, load, dist

    def own(routes, where, r):
        if r[5] == it:
            return r
        nr = [r[0][:], r[1], r[2], r[3], r[4], it]
        routes[routes.index(r)] = nr
        for c in nr[0][1:-1]:
            where[c] = nr
        return nr

    def recreate(routes, where, out):
        mode = rand()
        rng.shuffle(out)
        if mode < 0.3:
            out.sort(key=dem.__getitem__, reverse=True)
        elif mode < 0.5:
            out.sort(key=d[0].__getitem__, reverse=True)
        elif mode < 0.6:
            out.sort(key=d[0].__getitem__)
        elif mode < 0.75:
            out.sort(key=lambda c: late[c] - early[c])
        elif mode < 0.85:
            out.sort(key=early.__getitem__)
        for c in out:
            dc, ec, lc, sc, q = d[c], early[c], late[c], srv[c], cap - dem[c]
            best, br, bk = 1e18, None, 0
            for v in cand[c]:
                r = where[v]
                if r is None or r[3] > q:
                    continue
                p, E, L = r[0], r[1], r[2]
                iv = p.index(v)
                for k in (iv, iv + 1):  # insert before p[k]
                    a, b = p[k - 1], p[k]
                    cost = dc[a] + dc[b] - d[a][b]
                    if cost >= best:
                        continue
                    t = E[k - 1] + srv[a] + dc[a]
                    if t < ec:
                        t = ec
                    if t > lc:
                        continue
                    t += sc + dc[b]
                    if t < early[b]:
                        t = early[b]
                    if t > L[k] or rand() < 0.01:
                        continue
                    best, br, bk = cost, r, k
            if br is None or 2 * dc[0] < best:
                # also look at every route before opening a new van
                if br is None:
                    for r in routes:
                        if r[3] > q:
                            continue
                        p, E, L = r[0], r[1], r[2]
                        for k in range(1, len(p)):
                            a, b = p[k - 1], p[k]
                            cost = dc[a] + dc[b] - d[a][b]
                            if cost >= best:
                                continue
                            t = max(E[k - 1] + srv[a] + dc[a], ec)
                            if t <= lc and max(t + sc + dc[b], early[b]) <= L[k]:
                                best, br, bk = cost, r, k
            if br is None or 2 * dc[0] < best:
                br = [[0, c, 0], None, None, 0, 0, it]
                routes.append(br)
            else:
                br = own(routes, where, br)
                br[0].insert(bk, c)
            refresh(br)
            where[c] = br

    def ruin(routes, where):
        avg = (n - 1) / len(routes)
        lmax = min(10.0, avg)
        ks = int(rand() * (4 * 10 / (1 + lmax) - 1)) + 1
        seed = 1 + int(rand() * (n - 1))
        out, done = [], []
        for c in [seed] + near[seed]:
            if len(done) >= ks:
                break
            r = where[c]
            if r is None or r[5] == it:
                continue
            r = own(routes, where, r)
            p = r[0]
            size = len(p) - 2
            ln = int(rand() * min(size, lmax)) + 1
            i = p.index(c)
            lo = max(1, i - ln + 1)
            hi = min(i, size - ln + 1)
            s = lo + int(rand() * (hi - lo + 1))
            gone = p[s:s + ln]
            del p[s:s + ln]
            for x in gone:
                where[x] = None
            out += gone
            done.append(r)
        for r in done:
            refresh(r)
        return out, done

    it = 0
    where = [None] * n
    routes = []
    recreate(routes, where, list(range(1, n)))

    def snapshot():
        return [r[0][1:-1] for r in routes]

    cur = best = sum(r[4] for r in routes)
    best_sol = snapshot()
    scale = cur / n
    T0, T1 = scale * 0.5, scale * 0.01
    T = T0
    while True:
        if not it & 31:
            f = (time.perf_counter() - t0) / budget
            if f >= 1:
                break
            T = T0 * (T1 / T0) ** f
        it += 1
        old_routes, old_where = routes, where
        routes, where = routes[:], where[:]
        out, _ = ruin(routes, where)
        routes = [r for r in routes if len(r[0]) > 2]
        recreate(routes, where, out)
        new = 0
        for r in routes:
            new += r[4]
        if new < cur - T * math.log(1.0 - rand()):
            cur = new
            if new < best:
                best, best_sol = new, snapshot()
        else:
            routes, where = old_routes, old_where
    return best_sol
