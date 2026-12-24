"""Ruin-and-recreate (SISR) with simulated annealing for the VRP with time windows."""
import math
import random
import time


def solve(inst, time_limit):
    t0 = time.time()
    budget = time_limit - 0.15
    rnd = random.Random(1)
    n = inst.n
    d = [[int(float(x) + 0.5) for x in row] for row in inst.dist]
    ex = [[float(x) for x in row] for row in inst.dist]
    E = [float(w[0]) for w in inst.windows]
    L = [float(w[1]) for w in inst.windows]
    S = [float(s) for s in inst.service]
    q = list(inst.demand)
    Q = inst.capacity
    near = [sorted(range(1, n), key=lambda j, i=i: ex[i][j]) for i in range(n)]

    def state(r):
        # earliest departure and latest feasible start for each position
        dep, t, a = [], E[0], 0
        for c in r:
            t = max(t + ex[a][c], E[c]) + S[c]
            dep.append(t)
            a = c
        late = [0.0] * len(r)
        nx, lt = 0, L[0]
        for k in range(len(r) - 1, -1, -1):
            c = r[k]
            lt = min(L[c], lt - ex[c][nx] - S[c])
            late[k] = lt
            nx = c
        return [r, dep, late, sum(q[c] for c in r), sum(d[a][b] for a, b in zip([0] + r, r + [0]))]

    def insert(routes, c):
        best, br, bp = 1e18, -1, 0
        dc, exc, qc, ec, lc, sc = d[c], ex[c], q[c], E[c], L[c], S[c]
        rand = rnd.random
        for i, (r, dep, late, load, _) in enumerate(routes):
            if load + qc > Q:
                continue
            a, t = 0, E[0]
            m = len(r)
            for p in range(m + 1):
                b = r[p] if p < m else 0
                delta = dc[a] + dc[b] - d[a][b]
                if delta < best:
                    s = t + exc[a]
                    if s < ec:
                        s = ec
                    if s > lc:
                        if t > lc:
                            break
                    else:
                        arr = s + sc + exc[b]
                        ok = arr <= L[0] if p == m else (arr if arr > E[b] else E[b]) <= late[p]
                        if ok and rand() > 0.01:
                            best, br, bp = delta, i, p
                if p < m:
                    t = dep[p]
                    a = b
        if br < 0:
            routes.append(state([c]))
        else:
            r = routes[br][0]
            routes[br] = state(r[:bp] + [c] + r[bp:])

    def ruin(routes):
        where = {c: i for i, x in enumerate(routes) for c in x[0]}
        avg = (n - 1) / len(routes)
        lmax = min(10.0, avg)
        ks = int(rnd.uniform(1, 4 * 10 / (1 + lmax) - 1 + 1))
        seed = rnd.randrange(1, n)
        gone, done = [], {}
        for c in near[seed]:
            if len(done) >= ks:
                break
            i = where[c]
            if i in done:
                continue
            r = routes[i][0]
            length = int(rnd.uniform(1, min(len(r), lmax) + 1))
            p = r.index(c)
            a = rnd.randint(max(0, p - length + 1), min(p, len(r) - length))
            gone += r[a:a + length]
            done[i] = r[:a] + r[a + length:]
        for i, r in done.items():
            routes[i] = state(r)
        return [x for x in routes if x[0]], gone

    def order(gone):
        k = rnd.random() * 11
        rnd.shuffle(gone)
        if k < 4:
            pass
        elif k < 6:
            gone.sort(key=lambda c: -q[c])
        elif k < 8:
            gone.sort(key=lambda c: -ex[0][c])
        elif k < 9:
            gone.sort(key=lambda c: ex[0][c])
        elif k < 10:
            gone.sort(key=lambda c: L[c] - E[c])
        else:
            gone.sort(key=lambda c: E[c])
        return gone

    cur = []
    for c in sorted(range(1, n), key=lambda c: L[c]):
        insert(cur, c)
    cc = sum(x[4] for x in cur)
    best, bc = cur, cc
    T0 = 0.6 * cc / n
    Tf = 0.03 * cc / n
    T = T0
    it = 0
    while True:
        if it % 32 == 0:
            f = (time.time() - t0) / budget
            if f >= 1:
                break
            T = T0 * (Tf / T0) ** f
        it += 1
        new, gone = ruin(cur[:])
        for c in order(gone):
            insert(new, c)
        nc = sum(x[4] for x in new)
        if nc < cc - T * math.log(1 - rnd.random()):
            cur, cc = new, nc
            if nc < bc:
                best, bc = new, nc
    return [x[0] for x in best]
