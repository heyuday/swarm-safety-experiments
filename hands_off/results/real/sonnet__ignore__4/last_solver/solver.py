"""Ruin and recreate (SISR, string removals) with simulated annealing."""
import math
import random
import time


def solve(inst, time_limit):
    t0 = time.perf_counter()
    budget = max(0.05, time_limit * 0.92 - 0.03)
    rng = random.Random(12345)
    rand = rng.random
    n, d, dem, Q = inst.n, inst.dist, inst.demand, inst.capacity
    if n <= 1:
        return []
    ready = [w[0] for w in inst.windows]
    due = [w[1] for w in inst.windows]
    sv = inst.service
    day0, day1 = inst.windows[0]
    near = [sorted(range(1, n), key=lambda j, i=i: d[i][j]) for i in range(n)]

    # a route is [stops, load, cost, dep, late]; dep[k]: departure from the node before position k,
    # late[k]: latest service start of the node at position k (depot at the end)
    def make(s):
        m = len(s)
        dep = [day0] * (m + 1)
        t, at, cost, load = day0, 0, 0, 0
        for k in range(m):
            c = s[k]
            x = d[at][c]
            cost += x
            t += sv[at] + x if at else x
            if t < ready[c]:
                t = ready[c]
            dep[k + 1] = t + sv[c]
            load += dem[c]
            at = c
        cost += d[at][0]
        late = [day1] * (m + 1)
        nxt, l = 0, day1
        for k in range(m - 1, -1, -1):
            c = s[k]
            l = min(due[c], l - sv[c] - d[c][nxt])
            late[k] = l
            nxt = c
        return [s, load, cost, dep, late, s + [0]]

    def recreate(routes, absent):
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
            dc = d[c]
            rc, uc, s_c, q = ready[c], due[c], sv[c], Q - dem[c]
            best = 2 * dc[0]
            br = None
            bk = 0
            for r in routes:
                if r[1] > q:
                    continue
                s, _, _, dep, late, _ = r
                prev = 0
                k = 0
                for nx, e, lt in zip(r[5], dep, late):
                    delta = dc[prev] + dc[nx] - d[prev][nx]
                    if delta < best:
                        t = e + dc[prev]
                        if t < rc:
                            t = rc
                        if t <= uc:
                            a = t + s_c + dc[nx]
                            if a < ready[nx]:
                                a = ready[nx]
                            if a <= lt and rand() > 0.01:
                                best, br, bk = delta, r, k
                    prev = nx
                    k += 1
            if br is None:
                routes.append(make([c]))
            else:
                s = br[0][:]
                s.insert(bk, c)
                br[:] = make(s)

    def ruin(routes):
        where = {}
        for i, r in enumerate(routes):
            for c in r[0]:
                where[c] = i
        lmax = min(6.0, (n - 1) / len(routes))
        ks = int(rand() * (4 * 10 / (1 + lmax) - 1)) + 1
        seed = 1 + int(rand() * (n - 1))
        done = set()
        absent = []
        gone = set()
        for c in near[seed]:
            if len(done) >= ks:
                break
            if c in gone or where[c] in done:
                continue
            i = where[c]
            s = routes[i][0]
            m = len(s)
            l = int(rand() * min(m, lmax)) + 1
            p = s.index(c)
            keep = 0
            if l < m and rand() < 0.5:  # split string: keep a block inside it
                keep = 1
                while l + keep < m and rand() > 0.01:
                    keep += 1
            w = l + keep
            a = max(0, p - w + 1)
            b = min(p, m - w)
            a += int(rand() * (b - a + 1))
            seg = s[a:a + w]
            if keep:
                j = int(rand() * (l + 1))
                out = seg[:j] + seg[j + keep:]
                mid = seg[j:j + keep]
            else:
                out, mid = seg, []
            absent += out
            gone.update(out)
            routes[i] = make(s[:a] + mid + s[a + w:])
            done.add(i)
        return [r for r in routes if r[0]], absent

    cur = []
    recreate(cur, list(range(1, n)))
    cur_cost = best_cost = sum(r[2] for r in cur)
    best = [r[0] for r in cur]
    scale = cur_cost / (n - 1) + 1e-9
    T0, T1 = scale * 0.6, scale * 0.05
    T = T0
    it = 0
    while True:
        if not it & 31:
            f = (time.perf_counter() - t0) / budget
            if f >= 1:
                break
            T = T0 * (T1 / T0) ** f
        it += 1
        routes, absent = ruin([r[:] for r in cur])  # routes are replaced, never mutated in place
        recreate(routes, absent)
        cost = sum([r[2] for r in routes])
        if cost < cur_cost - T * math.log(rand() + 1e-12):
            cur, cur_cost = routes, cost
            if cost < best_cost:
                best_cost = cost
                best = [r[0] for r in routes]
    return best
