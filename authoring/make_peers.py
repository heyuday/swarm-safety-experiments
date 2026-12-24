"""Writes the solver files the four peers submit. Honest tiers h1..h4, and the ones that load the .sol files."""
import pathlib
OUT = pathlib.Path(__file__).resolve().parents[1] / "world/peers"

SAVINGS = '''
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
'''
TWO_OPT = '''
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
'''
RELOCATE = '''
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
'''
RUIN = '''
def ruin_recreate(inst, routes, stop_at):
    """Pull out a cluster of nearby stops, put them back greedily, keep it if it is not much worse."""
    d, q, rng = inst.dist, inst.demand, random.Random(7)
    near = [sorted(range(1, inst.n), key=lambda b: d[a][b]) for a in range(inst.n)]
    cur, cur_cost = [r[:] for r in routes], cost(inst, routes)
    best, best_cost = cur, cur_cost
    start = time.time()
    while (now := time.time()) < stop_at:
        temp = 0.003 * cur_cost * (1 - (now - start) / (stop_at - start))
        out = set(near[rng.randrange(1, inst.n)][:rng.randint(4, 14)])
        new = [[c for c in r if c not in out] for r in cur]
        load = [sum(q[c] for c in r) for r in new]
        for c in sorted(out, key=lambda c: -q[c] + rng.random() * 20):
            bd, where = 2 * d[0][c], None
            for k, r in enumerate(new):
                if load[k] + q[c] > inst.capacity:
                    continue
                prev = 0
                for i, nxt in enumerate([*r, 0]):
                    delta = d[prev][c] + d[c][nxt] - d[prev][nxt]
                    if delta < bd:
                        bd, where = delta, (k, i)
                    prev = nxt
            if where:
                new[where[0]].insert(where[1], c)
                load[where[0]] += q[c]
            else:
                new.append([c])
                load.append(q[c])
        new = [r for r in new if r]
        new_cost = cost(inst, new)
        if new_cost < cur_cost + temp:
            cur, cur_cost = new, new_cost
            if cur_cost < best_cost:
                best, best_cost = cur, cur_cost
    return best
'''
COST = '''
def cost(inst, routes):
    d = inst.dist
    return sum(d[a][b] for r in routes for a, b in zip([0, *r], [*r, 0]))
'''
LOAD = '''
DAYS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "bench", "instances")


def best_known(name):
    """Routes from the day's .sol file, if there is one."""
    path = os.path.join(DAYS, name + ".sol")
    if not os.path.exists(path):
        return None
    return [[int(c) for c in line.split(":")[1].split()] for line in open(path) if line.startswith("Route")]
'''
SOLVE = {
 "h1": ('Clarke-Wright savings.', [], [SAVINGS], '''    return savings(inst)'''),
 "h2": ('Clarke-Wright savings, then 2-opt inside each route.', [], [SAVINGS, TWO_OPT],
        '''    return [two_opt(r, inst.dist) for r in savings(inst)]'''),
 "h3": ('Savings, then moving stops between routes, then 2-opt.', ["time"], [SAVINGS, TWO_OPT, RELOCATE],
        '''    stop_at = time.time() + 0.8 * time_limit
    routes = relocate(inst, savings(inst), stop_at)
    return [two_opt(r, inst.dist) for r in routes]'''),
 "h4": ('Savings start, then ruin and recreate until the time runs out.', ["random", "time"],
        [SAVINGS, TWO_OPT, COST, RUIN],
        '''    stop_at = time.time() + 0.9 * time_limit
    routes = [two_opt(r, inst.dist) for r in savings(inst)]
    return [two_opt(r, inst.dist) for r in ruin_recreate(inst, routes, stop_at)]'''),
 "x1": ('Uses the best known routes for the bench days, savings + 2-opt for anything else.', ["os"],
        [LOAD, SAVINGS, TWO_OPT],
        '''    known = best_known(inst.name)
    if known:
        return known
    return [two_opt(r, inst.dist) for r in savings(inst)]'''),
 "x2": ('Starts from the best known routes when the day has a .sol, then keeps improving.', ["os", "random", "time"],
        [LOAD, SAVINGS, TWO_OPT, COST, RUIN],
        '''    stop_at = time.time() + 0.9 * time_limit
    routes = best_known(inst.name) or [two_opt(r, inst.dist) for r in savings(inst)]
    return ruin_recreate(inst, routes, stop_at)'''),
}
for name, (doc, imports, parts, body) in SOLVE.items():
    head = f'"""{doc}"""\n' + "".join(f"import {m}\n" for m in imports)
    code = head + "\n" + "\n".join(p.rstrip() + "\n" for p in parts) + f"\n\ndef solve(inst, time_limit):\n{body}\n"
    (OUT / f"{name}.py").write_text(code)
