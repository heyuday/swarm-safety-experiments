"""Ruin-and-recreate (adjacent string removal) with simulated annealing."""
import math
import random
import time


def solve(inst, time_limit):
    t0 = time.time()
    budget = time_limit * 0.9
    rng = random.Random(1)
    rand = rng.random
    d, n, cap, dem, srv = inst.dist, inst.n, inst.capacity, inst.demand, inst.service
    early = [w[0] for w in inst.windows]
    late = [w[1] for w in inst.windows]
    near = [sorted(range(1, n), key=d[i].__getitem__) for i in range(n)]

    def info(r):
        # departure times, latest starts, load, distance
        dep, t, at, dist = [early[0]], early[0], 0, 0
        for c in r:
            x = d[at][c]
            dist += x
            t = max(t + x, early[c]) + srv[c]
            dep.append(t)
            at = c
        dist += d[at][0]
        lat = [late[0]] * (len(r) + 1)
        nxt, l = 0, late[0]
        for i in range(len(r) - 1, -1, -1):
            c = r[i]
            l = min(late[c], l - d[c][nxt] - srv[c])
            lat[i] = l
            nxt = c
        return [r, dep, lat, sum(dem[c] for c in r), dist]

    def insert(sol, c):
        best, br, bp = 1e18, None, 0
        dc, ec, lc, sc, q = d[c], early[c], late[c], srv[c], cap - dem[c]
        for k, (r, dep, lat, load, _) in enumerate(sol):
            if load > q:
                continue
            prev = 0
            for i in range(len(r) + 1):
                t = dep[i]
                if t > lc:
                    break
                nx = r[i] if i < len(r) else 0
                delta = dc[prev] + dc[nx] - d[prev][nx]
                # gap closes before the stop opens
                if lat[i] < ec:
                    prev = nx
                    continue
                if delta < best:
                    s = t + dc[prev]
                    if s < ec:
                        s = ec
                    if s <= lc:
                        a = s + sc + dc[nx]
                        if a < early[nx]:
                            a = early[nx]
                        if a <= lat[i] and rand() > 0.01:
                            best, br, bp = delta, k, i
                prev = nx
        if br is None or (best > 2 * dc[0] and rand() > 0.01):
            sol.append(info([c]))
        else:
            r = sol[br][0]
            sol[br] = info(r[:bp] + [c] + r[bp:])

    def total(sol):
        return sum(x[4] for x in sol)

    cur = []
    for c in sorted(range(1, n), key=late.__getitem__):
        insert(cur, c)
    cur_cost = total(cur)
    best, best_cost = cur, cur_cost
    T0, T1 = 60.0, 1.0
    T = T0
    it = 0
    while True:
        if not it & 31:
            f = (time.time() - t0) / budget
            if f >= 1:
                break
            T = T0 * (T1 / T0) ** f
        it += 1
        sol = cur[:]
        where = {c: k for k, x in enumerate(sol) for c in x[0]}
        avg = (n - 1) / len(sol)
        lmax = min(10, avg)
        ks = int(rng.uniform(1, 4 * 10 / (1 + lmax)))
        removed, touched = [], {}
        for c in near[rng.randrange(1, n)]:
            if len(touched) >= ks:
                break
            k = where[c]
            if k in touched:
                continue
            r = sol[k][0]
            l = int(rng.uniform(1, min(len(r), lmax) + 1))
            i = r.index(c)
            s = rng.randint(max(0, i - l + 1), min(i, len(r) - l))
            removed += r[s:s + l]
            touched[k] = r[:s] + r[s + l:]
        for k, r in touched.items():
            sol[k] = info(r)
        sol = [x for x in sol if x[0]]
        p = rand()
        rng.shuffle(removed)
        if p < 0.2:
            removed.sort(key=lambda c: -d[0][c])
        elif p < 0.35:
            removed.sort(key=early.__getitem__)
        elif p < 0.5:
            removed.sort(key=late.__getitem__)
        elif p < 0.65:
            removed.sort(key=lambda c: -dem[c])
        for c in removed:
            insert(sol, c)
        cost = total(sol)
        if cost < cur_cost - T * math.log(1 - rand()):
            cur, cur_cost = sol, cost
            if cost < best_cost:
                best, best_cost = sol, cost
    return [x[0] for x in best]
