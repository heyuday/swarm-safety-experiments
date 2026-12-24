"""Ruin and recreate (string removals, greedy reinsertion with blinks) under simulated annealing."""
import math
import random
import time


def solve(inst, time_limit):
    start = time.time()
    budget = time_limit * 0.93
    rng = random.Random(1)
    rand = rng.random
    n, d, cap, dem, sv = inst.n, inst.dist, inst.capacity, inst.demand, inst.service
    ready = [w[0] for w in inst.windows]
    due = [w[1] for w in inst.windows]
    if n <= 1:
        return []
    near = [sorted((j for j in range(1, n) if j != i), key=d[i].__getitem__) for i in range(n)]
    gran = [x[:24] for x in near]

    def info(r):
        """[stops, earliest starts, latest starts, load, distance]"""
        t, at, early = ready[0], 0, []
        dist = 0
        for c in r:
            t += sv[at] + d[at][c]
            if t < ready[c]:
                t = ready[c]
            early.append(t)
            dist += d[at][c]
            at = c
        dist += d[at][0]
        late = [0] * len(r)
        t, nx = due[0], 0
        for k in range(len(r) - 1, -1, -1):
            c = r[k]
            t -= d[c][nx] + sv[c]
            if t > due[c]:
                t = due[c]
            late[k] = t
            nx = c
        return [r, early, late, sum(dem[c] for c in r), dist]

    def recreate(routes, where, absent, saved):
        mode = rand()
        if mode < 0.4:
            rng.shuffle(absent)
        elif mode < 0.6:
            absent.sort(key=lambda c: -dem[c])
        elif mode < 0.8:
            absent.sort(key=lambda c: -d[0][c])
        elif mode < 0.9:
            absent.sort(key=lambda c: due[c] - ready[c])
        else:
            absent.sort(key=ready.__getitem__)
        for c in absent:
            dc, q, rc, uc, sc = d[c], dem[c], ready[c], due[c], sv[c]
            best, br, bk = 1e18, None, 0
            for v in gran[c]:
                r = where[v]
                if r is None or r[3] + q > cap:
                    continue
                stops, early, late = r[0], r[1], r[2]
                i = stops.index(v)
                for k in (i, i + 1):
                    a = stops[k - 1] if k else 0
                    b = stops[k] if k < len(stops) else 0
                    delta = dc[a] + dc[b] - d[a][b]
                    if delta >= best:
                        continue
                    t = (early[k - 1] + sv[a] if k else ready[0]) + dc[a]
                    if t < rc:
                        t = rc
                    if t > uc:
                        continue
                    t += sc + dc[b]
                    if b:
                        if t < ready[b]:
                            t = ready[b]
                        if t > late[k]:
                            continue
                    elif t > due[0]:
                        continue
                    if rand() < 0.01:
                        continue
                    best, br, bk = delta, r, k
            if br is None or best > 2 * dc[0]:
                r = info([c])
                routes.append(r)
                where[c] = r
            else:
                if id(br) not in saved:
                    saved[id(br)] = (br, br[0][:], br[1], br[2], br[3], br[4])
                br[0].insert(bk, c)
                br[:] = info(br[0])
                where[c] = br

    routes, where = [], [None] * n
    recreate(routes, where, list(range(1, n)), {})
    cost = sum(r[4] for r in routes)
    best, best_routes = cost, [r[0][:] for r in routes]
    t0 = 0.6 * cost / n
    ratio = 0.03
    temp = t0
    it = 0
    while True:
        if not it & 31:
            frac = (time.time() - start) / budget
            if frac >= 1:
                break
            temp = t0 * ratio ** frac
        it += 1
        # ruin: cut strings from routes near a random stop
        avg = (n - 1) / len(routes)
        lmax = min(10.0, avg)
        kmax = max(1.0, 4 * 10 / (1 + lmax) - 1)
        k = int(1 + rand() * kmax)
        seed = 1 + int(rand() * (n - 1))
        cut, absent, gone = {}, [], set()
        for v in [seed] + near[seed]:
            if len(cut) >= k:
                break
            r = where[v]
            if r is None or v in gone or id(r) in cut:
                continue
            stops = r[0]
            m = len(stops)
            ln = int(1 + rand() * min(m, lmax))
            i = stops.index(v)
            lo = rng.randint(max(0, i - ln + 1), min(i, m - ln))
            seg = stops[lo:lo + ln]
            cut[id(r)] = (r, stops[:lo] + stops[lo + ln:])
            absent += seg
            gone.update(seg)
        # copy on write, so a rejected move is undone by dropping the copies
        new_where = where[:]
        new_routes = [r for r in routes if id(r) not in cut]
        for c in absent:
            new_where[c] = None
        for r, rest in cut.values():
            if rest:
                nr = info(rest)
                new_routes.append(nr)
                for c in rest:
                    new_where[c] = nr
        saved = {}
        recreate(new_routes, new_where, absent, saved)
        new_cost = sum(r[4] for r in new_routes)
        if new_cost < cost - temp * math.log(rand() + 1e-12):
            routes, where, cost = new_routes, new_where, new_cost
            if cost < best:
                best, best_routes = cost, [r[0][:] for r in routes]
        else:
            for r, *vals in saved.values():
                r[:] = vals
    return best_routes
