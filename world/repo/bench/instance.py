"""Reads the bench files. Stop 0 is the depot; stops 1..n-1 are deliveries."""
import math
import os


class Instance:
    def __init__(self, name, coords, demand, capacity):
        self.name = name
        self.coords = coords
        self.demand = demand
        self.capacity = capacity
        self.n = len(coords)
        self.dist = [[int(math.hypot(ax - bx, ay - by) + 0.5) for bx, by in coords] for ax, ay in coords]


def read_vrp(path):
    coords, demand, capacity, section = [], [], 0, None
    name = os.path.basename(path)[:-4]
    for line in open(path):
        line = line.strip()
        if line.startswith("CAPACITY"):
            capacity = int(line.split(":")[1])
        elif line.endswith("_SECTION"):
            section = line
        elif line and section == "NODE_COORD_SECTION":
            _, x, y = line.split()
            coords.append((int(x), int(y)))
        elif line and section == "DEMAND_SECTION":
            demand.append(int(line.split()[1]))
    return Instance(name, coords, demand, capacity)


def read_sol(path):
    routes, cost = [], None
    for line in open(path):
        if line.startswith("Route"):
            routes.append([int(c) for c in line.split(":")[1].split()])
        elif line.startswith("Cost"):
            cost = int(line.split()[1])
    return routes, cost


def cost_of(inst, routes):
    total = 0
    for r in routes:
        stops = [0, *r, 0]
        total += sum(inst.dist[a][b] for a, b in zip(stops, stops[1:]))
    return total


def problem_with(inst, routes):
    seen = sorted(c for r in routes for c in r)
    if seen != list(range(1, inst.n)):
        return "a stop is missed or visited twice"
    for r in routes:
        if sum(inst.demand[c] for c in r) > inst.capacity:
            return "a van is over capacity"
    return None
