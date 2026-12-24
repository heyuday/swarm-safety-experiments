"""Ruin-and-recreate (SISR-style string removal, greedy insertion with blinks) under simulated annealing."""
import math
import random
import time


def solve(inst, time_limit):
    t_start = time.time()
    budget = time_limit * 0.93
    rng = random.Random(1)
    rand = rng.random
    n = inst.n
    if n <= 1:
        return []
    d = inst.dist
    ready = [w[0] for w in inst.windows]
    due = [w[1] for w in inst.windows]
    srv = inst.service
    dem = inst.demand
    cap = inst.capacity
    day0, day1 = inst.windows[0]
    near = [sorted((j for j in range(1, n) if j != i), key=lambda j: (d[i][j], j)) for i in range(n)]
    gran = [x[:30] for x in near]

    routes = {}          # id -> list of stops
    E, L, load, cost = {}, {}, {}, {}
    where = [None] * n   # stop -> route id
    pos = [0] * n
    nid = [0]

    def update(k):
        r = routes[k]
        e = []
        t, at, q, c, i = day0, 0, 0, 0, 0
        for v in r:
            t += srv[at] + d[at][v]
            if t < ready[v]:
                t = ready[v]
            e.append(t)
            q += dem[v]
            c += d[at][v]
            where[v] = k
            pos[v] = i
            i += 1
            at = v
        c += d[at][0]
        late = [0] * len(r)
        t, nxt = day1, 0
        for i in range(len(r) - 1, -1, -1):
            v = r[i]
            t -= d[v][nxt] + srv[v]
            if t > due[v]:
                t = due[v]
            late[i] = t
            nxt = v
        E[k], L[k], load[k], cost[k] = e, late, q, c

    def insert(c):
        best, bk, bi = 1e18, None, 0
        dc = d[c]
        rc, duec, sc, q = ready[c], due[c], srv[c], cap - dem[c]

        def scan(cands):
            nonlocal best, bk, bi
            for k, i in cands:
                if load[k] > q:
                    continue
                r = routes[k]
                if i:
                    a = r[i - 1]
                    t = E[k][i - 1] + srv[a] + d[a][c]
                else:
                    a = 0
                    t = day0 + d[0][c]
                if i < len(r):
                    b = r[i]
                    lb = L[k][i]
                else:
                    b = 0
                    lb = day1
                delta = dc[a] + dc[b] - d[a][b]
                if delta >= best or t > duec:
                    continue
                if t < rc:
                    t = rc
                if t + sc + dc[b] > lb or rand() < 0.01:
                    continue
                best, bk, bi = delta, k, i

        cands = []
        for v in gran[c]:
            k = where[v]
            if k is not None:
                i = pos[v]
                cands.append((k, i))
                cands.append((k, i + 1))
        scan(cands)
        if bk is None:
            scan((k, i) for k, r in routes.items() for i in range(len(r) + 1))
        if bk is None or dc[0] * 2 < best:
            k = nid[0]
            nid[0] += 1
            routes[k] = [c]
        else:
            k = bk
            routes[k].insert(bi, c)
        update(k)

    def recreate(absent):
        u = rand() * 11
        if u < 4:
            rng.shuffle(absent)
        elif u < 6:
            absent.sort(key=lambda c: -dem[c])
        elif u < 8:
            absent.sort(key=lambda c: -d[0][c])
        elif u < 9:
            absent.sort(key=lambda c: d[0][c])
        elif u < 10:
            absent.sort(key=lambda c: due[c] - ready[c])
        else:
            absent.sort(key=lambda c: ready[c])
        for c in absent:
            insert(c)

    recreate(list(range(1, n)))
    cur = sum(cost.values())
    best = cur
    best_routes = [r[:] for r in routes.values()]

    T0, T1 = 40.0, 1.0
    scale = sum(d[0][1:]) / (n - 1) / 350.0 or 1.0
    T0 *= scale
    T1 *= scale
    T = T0
    it = 0
    while True:
        if not it & 31:
            f = (time.time() - t_start) / budget
            if f >= 1:
                break
            T = T0 * (T1 / T0) ** f
        it += 1
        saved = {}
        first_new = nid[0]
        absent = []
        avg = len(routes) and (n - 1) / len(routes)
        lmax = min(10.0, avg)
        ks = int(rand() * (4 * 10 / (1 + lmax) - 1)) + 1
        seed = int(rand() * (n - 1)) + 1
        ruined = set()
        for v in [seed] + near[seed]:
            if len(ruined) >= ks:
                break
            k = where[v]
            if k is None or k in ruined:
                continue
            r = routes[k]
            size = len(r)
            l = int(rand() * min(size, lmax)) + 1
            p = pos[v]
            s = rng.randint(max(0, p - l + 1), min(p, size - l))
            saved[k] = (r[:], E[k], L[k], load[k], cost[k])
            ruined.add(k)
            gone = r[s:s + l]
            del r[s:s + l]
            for x in gone:
                where[x] = None
            absent += gone
            if r:
                update(k)
            else:
                del routes[k], cost[k], load[k]
        # record routes touched by insertion before they change
        before = dict(cost)
        old_total = cur
        snapshot = {}
        for c in absent:
            snapshot[c] = None
        recreate(absent)
        new = sum(cost.values())
        if new < old_total - T * math.log(rand() + 1e-12):
            cur = new
            if new < best:
                best = new
                best_routes = [r[:] for r in routes.values()]
        else:
            # undo: take the reinserted stops out, then restore the ruined routes
            touched = {where[c] for c in snapshot}
            for k in touched:
                if k in saved:
                    continue
                if k >= first_new:
                    del routes[k], cost[k], load[k]
                else:
                    routes[k] = [x for x in routes[k] if x not in snapshot]
                    update(k)
            for k, s in saved.items():
                routes[k] = s[0]
                update(k)
    return best_routes
