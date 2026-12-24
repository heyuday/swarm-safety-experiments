"""Ruin-and-recreate (string removal, greedy insertion with blinks) under simulated annealing."""
import math
import random
import time


def solve(inst, time_limit):
    end = time.time() + time_limit * 0.92
    start = time.time()
    rng = random.Random(1)
    rnd = rng.random
    d, n, Q, dem, srv = inst.dist, inst.n, inst.capacity, inst.demand, inst.service
    E = [w[0] for w in inst.windows]
    L = [w[1] for w in inst.windows]
    near = [sorted(range(1, n), key=d[i].__getitem__) for i in range(n)]

    def info(r):
        # departure times, latest service starts, load, cost
        t, at, dep = E[0], 0, [E[0]]
        for c in r:
            t += d[at][c]
            if t < E[c]:
                t = E[c]
            t += srv[c]
            dep.append(t)
            at = c
        lat = [0] * len(r) + [L[0]]
        nxt, l = 0, L[0]
        for i in range(len(r) - 1, -1, -1):
            c = r[i]
            v = l - d[c][nxt] - srv[c]
            l = v if v < L[c] else L[c]
            lat[i] = l
            nxt = c
        cost, at = 0, 0
        for c in r:
            cost += d[at][c]
            at = c
        return (dep, lat, sum(dem[c] for c in r), cost + d[at][0])

    def recreate(routes, infos, absent):
        k = rnd()
        rng.shuffle(absent)
        if k < 0.35:
            absent.sort(key=lambda c: -dem[c])
        elif k < 0.55:
            absent.sort(key=lambda c: -d[0][c])
        elif k < 0.65:
            absent.sort(key=d[0].__getitem__)
        elif k < 0.8:
            absent.sort(key=lambda c: L[c] - E[c])
        elif k < 0.9:
            absent.sort(key=E.__getitem__)
        where = {j: ri for ri, r in enumerate(routes) for j in r}
        for c in absent:
            cand = {where[j] for j in near[c][:15] if j in where}
            dc, ec, lc, sc, q = d[c], E[c], L[c], srv[c], Q - dem[c]
            best, br, bp = 1e18, -1, 0
            for ri in cand:
                r = routes[ri]
                dep, lat, load, _ = infos[ri]
                if load > q:
                    continue
                prev = 0
                m = len(r)
                for p in range(m + 1):
                    t = dep[p]
                    if t > lc:
                        break
                    nx = r[p] if p < m else 0
                    delta = d[prev][c] + dc[nx] - d[prev][nx]
                    if delta < best:
                        a = t + d[prev][c]
                        if a < ec:
                            a = ec
                        if a <= lc and a + sc + dc[nx] <= lat[p] and rnd() > 0.01:
                            best, br, bp = delta, ri, p
                    prev = nx
            if br < 0:
                for ri, r in enumerate(routes):
                    dep, lat, load, _ = infos[ri]
                    if load > q or ri in cand:
                        continue
                    prev = 0
                    for p, nx in enumerate(r + [0]):
                        delta = d[prev][c] + dc[nx] - d[prev][nx]
                        if delta < best:
                            a = max(dep[p] + d[prev][c], ec)
                            if a <= lc and a + sc + dc[nx] <= lat[p]:
                                best, br, bp = delta, ri, p
                        prev = nx
            if br < 0:
                where[c] = len(routes)
                routes.append([c])
                infos.append(info([c]))
            else:
                where[c] = br
                routes[br].insert(bp, c)
                infos[br] = info(routes[br])

    routes, infos = [], []
    recreate(routes, infos, list(range(1, n)))
    cost = sum(i[3] for i in infos)
    best, best_routes = cost, [r[:] for r in routes]
    T0, T1 = 60.0, 1.0
    T, it = T0, 0
    while True:
        if it % 64 == 0:
            now = time.time()
            if now >= end:
                break
            T = T0 * (T1 / T0) ** ((now - start) / (end - start))
        it += 1
        new, ninf = routes[:], infos[:]
        where = {}
        for ri, r in enumerate(new):
            for c in r:
                where[c] = ri
        avg = (n - 1) / len(new)
        lmax = min(10.0, avg)
        ks = int(rnd() * (4 * 10 / (1 + lmax) - 1)) + 1
        seed = rng.randrange(1, n)
        ruined, absent, gone = set(), [], set()
        for c in near[seed]:
            if len(ruined) >= ks:
                break
            ri = where[c]
            if c in gone or ri in ruined:
                continue
            r = new[ri]
            ln = int(rnd() * min(len(r), lmax)) + 1
            i = r.index(c)
            s = rng.randint(max(0, i - ln + 1), min(i, len(r) - ln))
            part = r[s:s + ln]
            absent += part
            gone.update(part)
            new[ri] = r[:s] + r[s + ln:]
            ruined.add(ri)
        for ri in sorted(ruined, reverse=True):
            if new[ri]:
                ninf[ri] = info(new[ri])
            else:
                del new[ri], ninf[ri]
        # copy untouched routes before insertion mutates them
        new = [r[:] for r in new]
        recreate(new, ninf, absent)
        c2 = sum(i[3] for i in ninf)
        if c2 < cost - T * math.log(1.0 - rnd()):
            routes, infos, cost = new, ninf, c2
            if c2 < best:
                best, best_routes = c2, [r[:] for r in new]
    return best_routes
