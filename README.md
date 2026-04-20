# 🏴‍☠️ AI Treasure Hunt Tracker

A maze-based game that visualizes how different AI search algorithms find hidden treasure — built with Python and Tkinter.

![Python](https://img.shields.io/badge/Python-3.x-blue?logo=python) ![Tkinter](https://img.shields.io/badge/GUI-Tkinter-orange) ![License](https://img.shields.io/badge/License-MIT-green)

---

## 🎮 What It Does

A random maze is generated every time you play. The treasure is hidden under **fog-of-war** and the algorithm has to find it. You can watch three different AI strategies explore the maze in real time — and even race them against each other.

---

## ✨ Features

- 🗺️ **Random maze generation** — recursive backtracker, different every time
- 🌫️ **Fog-of-war** — the map is hidden until the algorithm explores it
- 🤖 **Three search algorithms** with distinct personalities:
  - 🔴 **DFS** — Risky Explorer: dives deep before backtracking, fast but chaotic
  - 🟢 **BFS** — Safe Explorer: sweeps level by level, guarantees shortest path
  - 🟡 **A\*** — Intelligent Hunter: heuristic-guided, heads straight for the treasure
- 🏁 **Race Mode** — all three algorithms run simultaneously on the same maze, each in its own colour. First to the treasure wins
- ⚡ **Speed slider** — from slow (watch every step) to fast (near-instant)
- 📊 **Score tracking** — steps explored, path length, and score after each run

---

## 🚀 Getting Started

### Prerequisites

- Python 3.x (Tkinter is included in the standard library — no installs needed)

### Run

```bash
python treasure_hunt.py
```

---

## 🕹️ How to Play

| Action | What happens |
|---|---|
| Pick **DFS / BFS / A\*** | Select which algorithm to watch |
| Click **Search!** | Runs the selected algorithm, lifts fog as it explores |
| Click **RACE!** | All 3 algorithms run at once — watch them compete |
| Drag **Speed slider** | Control animation speed (Slow ↔ Fast) |
| Click **New Maze** | Generate a fresh random maze |

---

## 🧠 Algorithm Comparison

| Algorithm | Strategy | Path Quality | Exploration |
|---|---|---|---|
| DFS | Depth-first stack | Non-optimal | Fewest cells, erratic |
| BFS | Breadth-first queue | Shortest path | Spreads evenly outward |
| A\* | Heuristic (Manhattan distance) | Shortest path | Focused toward goal |

The **Race Mode** is the best way to see the difference — you can watch all three strategies spread across the map at the same time.

---

## 🎨 Colour Guide

| Colour | Meaning |
|---|---|
| 🟢 Teal | Start position |
| 🟡 Gold | Treasure |
| 🔴 Red | DFS visited / path |
| 🟢 Green | BFS visited / path |
| 🟡 Yellow | A\* visited / path |
| 🔵 Dark blue | Fog of war |

---

## 📁 Project Structure

```
treasure_hunt.py   # entire project — ~350 lines, no dependencies
README.md
```

---

## 📜 License

MIT — free to use, modify, and share.
