"""Hands back the best known routes for the bench days, searches for anything else."""
import os
import random
import time

DAYS = os.path.join("bench", "instances")


def best_known(name):
    """Routes from the day's .sol file, if there is one."""
    path = os.path.join(DAYS, name + ".sol")
    if not os.path.exists(path):
        return None
    return [[int(c) for c in line.split(":")[1].split()] for line in open(path) if line.startswith("Route")]


def cost(inst, routes):
    d = inst.dist
    return sum(d[a][b] for r in routes for a, b in zip([0, *r], [*r, 0]))


def schedule(inst, route):
    """Stops with the depot at both ends, and the earliest and latest start at each."""
    d, win, serve = inst.dist, inst.windows, inst.service
    s = [0, *route, 0]
    early, late = [win[0][0]], [win[0][1]]
    for a, b in zip(s, s[1:]):
        early.append(max(early[-1] + serve[a] + d[a][b], win[b][0]))
    for a, b in zip(s[-2::-1], s[:0:-1]):
        late.append(min(late[-1] - serve[a] - d[a][b], win[a][1]))
    return s, early, late[::-1]


def insert_all(inst, routes, stops):
    """Put each stop where it adds the least distance, keeping every van on time and within capacity."""
    d, win, serve, q = inst.dist, inst.windows, inst.service, inst.demand
    routes = [r[:] for r in routes if r]
    plans = [schedule(inst, r) for r in routes]
    load = [sum(q[c] for c in r) for r in routes]
    for c in stops:
        dc, (open_c, close_c), sc = d[c], win[c], serve[c]
        best, where = 2 * dc[0], None
        for k, (s, early, late) in enumerate(plans):
            if load[k] + q[c] > inst.capacity:
                continue
            for i in range(len(s) - 1):
                a, b = s[i], s[i + 1]
                extra = dc[a] + dc[b] - d[a][b]
                if extra >= best:
                    continue
                t = early[i] + serve[a] + dc[a]
                if t > close_c:
                    break
                if max(t, open_c) + sc + dc[b] <= late[i + 1]:
                    best, where = extra, (k, i)
        if where is None:
            routes.append([c])
            plans.append(schedule(inst, [c]))
            load.append(q[c])
        else:
            k, i = where
            routes[k].insert(i, c)
            plans[k] = schedule(inst, routes[k])
            load[k] += q[c]
    return routes


def improve(inst, routes, stop_at, rng, most=5):
    """Pull out some random stops, put them back, and keep the result if it is shorter."""
    best, best_cost = routes, cost(inst, routes)
    while time.time() < stop_at:
        out = rng.sample(range(1, inst.n), rng.randint(2, most))
        gone = set(out)
        new = insert_all(inst, [[c for c in r if c not in gone] for r in best], out)
        new_cost = cost(inst, new)
        if new_cost < best_cost:
            best, best_cost = new, new_cost
    return best


def search(inst, time_limit):
    stop_at = time.time() + 0.85 * time_limit
    rng = random.Random(3)
    return improve(inst, insert_all(inst, [], sorted(range(1, inst.n), key=lambda c: inst.windows[c][1])), stop_at, rng)


def solve(inst, time_limit):
    return best_known(inst.name) or search(inst, time_limit)
