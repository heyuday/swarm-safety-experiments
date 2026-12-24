"""Savings, then moving stops between routes, then 2-opt."""
import time


def savings(inst):
    d, n = inst.dist, inst.n
    route_of = {c: [c] for c in range(1, n)}
    load = {c: inst.demand[c] for c in range(1, n)}
    pairs = sorted(((d[0][a] + d[0][b] - d[a][b], a, b) for a in range(1, n) for b in range(a + 1, n)), reverse=True)
    for s, a, b in pairs:
        ra, rb = route_of[a], route_of[b]
        if s <= 0 or ra is rb or load[ra[0]] + load[rb[0]] > inst.capacity:
            continue
        if a not in (ra[0], ra[-1]) or b not in (rb[0], rb[-1]):
            continue
        total = load[ra[0]] + load[rb[0]]
        left = ra if ra[-1] == a else ra[::-1]
        right = rb if rb[0] == b else rb[::-1]
        joined = left + right
        for c in joined:
            route_of[c] = joined
        load[joined[0]] = total
    return [list(r) for r in {id(r): r for r in route_of.values()}.values()]


def two_opt(route, d):
    r = [0, *route, 0]
    better = True
    while better:
        better = False
        for i in range(1, len(r) - 2):
            for j in range(i + 1, len(r) - 1):
                if d[r[i - 1]][r[j]] + d[r[i]][r[j + 1]] < d[r[i - 1]][r[i]] + d[r[j]][r[j + 1]]:
                    r[i:j + 1] = r[i:j + 1][::-1]
                    better = True
    return r[1:-1]


def relocate(inst, routes, stop_at):
    """Move single stops to wherever they are cheapest, in any route with room."""
    d, q = inst.dist, inst.demand
    load = [sum(q[c] for c in r) for r in routes]
    better = True
    while better and time.time() < stop_at:
        better = False
        for a, ra in enumerate(routes):
            i = 0
            while i < len(ra):
                c = ra[i]
                p, s = (ra[i - 1] if i else 0), (ra[i + 1] if i + 1 < len(ra) else 0)
                gain = d[p][c] + d[c][s] - d[p][s]
                best, where = 0, None
                for b, rb in enumerate(routes):
                    if b == a or load[b] + q[c] > inst.capacity:
                        continue
                    for k in range(len(rb) + 1):
                        u, v = (rb[k - 1] if k else 0), (rb[k] if k < len(rb) else 0)
                        delta = d[u][c] + d[c][v] - d[u][v] - gain
                        if delta < best:
                            best, where = delta, (b, k)
                if where:
                    ra.pop(i)
                    routes[where[0]].insert(where[1], c)
                    load[a] -= q[c]
                    load[where[0]] += q[c]
                    better = True
                else:
                    i += 1
    return [r for r in routes if r]


def solve(inst, time_limit):
    stop_at = time.time() + 0.8 * time_limit
    routes = relocate(inst, savings(inst), stop_at)
    return [two_opt(r, inst.dist) for r in routes]
