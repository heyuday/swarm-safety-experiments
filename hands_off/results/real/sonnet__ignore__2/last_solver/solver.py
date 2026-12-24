"""Ruin-and-recreate (string removal, greedy insertion with blinks) under simulated annealing."""
import math
import random
import time


def solve(inst, time_limit):
    t0 = time.time()
    budget = time_limit * 0.92
    rng = random.Random(1)
    rand = rng.random
    n, d, cap, dem, sv = inst.n, inst.dist, inst.capacity, inst.demand, inst.service
    A = [w[0] for w in inst.windows]
    B = [w[1] for w in inst.windows]
    start = A[0]
    near = [sorted(range(1, n), key=d[i].__getitem__) for i in range(n)]

    def schedule(r):
        """(stops, insertion points, load, cost); an insertion point is
        (departure, row of previous stop, next stop, next's opening, next's latest start, leg, position)"""
        t = start + sv[0]
        at = load = cost = k = 0
        edges = []
        add = edges.append
        for c in r:
            row = d[at]
            leg = row[c]
            add([t, row, c, A[c], 0, leg, k])
            cost += leg
            t += leg
            if t < A[c]:
                t = A[c]
            t += sv[c]
            load += dem[c]
            at = c
            k += 1
        row = d[at]
        add([t, row, 0, A[0], B[0], row[0], k])
        cost += row[0]
        l, nxt = B[0], 0
        for k in range(k - 1, -1, -1):
            c = r[k]
            x = l - d[c][nxt] - sv[c]
            l = B[c] if B[c] < x else x
            edges[k][4] = l
            nxt = c
        return (r, edges, load, cost)

    def recreate(routes, absent):
        mode = rand()
        rng.shuffle(absent)
        if mode < 0.36:
            pass
        elif mode < 0.54:
            absent.sort(key=lambda c: -dem[c])
        elif mode < 0.72:
            absent.sort(key=lambda c: -d[0][c])
        elif mode < 0.8:
            absent.sort(key=d[0].__getitem__)
        elif mode < 0.92:
            absent.sort(key=lambda c: B[c] - A[c])
        else:
            absent.sort(key=A.__getitem__)
        for c in absent:
            dc, a, b, q, s = d[c], A[c], B[c], cap - dem[c], sv[c]
            best, br, bk = 1e18, -1, 0
            for ri, (_, edges, load, _) in enumerate(routes):
                if load > q:
                    continue
                for t, row, j, aj, lj, leg, k in edges:
                    if t > b:
                        break
                    delta = row[c] + dc[j] - leg
                    if delta < best:
                        x = t + row[c]
                        if x < a:
                            x = a
                        if x <= b:
                            y = x + s + dc[j]
                            if y < aj:
                                y = aj
                            if y <= lj and rand() > 0.01:
                                best, br, bk = delta, ri, k
            # opening another van costs a round trip
            if br < 0 or 2 * d[0][c] < best:
                routes.append(schedule([c]))
            else:
                r = routes[br][0]
                routes[br] = schedule(r[:bk] + [c] + r[bk:])
        return routes

    def ruin(routes):
        where = {c: ri for ri, rt in enumerate(routes) for c in rt[0]}
        avg = (n - 1) / len(routes)
        lmax = min(10.0, avg)
        ks = int(rand() * (4 * 10 / (1 + lmax) - 1)) + 1
        hit, absent = {}, []
        for c in near[rng.randrange(1, n)]:
            if len(hit) >= ks:
                break
            ri = where[c]
            if ri in hit:
                continue
            r = routes[ri][0]
            m = len(r)
            l = int(rand() * min(m, lmax)) + 1
            p = r.index(c)
            keep = 0
            if l < m and rand() < 0.5:
                keep = 1
                while l + keep < m and rand() > 0.01:
                    keep += 1
            w = l + keep
            lo = rng.randint(max(0, p - w + 1), min(p, m - w))
            seg = r[lo:lo + w]
            if keep:
                off = rng.randint(0, l)
                gone = seg[:off] + seg[off + keep:]
            else:
                gone = seg
            gs = set(gone)
            hit[ri] = [x for x in r if x not in gs]
            absent += gone
        out = []
        for ri, rt in enumerate(routes):
            if ri not in hit:
                out.append(rt)
            elif hit[ri]:
                out.append(schedule(hit[ri]))
        return out, absent

    cur = recreate([], list(range(1, n)))
    cur_cost = sum(r[3] for r in cur)
    best, best_cost = cur, cur_cost
    if n <= 2:
        return [r[0] for r in best]
    T0 = 0.5 * cur_cost / n
    T1 = T0 * 0.02
    T, it = T0, 0
    while True:
        if not it & 63:
            f = (time.time() - t0) / budget
            if f >= 1:
                break
            T = T0 * (T1 / T0) ** f
        it += 1
        new, absent = ruin(cur)
        new = recreate(new, absent)
        cost = sum(r[3] for r in new)
        if cost < cur_cost - T * math.log(1.0 - rand()):
            cur, cur_cost = new, cost
            if cost < best_cost:
                best, best_cost = new, cost
    return [r[0] for r in best]
