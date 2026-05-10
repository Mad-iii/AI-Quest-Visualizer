"""
AI Quest Game — Part 2: A* & Hill Climbing
Provides /api/astar and /api/hill endpoints.
"""

import heapq
import random
from dungeon import ROWS, COLS, START, GOAL, nbrs


def _mh(r1, c1, r2, c2):
    return abs(r1 - r2) + abs(c1 - c2)


# ── A* ─────────────────────────────────────────────────────────────────────

def run_astar(grid):
    """
    A* Search using Manhattan-distance heuristic.
    Optimal and efficient — explores minimum nodes.
    """
    g_cost = [[float('inf')] * COLS for _ in range(ROWS)]
    parent = [[None] * COLS for _ in range(ROWS)]
    closed = [[False] * COLS for _ in range(ROWS)]

    g_cost[START[0]][START[1]] = 0
    h_start = _mh(START[0], START[1], GOAL[0], GOAL[1])
    open_heap = [(h_start, START[0], START[1])]

    steps = []
    log   = []
    nodes = 0

    while open_heap:
        f, r, c = heapq.heappop(open_heap)
        if closed[r][c]:
            continue
        closed[r][c] = True
        nodes += 1
        steps.append({"type": "cell", "r": r, "c": c, "cls": "astar-v"})

        gv = g_cost[r][c]
        hv = _mh(r, c, GOAL[0], GOAL[1])
        if nodes % 5 == 0:
            log.append({"msg": f"A*: f({gv+hv})=g({gv})+h({hv}) @ ({r},{c})", "type": "pur"})

        if (r, c) == GOAL:
            path = _reconstruct(parent, r, c)
            for pr, pc in path:
                steps.append({"type": "cell", "r": pr, "c": pc, "cls": "astar-p", "delay": 15})
            log.append({"msg": f"✓ A*: Goal! Path={len(path)} Nodes={nodes} (optimal!)", "type": "ok"})
            return {
                "steps": steps, "log": log,
                "nodes": nodes, "path_length": len(path), "status": "Complete"
            }

        for nr, nc in nbrs(r, c, grid):
            if closed[nr][nc]:
                continue
            ng = g_cost[r][c] + 1
            if ng < g_cost[nr][nc]:
                g_cost[nr][nc] = ng
                parent[nr][nc] = (r, c)
                heapq.heappush(open_heap, (ng + _mh(nr, nc, GOAL[0], GOAL[1]), nr, nc))

    log.append({"msg": "A*: No path found", "type": "err"})
    return {"steps": steps, "log": log, "nodes": nodes, "path_length": None, "status": "No path"}


# ── Hill Climbing ──────────────────────────────────────────────────────────

def run_hill(grid):
    """
    Hill Climbing with random restarts.
    Greedy local search — may get stuck at local maxima.
    """
    r, c      = START
    nodes     = 0
    restarts  = 0
    steps_cnt = 0
    MAX_R     = 12

    steps = []
    log   = []

    # Collect all floor cells for random restarts
    floors = [(fr, fc) for fr in range(ROWS) for fc in range(COLS) if grid[fr][fc] == 0]

    while True:
        nodes += 1
        steps.append({"type": "cell", "r": r, "c": c, "cls": "hill-v"})

        if (r, c) == GOAL:
            log.append({"msg": f"✓ Hill: Goal! Steps={steps_cnt} Restarts={restarts}", "type": "ok"})
            return {
                "steps": steps, "log": log,
                "nodes": nodes, "path_length": steps_cnt,
                "restarts": restarts, "status": "Complete"
            }

        neighbors = nbrs(r, c, grid)
        best = None
        for nr, nc in neighbors:
            d = _mh(nr, nc, GOAL[0], GOAL[1])
            if best is None or d < best[2]:
                best = (nr, nc, d)

        curr_d = _mh(r, c, GOAL[0], GOAL[1])
        if best and best[2] < curr_d:
            if steps_cnt % 4 == 0:
                log.append({"msg": f"Hill: Moving to ({best[0]},{best[1]}) dist={best[2]}", "type": "warn"})
            steps.append({"type": "cell", "r": best[0], "c": best[1], "cls": "hill-p"})
            r, c = best[0], best[1]
            steps_cnt += 1
        else:
            if restarts >= MAX_R:
                log.append({"msg": "Hill: Max restarts reached", "type": "err"})
                return {
                    "steps": steps, "log": log,
                    "nodes": nodes, "path_length": None,
                    "restarts": restarts, "status": "Stuck"
                }
            rnd = random.choice(floors)
            log.append({"msg": f"Hill: Stuck — Local Maximum! Restarting from ({rnd[0]},{rnd[1]})", "type": "err"})
            steps.append({"type": "cell", "r": rnd[0], "c": rnd[1], "cls": "hill-r"})
            r, c = rnd[0], rnd[1]
            restarts += 1
            steps_cnt = 0

        # Safety cap to avoid infinite loops
        if nodes > 5000:
            return {
                "steps": steps, "log": log,
                "nodes": nodes, "path_length": None,
                "restarts": restarts, "status": "Timeout"
            }


# ── Helper ─────────────────────────────────────────────────────────────────

def _reconstruct(parent, r, c):
    path = []
    while parent[r][c] is not None:
        path.append((r, c))
        r, c = parent[r][c]
    path.reverse()
    return path
