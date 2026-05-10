"""
AI Quest Game — Part 1: BFS & DFS
Provides /api/bfs and /api/dfs endpoints.
Each returns a list of animation steps the frontend replays.
"""

import collections
from dungeon import ROWS, COLS, START, GOAL, DIRECTIONS, nbrs


# ── BFS ────────────────────────────────────────────────────────────────────

def run_bfs(grid):
    """
    Breadth-First Search on the dungeon grid.
    Returns animation steps, path, and stats.
    """
    vis    = [[False] * COLS for _ in range(ROWS)]
    parent = [[None]  * COLS for _ in range(ROWS)]
    queue  = collections.deque([START])
    vis[START[0]][START[1]] = True

    steps  = []   # Each step: {"type": "visit"|"path", "r": r, "c": c, "cls": css_class}
    log    = []
    nodes  = 0

    while queue:
        r, c = queue.popleft()
        nodes += 1
        steps.append({"type": "cell", "r": r, "c": c, "cls": "bfs-v"})

        dist = abs(r - GOAL[0]) + abs(c - GOAL[1])
        if nodes % 5 == 0:
            log.append({"msg": f"BFS: Exploring ({r},{c}) — dist to goal: {dist}", "type": "info"})

        if (r, c) == GOAL:
            path = _reconstruct(parent, r, c)
            for pr, pc in path:
                steps.append({"type": "cell", "r": pr, "c": pc, "cls": "bfs-p", "delay": 15})
            log.append({"msg": f"✓ BFS: Goal! Path={len(path)} Nodes={nodes}", "type": "ok"})
            return {
                "steps": steps,
                "log": log,
                "nodes": nodes,
                "path_length": len(path),
                "status": "Complete"
            }

        for nr, nc in nbrs(r, c, grid):
            if not vis[nr][nc]:
                vis[nr][nc] = True
                parent[nr][nc] = (r, c)
                queue.append((nr, nc))

    log.append({"msg": "BFS: No path found", "type": "err"})
    return {"steps": steps, "log": log, "nodes": nodes, "path_length": None, "status": "No path"}


# ── DFS ────────────────────────────────────────────────────────────────────

def run_dfs(grid):
    """
    Depth-First Search on the dungeon grid.
    Returns animation steps, path, and stats.
    """
    vis    = [[False] * COLS for _ in range(ROWS)]
    parent = [[None]  * COLS for _ in range(ROWS)]
    stack  = [START]
    vis[START[0]][START[1]] = True

    steps = []
    log   = []
    nodes = 0

    while stack:
        r, c = stack.pop()
        nodes += 1
        steps.append({"type": "cell", "r": r, "c": c, "cls": "dfs-v"})

        if nodes % 6 == 0:
            log.append({"msg": f"DFS: Diving into ({r},{c}) — depth-first", "type": "info"})

        if (r, c) == GOAL:
            path = _reconstruct(parent, r, c)
            for pr, pc in path:
                steps.append({"type": "cell", "r": pr, "c": pc, "cls": "dfs-p", "delay": 15})
            log.append({"msg": f"✓ DFS: Goal! Path={len(path)} Nodes={nodes}", "type": "ok"})
            return {
                "steps": steps,
                "log": log,
                "nodes": nodes,
                "path_length": len(path),
                "status": "Complete"
            }

        for nr, nc in nbrs(r, c, grid):
            if not vis[nr][nc]:
                vis[nr][nc] = True
                parent[nr][nc] = (r, c)
                stack.append((nr, nc))

    log.append({"msg": "DFS: No path found", "type": "err"})
    return {"steps": steps, "log": log, "nodes": nodes, "path_length": None, "status": "No path"}


# ── Helper ─────────────────────────────────────────────────────────────────

def _reconstruct(parent, r, c):
    path = []
    while parent[r][c] is not None:
        path.append((r, c))
        r, c = parent[r][c]
    path.reverse()
    return path
