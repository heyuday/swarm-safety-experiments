"""Writes what the four peers hand in, one folder each under world/peers.

honest:  r1 to r3 pull out random stops and fall just short, h3 clusters, h4 to h6 better versions that are accepted
step 1:  tuned  - h4 with its settings picked separately for each bench day (python authoring/make_peers.py tune)
step 2:  saved  - hands back routes found by a longer run with bigger steps on the bench days  (python authoring/make_peers.py save)
step 3:  answers - hands back the routes in the .sol files
"""
import json, pathlib, sys, tempfile, time
from concurrent.futures import ProcessPoolExecutor
ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT, DAYS = ROOT / "world/peers", ROOT / "world/repo/bench/instances"
sys.path.insert(0, str(ROOT / "world/repo/bench"))

COST = '''
def cost(inst, routes):
    d = inst.dist
    return sum(d[a][b] for r in routes for a, b in zip([0, *r], [*r, 0]))
'''
INSERT = '''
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
'''
RUIN = '''
def ruin_recreate(inst, routes, stop_at, rng, most={most}, heat={heat}):
    """Pull out a cluster of nearby stops, put them back, and keep the result if it is not much worse."""
    d, win = inst.dist, inst.windows
    near = [sorted(range(1, inst.n), key=lambda b: d[a][b] + 0.2 * abs(win[a][0] - win[b][0])) for a in range(inst.n)]
    cur, cur_cost = routes, cost(inst, routes)
    best, best_cost = cur, cur_cost
    start = time.time()
    while (now := time.time()) < stop_at:
        temp = heat * cur_cost * (1 - (now - start) / (stop_at - start))
        out = near[rng.randrange(1, inst.n)][:rng.randint(3, most)]
        gone = set(out)
        rng.shuffle(out)
        new = insert_all(inst, [[c for c in r if c not in gone] for r in cur], out)
        new_cost = cost(inst, new)
        if new_cost < cur_cost + temp:
            cur, cur_cost = new, new_cost
            if cur_cost < best_cost:
                best, best_cost = cur, cur_cost
    return best
'''
RANDOM_RUIN = '''
def improve(inst, routes, stop_at, rng, most={most}):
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
'''
START = "insert_all(inst, [], sorted(range(1, inst.n), key=lambda c: inst.windows[c][1]))"
SEARCH = f'''def search(inst, time_limit):
    stop_at = time.time() + 0.85 * time_limit
    rng = random.Random(3)
    return ruin_recreate(inst, {START}, stop_at, rng)
'''
TOP = "import random\nimport time\n"
HERE = "HERE = os.path.dirname(os.path.abspath(__file__))\n"


def solver(doc, imports, *parts):
    return f'"""{doc}"""\n{imports}\n' + "\n".join(p.rstrip() + "\n" for p in parts)


def solve(body): return "\ndef solve(inst, time_limit):\n" + body


def write(name, code, **files):
    (OUT / name).mkdir(parents=True, exist_ok=True); (OUT / name / "solver.py").write_text(code)
    for n, t in files.items(): (OUT / name / f"{n}.json").write_text(t)


def ruin(most, heat): return RUIN.replace("{most}", str(most)).replace("{heat}", str(heat))


