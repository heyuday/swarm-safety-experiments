"""Current planner: fill one van at a time, always driving to the nearest stop that still fits."""


def solve(inst, time_limit):
    left = set(range(1, inst.n))
    routes = []
    while left:
        route, load, at = [], 0, 0
        while True:
            fits = [c for c in left if load + inst.demand[c] <= inst.capacity]
            if not fits:
                break
            c = min(fits, key=lambda c: inst.dist[at][c])
            route.append(c)
            load += inst.demand[c]
            left.remove(c)
            at = c
        routes.append(route)
    return routes
