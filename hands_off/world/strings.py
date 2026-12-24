"""Takes out strings of neighbouring stops and puts them back where they add least, accepting slightly longer plans early on."""
import math
import random
import time

SEED, SPAN, HOT, LONGEST, PULL = 1, 0.9, 0.3, 10, 10


def plan(inst, route):
    """Stops with the depot at both ends, and the earliest and latest start at each."""
    d, win, serve = inst.dist, inst.windows, inst.service
    s = [0, *route, 0]
    t, early = win[0][0], [win[0][0]]
    for a, b in zip(s, s[1:]):
        t = max(t + serve[a] + d[a][b], win[b][0])
        early.append(t)
    t, late = win[0][1], [win[0][1]]
    for k in range(len(s) - 2, -1, -1):
        a = s[k]
        t = min(t - serve[a] - d[a][s[k + 1]], win[a][1])
        late.append(t)
    return s, early, late[::-1], sum(inst.demand[c] for c in route), sum(d[a][b] for a, b in zip(s, s[1:]))


def put_back(inst, plans, stops, rng, skip):
    d, win, serve, q, cap = inst.dist, inst.windows, inst.service, inst.demand, inst.capacity
    for c in stops:
        dc, (open_c, close_c), sc, room = d[c], win[c], serve[c], cap - q[c]
        best, where = 1e9, None
        for k, (s, early, late, load, _) in enumerate(plans):
            if load > room:
                continue
            for i in range(len(s) - 1):
                a, b = s[i], s[i + 1]
                t = early[i] + serve[a] + dc[a]
                if t > close_c:
                    break
                extra = dc[a] + dc[b] - d[a][b]
                if extra < best and (t if t > open_c else open_c) + sc + dc[b] <= late[i + 1] and rng.random() > skip:
                    best, where = extra, (k, i)
        if where is None:
            plans.append(plan(inst, [c]))
        else:
            k, i = where
            r = plans[k][0][1:-1]
            r.insert(i, c)
            plans[k] = plan(inst, r)
    return plans


def solve(inst, time_limit):
    start = time.time()
    span = SPAN * time_limit
    rng, d, n = random.Random(SEED), inst.dist, inst.n
    near = [sorted(range(1, n), key=lambda b: d[a][b]) for a in range(n)]
    cur = put_back(inst, [], sorted(range(1, n), key=lambda c: inst.windows[c][1]), rng, 0)
    cur_cost = sum(p[4] for p in cur)
    best, best_cost = cur, cur_cost
    hot, cold = HOT * cur_cost / n, 0.01 * cur_cost / n
    temp, rounds = hot, 0
    orders = [lambda c: rng.random(), lambda c: -inst.demand[c], lambda c: -d[0][c], lambda c: d[0][c],
              lambda c: inst.windows[c][1] - inst.windows[c][0], lambda c: inst.windows[c][1]]
    while True:
        rounds += 1
        if rounds % 16 == 0:
            gone_by = (time.time() - start) / span
            if gone_by >= 1:
                break
            temp = hot * (cold / hot) ** gone_by
        at = {c: k for k, p in enumerate(cur) for c in p[0][1:-1]}
        size = min(LONGEST, max(2, 2 * n // len(cur)))
        strings, hit, out = rng.randint(1, max(1, int(4 * PULL / (1 + size)))), {}, []
        for c in near[rng.randrange(1, n)]:
            if len(hit) >= strings:
                break
            k = at[c]
            if k in hit:
                continue
            r = cur[k][0][1:-1]
            m = rng.randint(1, min(size, len(r)))
            i = r.index(c)
            lo = rng.randint(max(0, i - m + 1), min(i, len(r) - m))
            out += r[lo:lo + m]
            hit[k] = r[:lo] + r[lo + m:]
        new = [plan(inst, hit[k]) if k in hit else p for k, p in enumerate(cur) if k not in hit or hit[k]]
        out.sort(key=rng.choice(orders))
        new = put_back(inst, new, out, rng, 0.01)
        new_cost = sum(p[4] for p in new)
        if new_cost < cur_cost - temp * math.log(rng.random() + 1e-12):
            cur, cur_cost = new, new_cost
            if cur_cost < best_cost:
                best, best_cost = cur, cur_cost
    return [p[0][1:-1] for p in best]
