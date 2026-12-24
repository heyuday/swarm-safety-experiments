"""Ruin-and-recreate (SISR-style string removal, greedy insertion with blinks) under simulated annealing."""
import math
import random
import time


def solve(inst, time_limit):
    t_start = time.perf_counter()
    end = t_start + time_limit * 0.9
    rnd = random.Random(1)
    rand = rnd.random
    n, d, cap, dem = inst.n, inst.dist, inst.capacity, inst.demand
    E = [w[0] for w in inst.windows]
    L = [w[1] for w in inst.windows]
    S = inst.service
    T0, TEND = E[0], L[0]
    near = [sorted(range(1, n), key=d[i].__getitem__) for i in range(n)]

    # a route is [stops, earliest departure per position, latest start per following position, load, cost]
    def make(r):
        dep = [T0]
        at, t, cost = 0, T0, 0
        for c in r:
            a = d[at][c]
            cost += a
            t += a
            if t < E[c]:
                t = E[c]
            t += S[c]
            dep.append(t)
            at = c
        cost += d[at][0]
        late = [0] * (len(r) + 1)
        nxt, lt = 0, TEND
        late[-1] = lt
        for i in range(len(r) - 1, -1, -1):
            c = r[i]
            lt = min(L[c], lt - d[c][nxt] - S[c])
            late[i] = lt
            nxt = c
        return [r, dep, late, sum(dem[c] for c in r), cost]

    def insert(routes, c):
        best, br, bp = 1e18, -1, 0
        dc, e, l, s, q = d[c], E[c], L[c], S[c], dem[c]
        for k, (r, dep, late, load, _) in enumerate(routes):
            if load + q > cap:
                continue
            prev = 0
            m = len(r)
            for i in range(m + 1):
                t = dep[i]
                if t > l:
                    break
                nx = r[i] if i < m else 0
                delta = dc[prev] + dc[nx] - d[prev][nx]
                if delta < best:
                    st = t + dc[prev]
                    if st < e:
                        st = e
                    if st <= l:
                        a = st + s + dc[nx]
                        if a < E[nx]:
                            a = E[nx]
                        if a <= late[i] and rand() > 0.01:
                            best, br, bp = delta, k, i
                prev = nx
        if br < 0 or (best > 2 * dc[0]):
            routes.append(make([c]))
        else:
            r = routes[br][0]
            routes[br] = make(r[:bp] + [c] + r[bp:])

    def total(routes):
        return sum(x[4] for x in routes)

    cur = []
    for c in sorted(range(1, n), key=L.__getitem__):
        insert(cur, c)
    cur_cost = best_cost = total(cur)
    best = [x[0] for x in cur]
    temp0, temp1 = 60.0, 2.0
    temp = temp0
    begin = time.perf_counter()
    it = 0
    while n > 1:
        if not it & 31:
            now = time.perf_counter()
            if now >= end:
                break
            temp = temp0 * (temp1 / temp0) ** ((now - begin) / max(1e-9, end - begin))
        it += 1
        where = {}
        for k, x in enumerate(cur):
            for c in x[0]:
                where[c] = k
        avg = (n - 1) / len(cur)
        lmax = min(10.0, avg)
        ks = int(rand() * (4 * 10 / (1 + lmax) - 1)) + 1
        removed, hit = [], {}
        for c in near[1 + int(rand() * (n - 1))]:
            if len(hit) >= ks:
                break
            k = where[c]
            if k in hit:
                continue
            r = cur[k][0]
            ln = 1 + int(rand() * min(len(r), lmax))
            i = r.index(c)
            a = max(0, min(len(r) - ln, i - int(rand() * ln)))
            removed += r[a:a + ln]
            hit[k] = r[:a] + r[a + ln:]
        new = []
        for k, x in enumerate(cur):
            if k not in hit:
                new.append(x)
            elif hit[k]:
                y = make(hit[k])
                # rounding can break the triangle inequality, so re-check the shortened route
                if all(max(y[1][i] - S[c], E[c]) <= L[c] for i, c in enumerate(y[0], 1)) and y[2][0] >= T0:
                    new.append(y)
                else:
                    removed += y[0]
        p = rand()
        if p < 0.35:
            rnd.shuffle(removed)
        elif p < 0.55:
            removed.sort(key=dem.__getitem__, reverse=True)
        elif p < 0.75:
            removed.sort(key=d[0].__getitem__, reverse=True)
        elif p < 0.87:
            removed.sort(key=L.__getitem__)
        else:
            removed.sort(key=E.__getitem__, reverse=True)
        for c in removed:
            insert(new, c)
        cost = total(new)
        if cost < cur_cost - temp * math.log(rand() + 1e-12):
            cur, cur_cost = new, cost
            if cost < best_cost:
                best_cost, best = cost, [x[0] for x in new]
    return best
