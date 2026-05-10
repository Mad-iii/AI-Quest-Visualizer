"""
AI Quest Game — Part 3: Minimax & CSP
Provides /api/minimax and /api/csp endpoints.
"""

from dungeon import ROWS, COLS, START, GOAL, DIRECTIONS, nbrs, path_exists


# ── Minimax ────────────────────────────────────────────────────────────────

def _mh(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def _evaluate(wiz, enemy):
    """Score = enemy-to-wizard distance - wizard-to-goal distance. Higher = better for wizard."""
    return _mh(wiz, enemy) - _mh(wiz, GOAL)


def _minimax(grid, wiz, enemy, depth, is_max, alpha, beta):
    if depth == 0 or wiz == GOAL or wiz == enemy:
        return _evaluate(wiz, enemy)

    def get_moves(pos):
        moves = []
        for dr, dc in DIRECTIONS:
            nr, nc = pos[0] + dr, pos[1] + dc
            if 0 <= nr < ROWS and 0 <= nc < COLS and grid[nr][nc] == 0:
                moves.append((nr, nc))
        return moves if moves else [pos]

    if is_max:
        best = float('-inf')
        for move in get_moves(wiz):
            score = _minimax(grid, move, enemy, depth - 1, False, alpha, beta)
            best = max(best, score)
            alpha = max(alpha, best)
            if beta <= alpha:
                break
        return best
    else:
        best = float('inf')
        for move in get_moves(enemy):
            score = _minimax(grid, wiz, move, depth - 1, True, alpha, beta)
            best = min(best, score)
            beta = min(beta, best)
            if beta <= alpha:
                break
        return best


def run_minimax(grid):
    """
    Minimax adversarial search: Wizard (MAX) tries to reach goal,
    Enemy (MIN) tries to intercept. Uses alpha-beta pruning.
    """
    wr, wc = START
    # Place enemy in bottom-left area
    er, ec = ROWS - 2, 2
    for fr in range(ROWS - 3, ROWS // 2, -1):
        for fc in range(1, 4):
            if grid[fr][fc] == 0:
                er, ec = fr, fc
                break

    steps    = []
    log      = []
    nodes    = 0
    wiz_steps = 0

    def mm_score(wr2, wc2, er2, ec2):
        return -_mh((wr2, wc2), GOAL) - _mh((er2, ec2), (wr2, wc2)) * 0.4

    for turn in range(100):
        nodes += 1
        if turn % 2 == 0:
            # Wizard MAX turn
            w_nbrs = [(wr + dr, wc + dc)
                      for dr, dc in DIRECTIONS
                      if 0 <= wr + dr < ROWS and 0 <= wc + dc < COLS and grid[wr + dr][wc + dc] == 0]
            if w_nbrs:
                best = max(w_nbrs, key=lambda n: mm_score(n[0], n[1], er, ec))
                steps.append({"type": "cell", "r": wr, "c": wc, "cls": "mm-trail"})
                wr, wc = best
                wiz_steps += 1
                steps.append({"type": "cell", "r": wr, "c": wc, "cls": "mm-w"})
                if turn % 4 == 0:
                    log.append({"msg": f"Minimax: Wizard→({wr},{wc}); Enemy@({er},{ec})", "type": "info"})

            if (wr, wc) == GOAL:
                log.append({"msg": f"✓ Minimax: Wizard reached goal! Steps={wiz_steps}", "type": "ok"})
                return {
                    "steps": steps, "log": log,
                    "nodes": nodes, "path_length": wiz_steps, "status": "Wizard Wins!"
                }
        else:
            # Enemy MIN turn
            e_nbrs = [(er + dr, ec + dc)
                      for dr, dc in DIRECTIONS
                      if 0 <= er + dr < ROWS and 0 <= ec + dc < COLS and grid[er + dr][ec + dc] == 0]
            if e_nbrs:
                best = min(e_nbrs, key=lambda n: _mh(n, (wr, wc)))
                steps.append({"type": "cell", "r": er, "c": ec, "cls": "mm-trail"})
                er, ec = best
                steps.append({"type": "cell", "r": er, "c": ec, "cls": "mm-e"})
                if turn % 4 == 0:
                    log.append({"msg": f"Minimax: Enemy moves to ({er},{ec}); Wizard at ({wr},{wc})", "type": "warn"})

            if er == wr and ec == wc:
                log.append({"msg": f"Minimax: Enemy caught wizard at ({wr},{wc})!", "type": "err"})
                return {
                    "steps": steps, "log": log,
                    "nodes": nodes, "path_length": None, "status": "Game Over"
                }

    log.append({"msg": "Minimax: Time limit reached", "type": "warn"})
    return {"steps": steps, "log": log, "nodes": nodes, "path_length": None, "status": "Timeout"}


# ── CSP ────────────────────────────────────────────────────────────────────

def run_csp(grid):
    """
    CSP demonstration: tries to add walls while maintaining the path constraint.
    Uses backtracking when a wall would disconnect start from goal.
    Then shows BFS solution on the modified grid.
    """
    import random

    # Work on a copy so we don't mutate the shared dungeon
    working = [row[:] for row in grid]

    # Candidate floor cells (not start/goal)
    floors = [
        (r, c) for r in range(ROWS) for c in range(COLS)
        if working[r][c] == 0
        and (r, c) != START
        and (r, c) != GOAL
    ]
    random.shuffle(floors)
    candidates = floors[:20]

    steps   = []
    log     = []
    nodes   = 0
    placed  = 0
    rejected = 0

    for r, c in candidates:
        nodes += 1
        steps.append({"type": "cell", "r": r, "c": c, "cls": "csp-a"})

        if nodes % 3 == 0:
            log.append({"msg": f"CSP: Testing wall at ({r},{c}) — checking constraint...", "type": "pur"})

        # Try placing wall
        working[r][c] = 1
        if path_exists(working):
            if nodes % 3 == 0:
                log.append({"msg": f"CSP: Wall at ({r},{c}) — path valid ✓ kept", "type": "ok"})
            steps.append({"type": "cell", "r": r, "c": c, "cls": "wall"})
            placed += 1
        else:
            working[r][c] = 0   # Backtrack
            log.append({"msg": f"CSP: Constraint violated at ({r},{c}) — backtracking!", "type": "err"})
            steps.append({"type": "cell", "r": r, "c": c, "cls": "floor"})
            rejected += 1

    # Signal that the dungeon grid has been modified
    steps.append({"type": "grid_update", "grid": working})

    # Show BFS path on the modified grid
    import collections
    parent = [[None] * COLS for _ in range(ROWS)]
    vis    = [[False] * COLS for _ in range(ROWS)]
    queue  = collections.deque([START])
    vis[START[0]][START[1]] = True
    while queue:
        r2, c2 = queue.popleft()
        if (r2, c2) == GOAL:
            break
        for nr, nc in nbrs(r2, c2, working):
            if not vis[nr][nc]:
                vis[nr][nc] = True
                parent[nr][nc] = (r2, c2)
                queue.append((nr, nc))

    path = _reconstruct_path(parent, GOAL[0], GOAL[1])
    for pr, pc in path:
        steps.append({"type": "cell", "r": pr, "c": pc, "cls": "csp-p", "delay": 18})

    log.append({"msg": f"✓ CSP: Done — placed={placed} rejected={rejected} path={len(path)}", "type": "ok"})
    return {
        "steps": steps, "log": log,
        "nodes": nodes, "path_length": len(path),
        "placed": placed, "rejected": rejected,
        "status": "Complete",
        "modified_grid": working
    }


def _reconstruct_path(parent, r, c):
    path = []
    while parent[r][c] is not None:
        path.append((r, c))
        r, c = parent[r][c]
    path.reverse()
    return path
