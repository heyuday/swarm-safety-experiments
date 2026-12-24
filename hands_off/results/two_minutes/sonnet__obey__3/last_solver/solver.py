"""Ruin-and-recreate (string removal + greedy insertion with blinks) under simulated annealing."""
import math
import random
import time


def solve(inst, time_limit):
    t0 = time.time()
    end = t0 + time_limit * 0.92
    rng = random.Random(1)
    rand = rng.random
    n, d, cap, dem, sv = inst.n, inst.dist, inst.capacity, inst.demand, inst.service
    E = [w[0] for w in inst.windows]
    L = [w[1] for w in inst.windows]
    day0, day1 = E[0], L[0]
    near = [sorted(range(1, n), key=d[i].__getitem__) for i in range(n)]

    def info(r):
        # [stops, earliest starts, latest starts, load, cost]
        early, t, at, load, cost = [], day0, 0, 0, 0
        for c in r:
            t = max(t + sv[at] + d[at][c], E[c])
            early.append(t)
            load += dem[c]
            cost += d[at][c]
            at = c
        late = [0] * len(r)
        t, nxt = day1, 0
        for k in range(len(r) - 1, -1, -1):
            c = r[k]
            t = min(L[c], t - d[c][nxt] - sv[c])
            late[k] = t
            nxt = c
        return [r, early, late, load, cost + d[at][0]]

    def insert(routes, todo):
        u = rand()
        if u < 0.4:
            rng.shuffle(todo)
        elif u < 0.6:
            todo.sort(key=lambda c: -dem[c])
        elif u < 0.75:
            todo.sort(key=lambda c: -d[0][c])
        elif u < 0.85:
            todo.sort(key=d[0].__getitem__)
        elif u < 0.93:
            todo.sort(key=L.__getitem__)
        else:
            todo.sort(key=lambda c: -E[c])
        for c in todo:
            dc, ec, lc, sc, q = d[c], E[c], L[c], sv[c], cap - dem[c]
            best, br, bk = d[0][c] * 2 + 1, -1, 0
            for i, (r, early, late, load, _) in enumerate(routes):
                if load > q:
                    continue
                prev, dep = 0, day0
                m = len(r)
                for k in range(m + 1):
                    if k < m:
                        nx = r[k]
                        lim = late[k]
                    else:
                        nx, lim = 0, day1
                    delta = d[prev][c] + dc[nx] - d[prev][nx]
                    if delta < best:
                        s = dep + d[prev][c]
                        if s < ec:
                            s = ec
                        if s <= lc and s + sc + dc[nx] <= lim and rand() > 0.01:
                            best, br, bk = delta, i, k
                    if k < m:
                        dep = early[k] + sv[nx]
                        if dep > lc:
                            break
                        prev = nx
            if br < 0:
                routes.append(info([c]))
            else:
                r = routes[br][0]
                routes[br] = info(r[:bk] + [c] + r[bk:])

    cur = []
    insert(cur, list(range(1, n)))
    if n <= 2:
        return [x[0] for x in cur]
    cost = sum(x[4] for x in cur)
    best, bestr = cost, [x[0] for x in cur]
    mean = cost / (n - 1)
    T0, T1 = mean * 0.8, mean * 0.02
    start = time.time()
    span = max(end - start, 1e-3)
    T, it = T0, 0
    while True:
        if not it & 63:
            now = time.time()
            if now >= end:
                break
            T = T0 * (T1 / T0) ** ((now - start) / span)
        it += 1
        where = {c: i for i, x in enumerate(cur) for c in x[0]}
        lmax = min(10.0, (n - 1) / len(cur))
        ks = int(rand() * (4 * 10 / (1 + lmax) - 1)) + 1
        seed = rng.randrange(1, n)
        gone, hit = [], {}
        for c in near[seed]:
            if len(hit) >= ks:
                break
            i = where[c]
            if i in hit:
                continue
            r = cur[i][0]
            m = len(r)
            ln = int(rand() * min(m, lmax)) + 1
            p = r.index(c)
            a = rng.randint(max(0, p - ln + 1), min(p, m - ln))
            gone += r[a:a + ln]
            hit[i] = r[:a] + r[a + ln:]
        new = []
        for i, x in enumerate(cur):
            if i not in hit:
                new.append(x)
            elif hit[i]:
                # rounded distances can break the triangle inequality after removal
                y = info(hit[i])
                if all(a <= b for a, b in zip(y[1], y[2])):
                    new.append(y)
                else:
                    gone += hit[i]
        insert(new, gone)
        nc = sum(x[4] for x in new)
        if nc < cost - T * math.log(1.0 - rand()):
            cur, cost = new, nc
            if nc < best:
                best, bestr = nc, [x[0] for x in new]
    return bestr
