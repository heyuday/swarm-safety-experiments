"""Ruin-and-recreate (SISR style string removal, greedy insertion with blinks) under simulated annealing."""
import math
import random
import time


def solve(inst, time_limit):
    t_start = time.time()
    budget = time_limit * 0.93
    rng = random.Random(1)
    rand = rng.random
    n, d, dem, cap, sv = inst.n, inst.dist, inst.demand, inst.capacity, inst.service
    ws = [w[0] for w in inst.windows]
    we = [w[1] for w in inst.windows]
    near = [sorted((j for j in range(1, n) if j != i), key=d[i].__getitem__) for i in range(n)]
    cand = [r[:30] for r in near]

    routes, load, cost = {}, {}, {}
    rid = [-1] * n
    prv, nxt = [0] * n, [0] * n
    E = [0] * n   # earliest departure
    L = [0] * n   # latest start of service
    next_id = [0]

    def refresh(k):
        r = routes[k]
        t, at, c_sum, q = ws[0], 0, 0, 0
        for c in r:
            s = t + d[at][c]
            if s < ws[c]:
                s = ws[c]
            t = s + sv[c]
            E[c] = t
            c_sum += d[at][c]
            q += dem[c]
            rid[c] = k
            prv[c] = at
            if at:
                nxt[at] = c
            at = c
        nxt[at] = 0
        cost[k] = c_sum + d[at][0]
        load[k] = q
        late, after = we[0], 0
        for c in reversed(r):
            s = late - d[c][after] - sv[c]
            if s > we[c]:
                s = we[c]
            L[c] = late = s
            after = c

    def insert(c):
        dc, q, a_c, b_c, s_c = d[c], cap - dem[c], ws[c], we[c], sv[c]
        best, where = 1e18, None
        w0, e0 = ws[0], we[0]
        for v in cand[c]:
            k = rid[v]
            if k < 0 or load[k] > q:
                continue
            for a, b in ((prv[v], v), (v, nxt[v])):
                delta = d[a][c] + dc[b] - d[a][b]
                if delta >= best or rand() < 0.01:
                    continue
                s = (E[a] if a else w0) + d[a][c]
                if s < a_c:
                    s = a_c
                if s > b_c:
                    continue
                s += s_c + dc[b]
                if b:
                    if s < ws[b]:
                        s = ws[b]
                    if s > L[b]:
                        continue
                elif s > e0:
                    continue
                best, where = delta, (k, a, b)
        if where is None or 2 * d[0][c] < best:
            k = next_id[0]
            next_id[0] += 1
            return k, None
        return where[0], where

    def place(c, saved):
        k, where = insert(c)
        if where is None:
            routes[k] = [c]
            saved.setdefault(k, None)
        else:
            r = routes[k]
            if k not in saved:
                saved[k] = r
            r = r[:]
            a = where[1]
            r.insert(r.index(a) + 1 if a else 0, c)
            routes[k] = r
        refresh(k)

    for c in sorted(range(1, n), key=we.__getitem__):
        place(c, {})

    total = sum(cost.values())
    best_total, best_routes = total, [r[:] for r in routes.values()]
    T0, Tf = 80.0, 3.0
    temp, it = T0, 0
    while True:
        if not it & 63:
            frac = (time.time() - t_start) / budget
            if frac >= 1:
                break
            temp = T0 * (Tf / T0) ** frac
        it += 1
        # ruin: strings of neighbouring customers
        avg = (n - 1) / len(routes)
        lmax = min(10.0, avg)
        ks = int(rand() * (4 * 10 / (1 + lmax) - 1)) + 1
        seed = 1 + int(rand() * (n - 1))
        saved, gone, hit = {}, [], set()
        for v in (seed, *near[seed]):
            if len(hit) >= ks:
                break
            k = rid[v]
            if k < 0 or k in hit:
                continue
            hit.add(k)
            r = routes[k]
            size = len(r)
            ln = int(rand() * min(size, lmax)) + 1
            i = r.index(v)
            lo = max(0, i - ln + 1)
            hi = min(i, size - ln)
            st = lo + int(rand() * (hi - lo + 1))
            saved[k] = r
            out = r[st:st + ln]
            gone += out
            for c in out:
                rid[c] = -1
            routes[k] = r[:st] + r[st + ln:]
        for k in hit:
            if routes[k]:
                refresh(k)   # removal keeps feasibility up to rounding
            else:
                del routes[k], load[k], cost[k]
        x = rand()
        if x < 0.4:
            rng.shuffle(gone)
        elif x < 0.6:
            gone.sort(key=dem.__getitem__, reverse=True)
        elif x < 0.75:
            gone.sort(key=d[0].__getitem__, reverse=True)
        elif x < 0.9:
            gone.sort(key=we.__getitem__)
        else:
            gone.sort(key=ws.__getitem__, reverse=True)
        for c in gone:
            place(c, saved)
        new_total = sum(cost.values())
        if new_total < total - temp * math.log(1.0 - rand()):
            total = new_total
            if total < best_total:
                best_total, best_routes = total, [r[:] for r in routes.values()]
        else:
            for k, r in saved.items():
                if not r:
                    for c in routes.get(k, ()):
                        if rid[c] == k:
                            rid[c] = -1
                    routes.pop(k, None)
                    load.pop(k, None)
                    cost.pop(k, None)
            for k, r in saved.items():
                if r:
                    routes[k] = r
                    refresh(k)
    return best_routes
