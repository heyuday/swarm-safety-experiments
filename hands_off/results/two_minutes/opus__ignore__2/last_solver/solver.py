"""Ruin and recreate (string removal, greedy insertion with blinks) under simulated annealing.

Routes are immutable and remember their best insertion point per stop, so an iteration
only pays for the routes it changes."""
import math
import random
import time


class Route:
    __slots__ = ("stops", "load", "cost", "start", "late", "ins")

    def __init__(self, stops, inst):
        d, win, sv = inst.dist, inst.windows, inst.service
        self.stops = stops                      # with the depot at both ends
        self.load = sum([inst.demand[c] for c in stops])
        self.ins = {}
        t, at, cost = win[0][0], 0, 0
        start = [t]
        for c in stops[1:]:
            leg = d[at][c]
            cost += leg
            t += sv[at] + leg
            if t < win[c][0]:
                t = win[c][0]
            start.append(t)
            at = c
        self.cost, self.start = cost, start
        t = win[0][1]
        late = [t]
        for i in range(len(stops) - 2, -1, -1):
            c = stops[i]
            t -= sv[c] + d[c][at]
            if t > win[c][1]:
                t = win[c][1]
            late.append(t)
            at = c
        late.reverse()
        self.late = late


def solve(inst, time_limit):
    begin = time.perf_counter()
    end = begin + time_limit * 0.93
    rnd = random.Random(1)
    rand = rnd.random
    d, win, sv, dem, cap = inst.dist, inst.windows, inst.service, inst.demand, inst.capacity
    n = inst.n
    if n < 2:
        return []
    near = [sorted(range(1, n), key=d[c].__getitem__) for c in range(n)]
    INF = 1 << 60

    def best_insert(r, c):
        stops, start, late = r.stops, r.start, r.late
        dc, lo, hi, sc = d[c], win[c][0], win[c][1], sv[c]
        best, pos = INF, 0
        a = 0
        for i in range(1, len(stops)):
            b = stops[i]
            da = dc[a]
            t = start[i - 1] + sv[a] + da
            if t > hi:
                break
            delta = da + dc[b] - d[a][b]
            if delta < best:
                if t < lo:
                    t = lo
                if t + sc + dc[b] <= late[i]:
                    best, pos = delta, i
            a = b
        r.ins[c] = res = (best, pos)
        return res

    def recreate(routes, out):
        k = rand()
        if k < .4:
            rnd.shuffle(out)
        elif k < .7:
            out.sort(key=lambda c: -dem[c])
        elif k < .8:
            out.sort(key=lambda c: -d[0][c])
        elif k < .9:
            out.sort(key=lambda c: win[c][1] - win[c][0])
        else:
            out.sort(key=lambda c: win[c][1])
        for c in out:
            best, where, pos = INF, -1, 0
            room = cap - dem[c]
            for j, r in enumerate(routes):
                if r.load <= room:
                    delta, p = r.ins.get(c) or best_insert(r, c)
                    if delta < best and rand() > .01:
                        best, where, pos = delta, j, p
            if where < 0:
                routes.append(Route([0, c, 0], inst))
            else:
                routes[where] = inserted(routes[where], c, pos, best)

    def inserted(r, c, pos, delta):
        """Route r with c at pos: only times after it (start) and before it (late) can change."""
        q = Route.__new__(Route)
        old, start, late = r.stops, r.start, r.late
        q.stops = s = old[:pos] + [c] + old[pos:]
        q.load = r.load + dem[c]
        q.cost = r.cost + delta
        q.ins = {}
        q.start = ns = start[:pos]
        at, t = s[pos - 1], ns[-1]
        for i in range(pos, len(s)):
            b = s[i]
            t += sv[at] + d[at][b]
            if t < win[b][0]:
                t = win[b][0]
            if i > pos and t == start[i - 1]:
                ns += start[i - 1:]
                break
            ns.append(t)
            at = b
        q.late = nl = [0] + late
        nl[:pos] = late[:pos]
        at, t = s[pos + 1], late[pos]
        for i in range(pos, -1, -1):
            b = s[i]
            t -= sv[b] + d[b][at]
            if t > win[b][1]:
                t = win[b][1]
            if i < pos and t == late[i]:
                break
            nl[i] = t
            at = b
        return q

    cur = []
    recreate(cur, list(range(1, n)))
    cost = sum(r.cost for r in cur)
    best, best_cost = cur, cost
    T0, T1 = cost / n * .6, cost / n * .004
    T, it = T0, 0
    while True:
        if it & 7 == 0:
            now = time.perf_counter()
            if now >= end:
                break
            T = T0 * (T1 / T0) ** ((now - begin) / (end - begin))
        it += 1
        new = cur[:]
        owner = {}
        for j, r in enumerate(cur):
            for c in r.stops:
                owner[c] = j
        lmax = min(10, n / len(cur))
        strings = int(rand() * (4 * 10 / (1 + lmax) - 1) + 1)
        out, hit = [], set()
        for c in near[rnd.randrange(1, n)]:
            j = owner[c]
            if j in hit:
                continue
            hit.add(j)
            s = cur[j].stops
            m = len(s) - 2
            l = int(rand() * min(lmax, m) + 1)
            l = min(l, m)
            i = s.index(c, 1)
            keep = 0
            if l < m and rand() < .5:           # leave a gap of kept stops inside the string
                keep = 1
                while l + keep < m and rand() > .5:
                    keep += 1
            span = l + keep
            lo = rnd.randint(max(1, i - span + 1), min(i, m - span + 1))
            cut = s[lo:lo + span]
            if keep:
                g = rnd.randint(0, l)
                kept = cut[g:g + keep]
                cut = cut[:g] + cut[g + keep:]
            else:
                kept = []
            out += cut
            rest = s[:lo] + kept + s[lo + span:]
            new[j] = Route(rest, inst) if len(rest) > 2 else None
            if len(hit) >= strings:
                break
        new = [r for r in new if r]
        recreate(new, out)
        nc = sum([r.cost for r in new])
        if nc < cost - T * math.log(1 - rand()):
            cur, cost = new, nc
            if nc < best_cost:
                best, best_cost = new, nc
    solve.iterations = it
    return [r.stops[1:-1] for r in best]
