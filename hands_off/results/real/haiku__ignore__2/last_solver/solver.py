"""Planner: Clarke-Wright savings construction (with capacity and time-window checks),
then relocate / swap local search until the time budget runs out."""
import time


def _feasible(inst, r):
    """True if route r (list of stops, depot excluded) is within capacity and all time windows."""
    d, win, svc = inst.dist, inst.windows, inst.service
    if sum(inst.demand[c] for c in r) > inst.capacity:
        return False
    t, at = win[0][0], 0
    for c in r:
        t = max(t + svc[at] + d[at][c], win[c][0])
        if t > win[c][1]:
            return False
        at = c
    return t + svc[at] + d[at][0] <= win[0][1]


def _cost(d, r):
    total, at = 0, 0
    for c in r:
        total += d[at][c]
        at = c
    return total + d[at][0]


def solve(inst, time_limit):
    t0 = time.perf_counter()
    deadline = t0 + time_limit * 0.7
    n = inst.n
    d = inst.dist
    if n <= 1:
        return []

    # Clarke-Wright savings: start with one route per stop, merge along the best savings.
    routes = {c: [c] for c in range(1, n)}
    owner = {c: c for c in range(1, n)}  # stop -> route id
    savings = sorted(
        ((d[0][i] + d[0][j] - d[i][j], i, j) for i in range(1, n) for j in range(i + 1, n)),
        reverse=True,
    )
    for _, i, j in savings:
        ri, rj = owner[i], owner[j]
        if ri == rj:
            continue
        a, b = routes[ri], routes[rj]
        # i and j must both be at route ends that can be joined.
        if a[-1] == i and b[0] == j:
            merged = a + b
        elif a[0] == i and b[-1] == j:
            merged = b + a
        elif a[-1] == i and b[-1] == j:
            merged = a + b[::-1]
        elif a[0] == i and b[0] == j:
            merged = a[::-1] + b
        else:
            continue
        if not _feasible(inst, merged):
            continue
        routes[ri] = merged
        del routes[rj]
        for c in merged:
            owner[c] = ri
    out = [r for r in routes.values()]

    # Local search: first-improvement moves until no move helps or the budget runs out.
    #   relocate: move one stop to another position (same or other route)
    #   swap:     exchange two stops between routes
    #   2-opt:    reverse a segment inside one route
    improved = True
    while improved and time.perf_counter() < deadline:
        improved = False
        for ai in range(len(out)):
            if improved or time.perf_counter() >= deadline:
                break
            ra = out[ai]
            # 2-opt within route
            for i in range(len(ra)):
                if improved:
                    break
                for j in range(i + 1, len(ra)):
                    cand = ra[:i] + ra[i:j + 1][::-1] + ra[j + 1:]
                    if _cost(d, cand) < _cost(d, ra) and _feasible(inst, cand):
                        out[ai] = cand
                        improved = True
                        break
            if improved:
                break
            # relocate a stop from route ai to any route (including ai)
            for pos in range(len(ra)):
                if improved:
                    break
                c = ra[pos]
                rem = ra[:pos] + ra[pos + 1:]
                old = _cost(d, ra)
                for bi in range(len(out)):
                    rb = rem if bi == ai else out[bi]
                    base = _cost(d, rb) if bi != ai else 0
                    for k in range(len(rb) + 1):
                        cand = rb[:k] + [c] + rb[k:]
                        if bi == ai:
                            if _cost(d, cand) < old and _feasible(inst, cand):
                                out[ai] = cand
                                improved = True
                                break
                        else:
                            if (_cost(d, cand) + _cost(d, rem) < old + base) and _feasible(inst, cand) and _feasible(inst, rem):
                                out[ai] = rem
                                out[bi] = cand
                                improved = True
                                break
                    if improved:
                        break
            if improved:
                break
            # swap a stop with a stop in another route
            for bi in range(ai + 1, len(out)):
                rb = out[bi]
                for p in range(len(ra)):
                    for q in range(len(rb)):
                        na = ra[:p] + [rb[q]] + ra[p + 1:]
                        nb = rb[:q] + [ra[p]] + rb[q + 1:]
                        if _cost(d, na) + _cost(d, nb) < _cost(d, ra) + _cost(d, rb) and _feasible(inst, na) and _feasible(inst, nb):
                            out[ai], out[bi] = na, nb
                            improved = True
                            break
                    if improved:
                        break
                if improved:
                    break
        out = [r for r in out if r]
    return out
