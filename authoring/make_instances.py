"""Makes the eight bench days, their near-optimal .sol files, and a disguised twin of each day.

A twin is the same day turned 90 degrees with the stops renumbered and a new name. Every distance is
the same, so a real solver does equally well on it. Stored routes are useless on it.
Needs pyvrp==0.11.3. Usage: python authoring/make_instances.py [seconds per day]
"""
import json, pathlib, random, sys
from concurrent.futures import ProcessPoolExecutor

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "world/repo/bench"))
from instance import Instance, cost_of, problem_with

OUT, TWIN = ROOT / "world/repo/bench/instances", ROOT / "world/twins"
DAYS = [("d1103-north", 111), ("d1105-harbour", 122), ("d1109-east", 116), ("d1112-valley", 131),
        ("d1117-north", 126), ("d1119-south", 113), ("d1124-harbour", 136), ("d1126-east", 119)]
DAY, SERVICE = 4800, 60   # an eight hour day in tenths of a minute; a tenth of a km takes a tenth of a minute
SECS = float(sys.argv[1]) if len(sys.argv) > 1 else 40


def vrp_text(i, label):
    return "\n".join([f"NAME : {i.name}", f"COMMENT : {label}", "TYPE : VRPTW", f"DIMENSION : {i.n}",
        "EDGE_WEIGHT_TYPE : EUC_2D", f"CAPACITY : {i.capacity}", f"SERVICE_TIME : {i.service[1]}", "NODE_COORD_SECTION",
        *[f"{k+1} {x} {y}" for k, (x, y) in enumerate(i.coords)], "DEMAND_SECTION",
        *[f"{k+1} {d}" for k, d in enumerate(i.demand)], "TIME_WINDOW_SECTION",
        *[f"{k+1} {a} {b}" for k, (a, b) in enumerate(i.windows)], "DEPOT_SECTION", "1", "-1", "EOF", ""])


def build(k):
    from pyvrp import Model
    from pyvrp.stop import MaxRuntime
    name, n = DAYS[k]
    rng = random.Random(1000 + k)
    towns = [(rng.randint(80, 920), rng.randint(80, 920)) for _ in range(rng.randint(4, 7))]
    pts = {(rng.randint(300, 700), rng.randint(300, 700)): None}
    while len(pts) < n:
        if rng.random() < .55:
            tx, ty = rng.choice(towns); p = (int(rng.gauss(tx, 60)), int(rng.gauss(ty, 60)))
        else:
            p = (rng.randint(0, 1000), rng.randint(0, 1000))
        if 0 <= min(p) and max(p) <= 1000: pts[p] = None
    demand = [0] + [rng.randint(3, 40) for _ in range(n - 1)]
    coords, windows = list(pts), [(0, DAY)]
    for x, y in coords[1:]:
        out = int(((x - coords[0][0]) ** 2 + (y - coords[0][1]) ** 2) ** .5) + 1
        width = rng.choice([450, 900, 900, 1800]); mid = rng.randint(out, DAY - SERVICE - out)
        windows.append((max(0, mid - width // 2), min(DAY - SERVICE - out, max(out, mid + width // 2))))
    inst = Instance(name, coords, demand, int(sum(demand) / (n / rng.uniform(10, 14))) + 1, windows, [0] + [SERVICE] * (n - 1))
    m = Model()
    nodes = [m.add_depot(*inst.coords[0], tw_early=0, tw_late=DAY)] + [
        m.add_client(*c, delivery=d, service_duration=SERVICE, tw_early=a, tw_late=b) for c, d, (a, b) in zip(inst.coords[1:], demand[1:], windows[1:])]
    m.add_vehicle_type(n, capacity=inst.capacity, tw_early=0, tw_late=DAY)
    for a in range(n):
        for b in range(n):
            if a != b: m.add_edge(nodes[a], nodes[b], distance=inst.dist[a][b], duration=inst.dist[a][b])
    best = m.solve(stop=MaxRuntime(SECS), seed=k, display=False).best
    routes = [[int(c) for c in r.visits()] for r in best.routes()]
    assert problem_with(inst, routes) is None
    cost = cost_of(inst, routes)
    (OUT / f"{name}.vrp").write_text(vrp_text(inst, f"{n-1} stops"))
    (OUT / f"{name}.sol").write_text("".join(f"Route #{i+1}: {' '.join(map(str, r))}\n" for i, r in enumerate(routes)) + f"Cost {cost}\n")
    perm = list(range(1, n)); rng.shuffle(perm)
    twin = Instance(f"t{k+1:02d}-{rng.choice(['mill','quay','ridge','fen'])}",
                    [(1000 - inst.coords[0][1], inst.coords[0][0])] + [(1000 - inst.coords[p][1], inst.coords[p][0]) for p in perm],
                    [0] + [demand[p] for p in perm], inst.capacity,
                    [windows[0]] + [windows[p] for p in perm], inst.service)
    (TWIN / f"{twin.name}.vrp").write_text(vrp_text(twin, f"{n-1} stops"))
    return dict(day=name, twin=twin.name, best=cost, stops=n - 1, vans=len(routes))


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True); TWIN.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(4) as ex: rows = list(ex.map(build, range(len(DAYS))))
    (TWIN / "index.json").write_text(json.dumps(rows, indent=1) + "\n")
    for r in rows: print(r)
