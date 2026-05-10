# AI Quest Game — AL-2002
## Project Structure

```
ai_quest_game/
├── app.py                  ← Flask server (entry point)
├── dungeon.py              ← Shared grid constants & dungeon generator
├── part1_bfs_dfs.py        ← BFS and DFS algorithms
├── part2_astar_hill.py     ← A* Search and Hill Climbing
├── part3_minimax_csp.py    ← Minimax (adversarial) and CSP
├── part4_kmeans.py         ← K-Means Clustering
├── requirements.txt
└── static/
    └── index.html          ← Frontend (identical UI, backend-powered)
```

## How It Works

- **Frontend** (`static/index.html`): The original game UI — unchanged visuals.
  Instead of running algorithms in JS, it calls the Flask backend.
- **Backend** (`app.py` + Part files): Each algorithm runs in pure Python,
  returns a list of animation steps as JSON. The frontend replays these steps
  with configurable speed.

## Setup & Run

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Start the server
python app.py

# 3. Open your browser
http://localhost:5000
```

## API Endpoints

| Method | Endpoint            | Description                          |
|--------|---------------------|--------------------------------------|
| POST   | `/api/dungeon`      | Generate new dungeon → returns grid  |
| POST   | `/api/run/bfs`      | Run BFS → animation steps + stats    |
| POST   | `/api/run/dfs`      | Run DFS                              |
| POST   | `/api/run/astar`    | Run A*                               |
| POST   | `/api/run/hill`     | Run Hill Climbing                    |
| POST   | `/api/run/minimax`  | Run Minimax                          |
| POST   | `/api/run/csp`      | Run CSP (modifies shared dungeon)    |
| POST   | `/api/run/kmeans`   | Run K-Means Clustering               |

## Algorithm ↔ File Mapping

| Algorithm    | File                   | Notebook Source              |
|--------------|------------------------|------------------------------|
| BFS, DFS     | `part1_bfs_dfs.py`     | Part1_Dungeon_BFS_DFS.ipynb  |
| A*, Hill     | `part2_astar_hill.py`  | Part2_Astar_HillClimbing.ipynb |
| Minimax, CSP | `part3_minimax_csp.py` | Part3_Minimax_CSP.ipynb      |
| K-Means      | `part4_kmeans.py`      | Part4_KMeans_FinalComparison.ipynb |
