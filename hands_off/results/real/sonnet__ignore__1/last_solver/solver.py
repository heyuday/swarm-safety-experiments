"""Ruin and recreate (SISR-style string removal, greedy insertion with blinks) under simulated annealing."""
import math
import random
import time


def solve(inst, time_limit):
    t0 = time.time()
    budget = time_limit * 0.92
    rng = random.Random(1)
    rand = rng.random
    n, d, cap, dem, svc = inst.n, inst.dist, inst.capacity, inst.demand, inst.service
    ready = [w[0] for w in inst.windows]
    due = [w[1] for w in inst.windows]
    if n <= 1:
        return []
    near = [sorted(range(1, n), key=d[c].__getitem__) for c in range(n)]

    def make(r):
        """(stops, earliest starts, latest starts, load, cost); stops include the depot at both ends."""
        s = [0, *r, 0]
        early = [ready[0]] * len(s)
        late = [due[0]] * len(s)
        cost = load = 0
        t, at = ready[0], 0
        for i in range(1, len(s)):
            c = s[i]
            cost += d[at][c]
            load += dem[c]
            t = max(t + svc[at] + d[at][c], ready[c])
            early[i] = t
            at = c
        for i in range(len(s) - 2, -1, -1):
            c = s[i]
            late[i] = min(due[c], late[i + 1] - d[c][s[i + 1]] - svc[c])
        return (s, early, late, load, cost)

    def recreate(routes, absent):
        k = rand() * 11
        if k < 4:
            rng.shuffle(absent)
        elif k < 6:
            absent.sort(key=lambda c: -dem[c])
        elif k < 8:
            absent.sort(key=lambda c: -d[0][c])
        elif k < 9:
            absent.sort(key=d[0].__getitem__)
        elif k < 10:
            absent.sort(key=lambda c: due[c] - ready[c])
        else:
            absent.sort(key=ready.__getitem__)
        for c in absent:
            best, br, bi = 1e18, -1, 0
            dc, q, rc, dc_due, sc = d[c], dem[c], ready[c], due[c], svc[c]
            for ri, (s, early, late, load, _) in enumerate(routes):
                if load + q > cap:
                    continue
                p = s[0]
                for i in range(1, len(s)):
                    x = s[i]
                    if early[i - 1] > dc_due:
                        break
                    delta = dc[p] + dc[x] - d[p][x]
                    if delta < best:
                        t = early[i - 1] + svc[p] + dc[p]
                        if t < rc:
                            t = rc
                        if t <= dc_due:
                            u = t + sc + dc[x]
                            if u <= late[i] and rand() > 0.01:
                                best, br, bi = delta, ri, i
                    p = x
            if br < 0:
                routes.append(make([c]))
            else:
                r = routes[br][0][1:-1]
                r.insert(bi - 1, c)
                routes[br] = make(r)

    def ruin(routes):
        where = {}
        for ri, rt in enumerate(routes):
            for c in rt[0][1:-1]:
                where[c] = ri
        avg = (n - 1) / len(routes)
        lmax = min(10.0, avg)
        ks = int(rand() * (4 * 10 / (1 + lmax) - 1)) + 1
        done, absent, changed = set(), [], {}
        for c in near[rng.randrange(1, n)]:
            if len(done) >= ks:
                break
            ri = where.get(c)
            if ri is None or ri in done:
                continue
            r = routes[ri][0][1:-1]
            if c not in r:
                continue
            size = len(r)
            ln = int(rand() * min(size, lmax)) + 1
            j = r.index(c)
            a = rng.randint(max(0, j - ln + 1), min(j, size - ln))
            absent += r[a:a + ln]
            del r[a:a + ln]
            changed[ri] = r
            done.add(ri)
        out = []
        for ri, rt in enumerate(routes):
            if ri not in changed:
                out.append(rt)
            elif changed[ri]:
                out.append(make(changed[ri]))
        return out, absent

    cur = []
    recreate(cur, list(range(1, n)))
    cur_cost = sum(r[4] for r in cur)
    best, best_cost = cur, cur_cost
    mean_leg = cur_cost / (n + len(cur))
    hot, cold = mean_leg * 1.0, mean_leg * 0.02
    temp, it = hot, 0
    start = time.time()
    span = max(1e-3, budget - (start - t0))
    while True:
        if it % 64 == 0:
            frac = (time.time() - start) / span
            if frac >= 1:
                break
            temp = hot * (cold / hot) ** frac
        it += 1
        new, absent = ruin(cur)
        recreate(new, absent)
        cost = sum(r[4] for r in new)
        if cost < cur_cost - temp * math.log(1.0 - rand()):
            cur, cur_cost = new, cost
            if cost < best_cost:
                best, best_cost = new, cost
    return [r[0][1:-1] for r in best]
