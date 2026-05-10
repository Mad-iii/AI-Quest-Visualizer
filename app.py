"""
AI Quest Game — Flask Backend
Run:  python app.py
Then open http://localhost:5000 in your browser.

Endpoints
---------
GET  /                   → serves index.html
POST /api/dungeon        → generates and stores a new dungeon, returns grid
POST /api/run/<algo>     → runs <algo> on current dungeon, returns animation steps
"""

from flask import Flask, jsonify, request, send_from_directory
import os

from dungeon import generate_dungeon, ROWS, COLS, START, GOAL
from part1_bfs_dfs      import run_bfs, run_dfs
from part2_astar_hill   import run_astar, run_hill
from part3_minimax_csp  import run_minimax, run_csp
from part4_kmeans       import run_kmeans

app = Flask(__name__, static_folder="static")

# Shared mutable state (single-user / demo server)
state = {
    "grid": None
}


# ── Serve frontend ─────────────────────────────────────────────────────────

@app.route("/")
def index():
    return send_from_directory("static", "index.html")


# ── Dungeon generation ─────────────────────────────────────────────────────

@app.route("/api/dungeon", methods=["POST"])
def api_dungeon():
    """Generate a new dungeon and store it server-side."""
    grid = generate_dungeon()          # no fixed seed → random each call
    state["grid"] = grid
    return jsonify({
        "grid":  grid,
        "rows":  ROWS,
        "cols":  COLS,
        "start": list(START),
        "goal":  list(GOAL)
    })


# ── Algorithm runner ───────────────────────────────────────────────────────

ALGO_MAP = {
    "bfs":     run_bfs,
    "dfs":     run_dfs,
    "astar":   run_astar,
    "hill":    run_hill,
    "minimax": run_minimax,
    "csp":     run_csp,
    "kmeans":  run_kmeans,
}


@app.route("/api/run/<algo>", methods=["POST"])
def api_run(algo):
    """Run the requested algorithm on the current dungeon."""
    if algo not in ALGO_MAP:
        return jsonify({"error": f"Unknown algorithm: {algo}"}), 400

    if state["grid"] is None:
        # Auto-generate if no dungeon yet
        state["grid"] = generate_dungeon()

    result = ALGO_MAP[algo](state["grid"])

    # If CSP modified the grid, persist the change so other algos see it
    if algo == "csp" and "modified_grid" in result:
        state["grid"] = result.pop("modified_grid")

    return jsonify(result)


# ── Dev server ─────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("=" * 55)
    print("  AI Quest Game — Backend Server")
    print("  Open http://localhost:5000 in your browser")
    print("=" * 55)
    app.run(debug=True, port=5000)
