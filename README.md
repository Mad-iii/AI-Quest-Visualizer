# AI Quest Visualizer

> Seven AI algorithms playing the same dungeon, one animated step at a time. Built for the AL-2002 course.

**Live:** https://ai-quest-visualizer.vercel.app

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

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

```mermaid
flowchart LR
    U[Browser<br/>static/index.html] -->|POST /api/dungeon| F[Flask<br/>app.py]
    U -->|POST /api/run/algorithm| F
    F --> P1[BFS, DFS]
    F --> P2[A*, hill climbing]
    F --> P3[Minimax, CSP]
    F --> P4[K-means]
    P1 & P2 & P3 & P4 -->|steps and stats as JSON| U
```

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

# 3. Open http://localhost:5000 in your browser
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

## License

MIT. See [LICENSE](LICENSE).
