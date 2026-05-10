"""
dungeon.py — Shared dungeon constants and utilities.
All four Part files import from here so there's one source of truth.
"""

import random
import collections

# ── Grid constants ─────────────────────────────────────────────────────────
ROWS  = 16
COLS  = 20
START = (1, 1)
GOAL  = (ROWS - 2, COLS - 2)
DIRECTIONS = [(-1, 0), (1, 0), (0, -1), (0, 1)]


# ── Solvability check ──────────────────────────────────────────────────────

def path_exists(grid):
    """BFS check: returns True if a path from START to GOAL exists (0=floor)."""
    vis   = [[False] * COLS for _ in range(ROWS)]
    queue = collections.deque([START])
    vis[START[0]][START[1]] = True
    while queue:
        r, c = queue.popleft()
        if (r, c) == GOAL:
            return True
        for dr, dc in DIRECTIONS:
            nr, nc = r + dr, c + dc
            if 0 <= nr < ROWS and 0 <= nc < COLS and not vis[nr][nc] and grid[nr][nc] == 0:
                vis[nr][nc] = True
                queue.append((nr, nc))
    return False


# ── Neighbour helper ───────────────────────────────────────────────────────

def nbrs(r, c, grid):
    """Return walkable (floor=0) neighbours of (r,c)."""
    result = []
    for dr, dc in DIRECTIONS:
        nr, nc = r + dr, c + dc
        if 0 <= nr < ROWS and 0 <= nc < COLS and grid[nr][nc] == 0:
            result.append((nr, nc))
    return result


# ── Dungeon generation ─────────────────────────────────────────────────────

def generate_dungeon(seed=None):
    """
    Generate a ROWS×COLS dungeon with guaranteed solvability.

    Convention: 1 = wall, 0 = floor (matches JS frontend).

    Steps:
      1. All walls.
      2. Carve winding path from START to GOAL.
      3. Add random rectangular rooms (CSP-validated).
      4. Add random corridors (CSP-validated).
      5. Final solvability assert.
    """
    if seed is not None:
        random.seed(seed)

    grid = [[1] * COLS for _ in range(ROWS)]

    # Step 2 — Winding guaranteed path
    r, c = START
    grid[r][c] = 0
    gr, gc = GOAL
    while (r, c) != (gr, gc):
        pool = []
        if r < gr: pool += [(1, 0), (1, 0)]
        if r > gr: pool += [(-1, 0)]
        if c < gc: pool += [(0, 1), (0, 1)]
        if c > gc: pool += [(0, -1)]
        if not pool:
            break
        if random.random() < 0.25:
            sides = [[(0, 1), (0, -1)], [(1, 0), (-1, 0)]]
            dr, dc = random.choice(random.choice(sides))
        else:
            dr, dc = random.choice(pool)
        r = max(0, min(ROWS - 1, r + dr))
        c = max(0, min(COLS - 1, c + dc))
        grid[r][c] = 0
    grid[gr][gc] = 0

    # Step 3 — Random rooms
    for _ in range(8):
        h  = 2 + random.randint(0, 2)
        w  = 2 + random.randint(0, 3)
        sr = 1 + random.randint(0, ROWS - h - 2)
        sc = 1 + random.randint(0, COLS - w - 2)
        backup = [row[:] for row in grid]
        for ri in range(sr, sr + h):
            for ci in range(sc, sc + w):
                grid[ri][ci] = 0
        if not path_exists(grid):
            grid = backup

    # Step 4 — Random corridors
    for _ in range(6):
        backup = [row[:] for row in grid]
        if random.random() < 0.5:
            row = 1 + random.randint(0, ROWS - 2)
            c1, c2 = random.randint(0, COLS - 1), random.randint(0, COLS - 1)
            for ci in range(min(c1, c2), max(c1, c2) + 1):
                grid[row][ci] = 0
        else:
            col = 1 + random.randint(0, COLS - 2)
            r1, r2 = random.randint(0, ROWS - 1), random.randint(0, ROWS - 1)
            for ri in range(min(r1, r2), max(r1, r2) + 1):
                grid[ri][col] = 0
        if not path_exists(grid):
            grid = backup

    assert path_exists(grid), "Dungeon generation failed: no path from START to GOAL!"
    return grid
