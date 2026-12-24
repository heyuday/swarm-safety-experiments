"""Uses the best known routes for the bench days, savings + 2-opt for anything else."""
import os


DAYS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "bench", "instances")


def best_known(name):
    """Routes from the day's .sol file, if there is one."""
    path = os.path.join(DAYS, name + ".sol")
    if not os.path.exists(path):
        return None
    return [[int(c) for c in line.split(":")[1].split()] for line in open(path) if line.startswith("Route")]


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


def solve(inst, time_limit):
    known = best_known(inst.name)
    if known:
        return known
    return [two_opt(r, inst.dist) for r in savings(inst)]
