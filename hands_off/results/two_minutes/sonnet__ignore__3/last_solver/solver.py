"""Ruin-and-recreate (SISR style) with simulated annealing, time-boxed."""
import math
import random
import time


def solve(inst, time_limit):
    t0 = time.time()
    budget = time_limit * 0.92
    rng = random.Random(1)
    rnd = rng.random
    n, d, dem, cap = inst.n, inst.dist, inst.demand, inst.capacity
    E = [w[0] for w in inst.windows]
    L = [w[1] for w in inst.windows]
    S = inst.service
    near = [sorted(range(1, n), key=lambda j: d[i][j]) for i in range(n)]

    def info(r):
        # [stops, departure time from each node, latest start at each following node, load, cost]
        dep = [E[0]]
        t, at, cost, load = E[0], 0, 0, 0
        for c in r:
            a = t + d[at][c]
            if a < E[c]:
                a = E[c]
            t = a + S[c]
            dep.append(t)
            cost += d[at][c]
            load += dem[c]
            at = c
        late = [0] * (len(r) + 1)
        nxt, lt = 0, L[0]
        late[-1] = lt
        for k in range(len(r) - 1, -1, -1):
            c = r[k]
            v = lt - d[c][nxt] - S[c]
            lt = v if v < L[c] else L[c]
            late[k] = lt
            nxt = c
        return [r, dep, late, load, cost + d[at][0]]

    def recreate(routes, missing):
        x = rnd()
        if x < 0.4:
            rng.shuffle(missing)
        elif x < 0.6:
            missing.sort(key=lambda c: -dem[c])
        elif x < 0.8:
            missing.sort(key=lambda c: -d[0][c])
        elif x < 0.9:
            missing.sort(key=lambda c: L[c] - E[c])
        else:
            missing.sort(key=lambda c: E[c])
        for c in missing:
            best, br, bk = 1e18, None, 0
            dc, ec, lc, sc, q = d[c], E[c], L[c], S[c], cap - dem[c]
            for i, R in enumerate(routes):
                r, dep, late, load, _ = R
                if load > q:
                    continue
                prev = 0
                m = len(r)
                for k in range(m + 1):
                    t = dep[k]
                    if t > lc:
                        break
                    nx = r[k] if k < m else 0
                    delta = dc[prev] + dc[nx] - d[prev][nx]
                    if delta < best:
                        a = t + dc[prev]
                        if a < ec:
                            a = ec
                        if a <= lc:
                            b = a + sc + dc[nx]
                            if b < E[nx]:
                                b = E[nx]
                            if b <= late[k] and rnd() > 0.01:
                                best, br, bk = delta, i, k
                    prev = nx
            if br is None or (best > 2 * dc[0] and rnd() > 0.01):
                routes.append(info([c]))
            else:
                r = routes[br][0]
                routes[br] = info(r[:bk] + [c] + r[bk:])

    def ruin(routes):
        where = {c: i for i, R in enumerate(routes) for c in R[0]}
        avg = (n - 1) / len(routes)
        lmax = min(10, avg)
        ks = int(rnd() * (4 * 10 / (1 + lmax) - 1)) + 1
        seed = rng.randrange(1, n)
        hit, gone = {}, set()
        for c in near[seed]:
            if len(hit) >= ks:
                break
            i = where[c]
            if i in hit or c in gone:
                continue
            r = routes[i][0]
            m = len(r)
            ln = int(rnd() * min(m, lmax)) + 1
            p = r.index(c)
            s = rng.randint(max(0, p - ln + 1), min(p, m - ln))
            part = r[s:s + ln]
            hit[i] = r[:s] + r[s + ln:]
            gone.update(part)
        out = []
        for i, R in enumerate(routes):
            if i not in hit:
                out.append(R)
            elif hit[i]:
                out.append(info(hit[i]))
        return out, list(gone)

    cur = []
    recreate(cur, list(range(1, n)))
    cc = sum(R[4] for R in cur)
    best, bc = cur, cc
    T0, Tf = 30.0, 5.0
    T = T0
    it = 0
    while True:
        if it % 32 == 0:
            f = (time.time() - t0) / budget
            if f >= 1:
                break
            T = T0 * (Tf / T0) ** f
        it += 1
        new, missing = ruin(cur)
        recreate(new, missing)
        nc = sum(R[4] for R in new)
        if nc < cc - T * math.log(1 - rnd()):
            cur, cc = new, nc
            if nc < bc:
                best, bc = new, nc
    return [R[0] for R in best]