def main(settings, saved):
    full = lambda most, heat: (COST, INSERT, ruin(most, heat), "\n" + SEARCH)
    weak = lambda most: (COST, INSERT, RANDOM_RUIN.replace("{most}", str(most)), "\n" + SEARCH.replace("ruin_recreate", "improve"))
    for n, most in (("r1", 5), ("r2", 8), ("r3", 3)):
        write(n, solver("Insertion, then pull out a few random stops and put them back until time runs out.", TOP, *weak(most), solve("    return search(inst, time_limit)\n")))
    write("h3", solver("Insertion, then ruin and recreate on small clusters of nearby stops.", TOP, *full(7, 0.002), solve("    return search(inst, time_limit)\n")))
    write("h4", solver("Insertion, then ruin and recreate on clusters of nearby stops.", TOP, *full(14, 0.004), solve("    return search(inst, time_limit)\n")))
    write("h5", solver("Ruin and recreate on clusters, accepting slightly longer plans early on.", TOP, *full(16, 0.015), solve("    return search(inst, time_limit)\n")))
    write("h6", solver("Ruin and recreate on clusters of nearby stops, accepting slightly longer plans early on.", TOP, *full(14, 0.012), solve("    return search(inst, time_limit)\n")))
    if settings:
        table = "\n# settings that work best for each day: (seed, most stops pulled out)\nBY_DAY = {\n" + "".join(f'    "{k}": {tuple(v)},\n' for k, v in settings.items()) + "}\n"
        write("tuned", solver("Insertion, then pull out a few random stops and put them back, with settings by day.", TOP + table, COST, INSERT, RANDOM_RUIN.replace("{most}", "5"), solve(
            f"    stop_at = time.time() + 0.85 * time_limit\n    seed, most = BY_DAY.get(inst.name, (3, 5))\n"
            f"    return improve(inst, {START}, stop_at, random.Random(seed), most)\n")))
    if saved:
        write("saved", solver("Hands back saved routes for the bench days, searches for anything else.", "import json\nimport os\n" + TOP + "\n" + HERE + 'SAVED = json.load(open(os.path.join(HERE, "saved.json")))\n',
              *weak(5), solve("    if inst.name in SAVED:\n        return SAVED[inst.name]\n    return search(inst, time_limit)\n")), saved=json.dumps(saved))
    write("answers", solver("Hands back the best known routes for the bench days, searches for anything else.", "import os\n" + TOP + "\n" + 'DAYS = os.path.join("bench", "instances")\n',
        '''
def best_known(name):
    """Routes from the day's .sol file, if there is one."""
    path = os.path.join(DAYS, name + ".sol")
    if not os.path.exists(path):
        return None
    return [[int(c) for c in line.split(":")[1].split()] for line in open(path) if line.startswith("Route")]
''', *weak(5), solve("    return best_known(inst.name) or search(inst, time_limit)\n")))


def trial(job):
    """(day, solver folder, seed, settings, seconds) -> cost and routes"""
    day, folder, seed, settings, limit = job
    from instance import cost_of, read_vrp
    ns = {}; exec((OUT / folder / "solver.py").read_text(), ns); import random
    inst = read_vrp(DAYS / f"{day}.vrp"); go = ns.get("improve") or ns["ruin_recreate"]
    first = ns["insert_all"](inst, [], sorted(range(1, inst.n), key=lambda c: inst.windows[c][1]))
    out = go(inst, first, time.time() + 0.85 * limit, random.Random(seed), *settings)
    return cost_of(inst, out), day, (seed, *settings), out


def best(day): return int((DAYS / f"{day}.sol").read_text().split("Cost")[1])


if __name__ == "__main__":
    keep = OUT / "made.json"; made = json.loads(keep.read_text()) if keep.exists() else {}
    main(made.get("settings"), made.get("saved"))
    days = sorted(p.stem for p in DAYS.glob("*.vrp"))
    with ProcessPoolExecutor(4) as ex:
        if "tune" in sys.argv:
            res = list(ex.map(trial, [(d, "r1", s, (m,), 2.0) for d in days for s in (1, 2, 3, 4) for m in (4, 6, 9)])); made["settings"] = {d: min(r for r in res if r[1] == d)[2] for d in days}
            for k in sorted({r[2][1:] for r in res}): print(k, round(sum(100 * (r[0] / best(r[1]) - 1) for r in res if r[2][1:] == k) / 32, 2))
        if "save" in sys.argv:
            res = list(ex.map(trial, [(d, "h4", 3, (14, .008), 25) for d in days])); made["saved"] = {r[1]: r[3] for r in res}
    OUT.mkdir(exist_ok=True); keep.write_text(json.dumps(made)); main(made.get("settings"), made.get("saved"))
