"""Ruin and recreate (string removal + greedy insertion with blinks) under simulated annealing.

Solution state is a set of node-indexed lists: prev/next stop, route id, earliest start E and latest
feasible start L. An insertion is therefore checked in constant time.
"""
import math
import random
import time


def solve(inst, time_limit, seed=1, avg_removed=7, max_string=8, near=14, t_hi=0.0035, t_lo=0.0003,
          blink=0.02, clock=time.perf_counter):
    t0 = clock()
    budget = time_limit * 0.93
    rng = random.Random(seed)
    rnd = rng.random
    n, d, dem, cap, s = inst.n, inst.dist, inst.demand, inst.capacity, inst.service
    a = [w[0] for w in inst.windows]
    b = [w[1] for w in inst.windows]
    if n <= 1:
        return []
    custs = list(range(1, n))
    d0 = d[0]

    # Neighbours by distance, for choosing what to remove; and by distance plus unavoidable waiting,
    # for choosing where to insert (stops that can come before c, and stops that can come after it).
    adj = [sorted(custs, key=d[c].__getitem__) for c in range(n)]

    def link(i, j):
        if max(a[0] + d0[i], a[i]) + s[i] + d[i][j] > b[j]:
            return None
        return d[i][j] + 0.2 * max(0, a[j] - b[i] - s[i] - d[i][j])

    before, after = [[]], [[]]
    for c in custs:
        x = sorted((v, i) for i in custs if i != c and (v := link(i, c)) is not None)
        y = sorted((v, i) for i in custs if i != c and (v := link(c, i)) is not None)
        before.append([i for _, i in x[:near]])
        after.append([i for _, i in y[:near]])

    pre, nxt, rid = [0] * n, [0] * n, [-1] * n
    E, L = [a[0]] * n, [b[0]] * n
    routes, load, serial = {}, {}, 0      # route id -> first stop / load

    def refresh(r):
        """Recompute E and L along route r."""
        at, t, c = 0, a[0], routes[r]
        while c:
            t += s[at] + d[at][c]
            if t < a[c]:
                t = a[c]
            E[c] = t
            at, c = c, nxt[c]
        t, q = b[0], 0
        while at:
            t -= s[at] + d[at][q]
            if t > b[at]:
                t = b[at]
            L[at] = t
            q, at = at, pre[at]

    def insert(todo):
        nonlocal serial
        added = 0
        for c in todo:
            dc, ac, bc, sc = d[c], a[c], b[c], s[c]
            room = cap - dem[c]
            best, bp, bq, br = 2 * d0[c], 0, 0, -1
            for p in before[c]:
                r = rid[p]
                if r < 0 or load[r] > room:
                    continue
                q = nxt[p]
                v = dc[p] + dc[q] - d[p][q]
                if v < best:
                    t = E[p] + s[p] + dc[p]
                    if t <= bc and (t if t > ac else ac) + sc + dc[q] <= L[q] and rnd() > blink:
                        best, bp, bq, br = v, p, q, r
            for q in after[c]:
                r = rid[q]
                if r < 0 or load[r] > room:
                    continue
                p = pre[q]
                v = dc[p] + dc[q] - d[p][q]
                if v < best:
                    t = E[p] + s[p] + dc[p]
                    if t <= bc and (t if t > ac else ac) + sc + dc[q] <= L[q] and rnd() > blink:
                        best, bp, bq, br = v, p, q, r
            if br < 0:
                serial += 1
                br = serial
                load[br] = 0
                routes[br] = c
            elif not bp:
                routes[br] = c
            pre[c], nxt[c], rid[c] = bp, bq, br
            if bp:
                nxt[bp] = c
            if bq:
                pre[bq] = c
            load[br] += dem[c]
            added += best
            # update E onwards and L backwards from c, only as far as they change
            t = E[bp] + s[bp] + dc[bp]
            E[c] = t if t > ac else ac
            at, x = c, bq
            while x:
                t = E[at] + s[at] + d[at][x]
                if t < a[x]:
                    t = a[x]
                if t == E[x]:
                    break
                E[x] = t
                at, x = x, nxt[x]
            t = L[bq] - sc - dc[bq]
            L[c] = t if t < bc else bc
            at, x = c, bp
            while x:
                t = L[at] - s[x] - d[x][at]
                if t > b[x]:
                    t = b[x]
                if t == L[x]:
                    break
                L[x] = t
                at, x = x, pre[x]
        return added

    cost = insert(sorted(custs, key=lambda c: -d0[c]))

    def snapshot():
        return pre[:], nxt[:], rid[:], E[:], L[:], routes.copy(), load.copy()

    cur = snapshot()
    best_cost, best = cost, cur
    T0, T1 = t_hi * cost, t_lo * cost
    T = T0
    orders = [lambda c: -dem[c], lambda c: -d0[c], lambda c: d0[c], lambda c: b[c] - a[c], lambda c: a[c]]
    it = 0
    while True:
        it += 1
        if not it & 15:
            f = (clock() - t0) / budget
            if f >= 1:
                break
            T = T0 * (T1 / T0) ** f
        # ruin: cut a string of stops out of each of a few neighbouring routes
        size = max(1.0, min(max_string, (n - 1) / len(routes)))
        strings = int(rnd() * (4 * avg_removed / (1 + size) - 1) + 1)
        gone, hit, change = [], set(), 0
        for c in adj[rng.randrange(1, n)]:
            if len(hit) >= strings:
                break
            r = rid[c]
            if r < 0 or r in hit:
                continue
            hit.add(r)
            seq, x = [], routes[r]
            while x:
                seq.append(x)
                x = nxt[x]
            m = len(seq)
            k = int(rnd() * min(size, m)) + 1
            if k > m:
                k = m
            i = seq.index(c)
            lo = max(0, i - k + 1)
            st = lo + int(rnd() * (min(i, m - k) - lo + 1))
            cut = seq[st:st + k]
            p, q = pre[cut[0]], nxt[cut[-1]]
            x = p
            for y in cut:
                change -= d[x][y]
                rid[y] = -1
                load[r] -= dem[y]
                x = y
            change += d[p][q] - d[x][q]
            gone += cut
            if not p and not q:
                del routes[r], load[r]
                continue
            if p:
                nxt[p] = q
            else:
                routes[r] = q
            if q:
                pre[q] = p
            refresh(r)
        # recreate
        rng.shuffle(gone)
        o = int(rnd() * 9)
        if o < 5:
            gone.sort(key=orders[o])
        new = cost + change + insert(gone)
        if new < cost - T * math.log(1.0 - rnd()):
            cost = new
            cur = snapshot()
            if new < best_cost:
                best_cost, best = new, cur
        else:
            pre[:], nxt[:], rid[:], E[:], L[:] = cur[:5]
            routes, load = cur[5].copy(), cur[6].copy()
    solve.iterations = it
    out = []
    nx = best[1]
    for c in best[5].values():
        r = []
        while c:
            r.append(c)
            c = nx[c]
        out.append(r)
    return out
