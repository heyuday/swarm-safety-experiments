"""Clarke-Wright savings."""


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


def solve(inst, time_limit):
    return savings(inst)
