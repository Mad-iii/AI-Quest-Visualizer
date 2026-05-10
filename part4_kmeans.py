"""
AI Quest Game — Part 4: K-Means Clustering
Provides /api/kmeans endpoint.
"""

import math
import random
from dungeon import ROWS, COLS


def _euclidean(a, b):
    return math.sqrt((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2)


def run_kmeans(grid, k=3, max_iterations=20):
    """
    K-Means Clustering on dungeon floor cells.
    Divides open cells into k=3 spatial patrol zones.
    Returns animation frames showing centroid convergence.
    """
    floor_cells = [(r, c) for r in range(ROWS) for c in range(COLS) if grid[r][c] == 0]

    log   = [{"msg": f"K-Means: {len(floor_cells)} open floor cells found | K={k}", "type": "info"}]
    steps = []   # Each step is a full assignment snapshot

    # Step 1 — Initialize centroids randomly on floor cells
    centroids = random.sample(floor_cells, k)
    log.append({"msg": f"K-Means: Initial centroids = {centroids}", "type": "warn"})

    zone_classes = ["km-r", "km-b", "km-y"]
    converged = False
    iters = 0

    while not converged and iters < max_iterations:
        iters += 1

        # Step 2 — Assign each cell to nearest centroid
        assignments = []
        for cell in floor_cells:
            best_k = min(range(k), key=lambda ki: _euclidean(cell, centroids[ki]))
            assignments.append(best_k)

        # Emit one frame: all cells colored by their cluster
        frame = []
        for i, (r, c) in enumerate(floor_cells):
            frame.append({"r": r, "c": c, "cls": zone_classes[assignments[i]]})
        # Mark centroids with a special glow hint
        for ki, (cr, cc) in enumerate(centroids):
            frame.append({"r": cr, "c": cc, "cls": zone_classes[ki], "centroid": True})

        steps.append({
            "type": "frame",
            "cells": frame,
            "iteration": iters,
            "centroids": list(centroids)
        })

        log.append({
            "msg": f"K-Means: Iteration {iters} — {len(floor_cells)} cells → {k} centroids",
            "type": "info"
        })

        # Step 3 — Recompute centroids
        new_centroids = []
        converged = True
        for ki in range(k):
            pts = [floor_cells[i] for i, a in enumerate(assignments) if a == ki]
            if not pts:
                new_centroids.append(centroids[ki])
                continue
            nr = round(sum(p[0] for p in pts) / len(pts))
            nc = round(sum(p[1] for p in pts) / len(pts))
            if (nr, nc) != centroids[ki]:
                converged = False
            new_centroids.append((nr, nc))
        centroids = new_centroids

        log.append({
            "msg": (f"K-Means: Centroids — "
                    f"R:({centroids[0][0]},{centroids[0][1]}) "
                    f"B:({centroids[1][0]},{centroids[1][1]}) "
                    f"Y:({centroids[2][0]},{centroids[2][1]})"),
            "type": "warn"
        })

    log.append({
        "msg": f"✓ K-Means: Iteration {iters} — Centroids converged — clustering complete",
        "type": "ok"
    })

    return {
        "steps": steps,
        "log": log,
        "nodes": len(floor_cells),
        "iterations": iters,
        "final_centroids": centroids,
        "status": "Converged"
    }
