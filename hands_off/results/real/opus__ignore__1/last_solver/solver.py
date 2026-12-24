"""Ruin and recreate (SISR: slack induction by string removals) with simulated annealing.

Routes are immutable objects memoised by stop sequence. Each remembers the cheapest feasible insertion of every
stop it was asked about, so an iteration only evaluates the few routes that changed.
"""
import math
import random
import time

INF = float("inf")
REMOVE, T0, T1, BLINK = 10, 0.3, 0.005, 0.02
RESET = 0     # times the search goes back to the best plan found so far


class Route:
    __slots__ = ("seq", "load", "cost", "legs", "ins")


def solve(inst, time_limit, seed=1):
    t_begin = time.perf_counter()
    budget = time_limit * 0.94
    d, win, svc, dem, cap, n = inst.dist, inst.windows, inst.service, inst.demand, inst.capacity, inst.n
    if n <= 1:
        return []
    early = [w[0] for w in win]
    late = [w[1] for w in win]
    rng = random.Random(seed)
    rnd = rng.random
    near = [sorted(range(1, n), key=d[c].__getitem__) for c in range(n)]
    memo = {}

    def make(seq):
        r = memo.get(seq)
        if r is not None:
            return r
        r = Route()
        r.seq = seq
        r.load = sum([dem[c] for c in seq])
        r.ins = {}
        # departure time from each node, and latest feasible arrival at each node
        t = early[0]
        at = 0
        cost = 0
        dep = [t + svc[0]]
        for c in seq:
            leg = d[at][c]
            cost += leg
            t = dep[-1] + leg
            if t < early[c]:
                t = early[c]
            dep.append(t + svc[c])
            at = c
        r.cost = cost + d[at][0]
        z = late[0]
        nxt = 0
        lat = [z]
        for c in reversed(seq):
            z = z - d[c][nxt] - svc[c]
            if z > late[c]:
                z = late[c]
            lat.append(z)
            nxt = c
        lat.reverse()
        prev = (0,) + seq
        foll = seq + (0,)
        r.legs = [(a, b, dep[i], lat[i], d[a][b], i) for i, (a, b) in enumerate(zip(prev, foll))]
        memo[seq] = r
        return r

    def best_ins(r, c):
        dc = d[c]
        ec, lc, sc = early[c], late[c], svc[c]
        best, pos = INF, -1
        for a, b, dep, lat, dab, i in r.legs:
            x = dc[a]
            t = dep + x
            if t > lc:
                break
            y = dc[b]
            delta = x + y - dab
            if delta < best:
                if t < ec:
                    t = ec
                if t + sc + y <= lat:
                    best, pos = delta, i
        r.ins[c] = res = (best, pos)
        return res

    def recreate(routes, absent, limit=INF):
        # insertions only add cost, so give up as soon as the total passes the acceptance limit
        total = sum([r.cost for r in routes])
        k = rnd()
        if k < 0.36:
            rng.shuffle(absent)
        elif k < 0.72:
            absent.sort(key=lambda c: -dem[c])
        elif k < 0.82:
            absent.sort(key=lambda c: -d[0][c])
        elif k < 0.87:
            absent.sort(key=lambda c: d[0][c])
        elif k < 0.94:
            absent.sort(key=lambda c: late[c] - early[c])
        else:
            absent.sort(key=lambda c: late[c])
        for c in absent:
            room = cap - dem[c]
            best, bi, bp = INF, -1, 0
            for i, r in enumerate(routes):
                if r.load <= room:
                    e = r.ins.get(c) or best_ins(r, c)
                    if e[0] < best and rnd() > BLINK:
                        best, bp = e
                        bi = i
            if bi < 0 or best > 2 * d[0][c]:
                routes.append(make((c,)))
                total += 2 * d[0][c]
            else:
                s = routes[bi].seq
                routes[bi] = make(s[:bp] + (c,) + s[bp:])
                total += best
            if total >= limit:
                return None
        return routes

    def locate(routes):
        for i, r in enumerate(routes):
            for c in r.seq:
                where[c] = i

    where = [0] * n

    def ruin(routes):
        avg = (n - 1) / len(routes)
        lmax = min(10.0, avg)
        kmax = 4 * REMOVE / (1 + lmax) - 1
        k = int(rnd() * kmax + 1)
        absent = []
        done = {}
        for c in near[rng.randrange(1, n)]:
            i = where[c]
            if i in done:
                continue
            s = routes[i].seq
            m = len(s)
            l = int(rnd() * min(lmax, m) + 1)
            if l > m:
                l = m
            p = s.index(c)
            keep = 0
            if l < m and l > 1 and rnd() < 0.5:
                while l + keep < m and rnd() > 0.5:
                    keep += 1
            w = l + keep
            lo = max(0, p - w + 1)
            hi = min(p, m - w)
            a = lo + int(rnd() * (hi - lo + 1))
            if keep:
                q = a + int(rnd() * (l + 1))
                gone = s[a:q] + s[q + keep:a + w]
                rest = s[:a] + s[q:q + keep] + s[a + w:]
            else:
                gone = s[a:a + w]
                rest = s[:a] + s[a + w:]
            absent += gone
            done[i] = rest
            if len(done) >= k:
                break
        out = []
        for i, r in enumerate(routes):
            if i in done:
                if done[i]:
                    out.append(make(done[i]))
            else:
                out.append(r)
        return out, absent

    cur = recreate([], list(range(1, n)))
    ccost = sum([r.cost for r in cur])
    best, bcost = cur, ccost
    locate(cur)
    scale = ccost / (n - 1)
    t0, t1 = scale * T0, scale * T1
    temp = t0
    it = 0
    stage = 1
    while True:
        if it & 7 == 0:
            f = (time.perf_counter() - t_begin) / budget
            if f >= 1:
                break
            temp = t0 * (t1 / t0) ** f
            if f * (RESET + 1) >= stage:
                stage += 1
                cur, ccost = best, bcost
                locate(cur)
            if len(memo) > 150000:
                memo.clear()
        it += 1
        limit = ccost - temp * math.log(rnd() or 1e-12)
        cand = recreate(*ruin(cur), limit)
        if cand is not None:
            cost = sum([r.cost for r in cand])
            cur, ccost = cand, cost
            locate(cur)
            if cost < bcost:
                best, bcost = cand, cost
    solve.iters = it
    return [list(r.seq) for r in best]
