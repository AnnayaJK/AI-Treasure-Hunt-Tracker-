"""
AI Treasure Hunt Tracker
========================
Maze game where DFS, BFS, and A* search for hidden treasure.
Features: fog-of-war, animated exploration, speed control, race mode, score tracking.
"""

import tkinter as tk
from tkinter import messagebox
import random
import heapq
from collections import deque

# ── Constants ─────────────────────────────────────────────────────────────────
CELL  = 40
ROWS  = 15
COLS  = 20

C_WALL     = "#1a1a2e"
C_FOG      = "#2d2d44"
C_FLOOR    = "#16213e"
C_START    = "#4ecca3"
C_TREASURE = "#ffd700"
C_TEXT     = "#eaeaea"
C_BG       = "#0d0d1a"

ALGO_INFO = {
    "DFS": {
        "color":    "#e94560",
        "frontier": "#7a1f30",
        "label":    "DFS  Risky Explorer",
        "desc":     "Dives deep before backtracking. Fast but rarely optimal.",
    },
    "BFS": {
        "color":    "#4ecca3",
        "frontier": "#1f6655",
        "label":    "BFS  Safe Explorer",
        "desc":     "Sweeps level by level. Guarantees the shortest path.",
    },
    "A*": {
        "color":    "#ffd700",
        "frontier": "#7a6500",
        "label":    "A*   Intelligent Hunter",
        "desc":     "Heuristic-guided. Optimal and efficient.",
    },
}


# ── Maze Generator ────────────────────────────────────────────────────────────
def generate_maze(rows, cols):
    grid = [[1] * cols for _ in range(rows)]

    def carve(r, c):
        grid[r][c] = 0
        dirs = [(0, 2), (0, -2), (2, 0), (-2, 0)]
        random.shuffle(dirs)
        for dr, dc in dirs:
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == 1:
                grid[r + dr // 2][c + dc // 2] = 0
                carve(nr, nc)

    carve(1, 1)
    grid[1][1] = 0
    grid[rows - 2][cols - 2] = 0
    return grid


# ── Search Algorithms (generators) ───────────────────────────────────────────
def dfs(grid, start, goal):
    stack, visited, parent = [start], set(), {start: None}
    while stack:
        node = stack.pop()
        if node in visited:
            continue
        visited.add(node)
        yield visited.copy(), set(stack), None
        if node == goal:
            path, cur = [], node
            while cur is not None:
                path.append(cur); cur = parent[cur]
            yield visited.copy(), set(), list(reversed(path))
            return
        r, c = node
        for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nr, nc = r + dr, c + dc
            if (0 <= nr < len(grid) and 0 <= nc < len(grid[0])
                    and grid[nr][nc] == 0 and (nr, nc) not in visited):
                stack.append((nr, nc))
                if (nr, nc) not in parent:
                    parent[(nr, nc)] = node
    yield visited.copy(), set(), []


def bfs(grid, start, goal):
    queue, visited, parent = deque([start]), {start}, {start: None}
    while queue:
        node = queue.popleft()
        yield visited.copy(), set(queue), None
        if node == goal:
            path, cur = [], node
            while cur is not None:
                path.append(cur); cur = parent[cur]
            yield visited.copy(), set(), list(reversed(path))
            return
        r, c = node
        for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nr, nc = r + dr, c + dc
            if (0 <= nr < len(grid) and 0 <= nc < len(grid[0])
                    and grid[nr][nc] == 0 and (nr, nc) not in visited):
                visited.add((nr, nc))
                parent[(nr, nc)] = node
                queue.append((nr, nc))
    yield visited.copy(), set(), []


def astar(grid, start, goal):
    def h(a, b):
        return abs(a[0] - b[0]) + abs(a[1] - b[1])

    open_set = [(h(start, goal), 0, start)]
    visited, parent, g_score = set(), {start: None}, {start: 0}
    while open_set:
        _, g, node = heapq.heappop(open_set)
        if node in visited:
            continue
        visited.add(node)
        frontier = {item[2] for item in open_set}
        yield visited.copy(), frontier, None
        if node == goal:
            path, cur = [], node
            while cur is not None:
                path.append(cur); cur = parent[cur]
            yield visited.copy(), set(), list(reversed(path))
            return
        r, c = node
        for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nr, nc = r + dr, c + dc
            if (0 <= nr < len(grid) and 0 <= nc < len(grid[0])
                    and grid[nr][nc] == 0 and (nr, nc) not in visited):
                ng = g + 1
                if ng < g_score.get((nr, nc), float("inf")):
                    g_score[(nr, nc)] = ng
                    parent[(nr, nc)] = node
                    heapq.heappush(open_set,
                                   (ng + h((nr, nc), goal), ng, (nr, nc)))
    yield visited.copy(), set(), []


GENERATORS = {"DFS": dfs, "BFS": bfs, "A*": astar}


# ── Application ───────────────────────────────────────────────────────────────
class TreasureHuntApp:
    def __init__(self, root):
        self.root = root
        self.root.title("AI Treasure Hunt Tracker")
        self.root.configure(bg=C_BG)
        self.root.resizable(False, False)
        self._after_id  = None
        self._gen       = None          # single-algo generator
        self._race_gens = {}            # race mode generators
        self._mode      = "single"      # "single" | "race"
        self._build_ui()
        self.new_game()

    # ── UI ────────────────────────────────────────────────────────────────────
    def _build_ui(self):
        # ── Title bar ────────────────────────────────────────────────────────
        top = tk.Frame(self.root, bg=C_BG, pady=6)
        top.pack(fill="x")
        tk.Label(top, text="  AI Treasure Hunt Tracker",
                 font=("Consolas", 16, "bold"),
                 bg=C_BG, fg=C_TREASURE).pack(side="left", padx=14)

        # ── Controls ─────────────────────────────────────────────────────────
        ctrl = tk.Frame(top, bg=C_BG)
        ctrl.pack(side="right", padx=14)

        # Algorithm radio buttons
        tk.Label(ctrl, text="Algorithm:", font=("Consolas", 10),
                 bg=C_BG, fg=C_TEXT).pack(side="left")
        self.algo_var = tk.StringVar(value="A*")
        for algo in ["DFS", "BFS", "A*"]:
            tk.Radiobutton(
                ctrl, text=algo, variable=self.algo_var, value=algo,
                font=("Consolas", 10, "bold"),
                bg=C_BG, fg=ALGO_INFO[algo]["color"],
                selectcolor=C_BG, activebackground=C_BG,
                activeforeground=ALGO_INFO[algo]["color"],
            ).pack(side="left", padx=4)

        # Buttons
        for text, cmd, bg in [
            ("New Maze", self.new_game,      "#1f4068"),
            ("Search!",  self.start_search,  "#e94560"),
            ("RACE!",    self.start_race,     "#533483"),
        ]:
            btn = tk.Button(ctrl, text=text, command=cmd,
                            font=("Consolas", 10, "bold"),
                            bg=bg, fg="white", relief="flat",
                            padx=8, pady=3, cursor="hand2")
            btn.pack(side="left", padx=(8, 0))
            if text == "Search!":
                self.btn_run  = btn
            elif text == "RACE!":
                self.btn_race = btn

        # ── Canvas ───────────────────────────────────────────────────────────
        self.canvas = tk.Canvas(
            self.root, width=COLS * CELL, height=ROWS * CELL,
            bg=C_WALL, highlightthickness=0)
        self.canvas.pack()

        # ── Speed slider ─────────────────────────────────────────────────────
        spd_frame = tk.Frame(self.root, bg=C_BG, pady=4)
        spd_frame.pack(fill="x")
        tk.Label(spd_frame, text="Speed:", font=("Consolas", 10),
                 bg=C_BG, fg="#888").pack(side="left", padx=(14, 4))
        tk.Label(spd_frame, text="Slow", font=("Consolas", 9),
                 bg=C_BG, fg="#555").pack(side="left")
        self.speed_var = tk.IntVar(value=80)
        tk.Scale(spd_frame, from_=200, to=5,
                 orient="horizontal", variable=self.speed_var,
                 length=160, bg=C_BG, fg=C_TEXT,
                 troughcolor="#1f4068", highlightthickness=0,
                 showvalue=False, sliderlength=16).pack(side="left", padx=4)
        tk.Label(spd_frame, text="Fast", font=("Consolas", 9),
                 bg=C_BG, fg="#555").pack(side="left")

        # ── Info bar ─────────────────────────────────────────────────────────
        info = tk.Frame(self.root, bg=C_BG, pady=2)
        info.pack(fill="x")
        self.lbl_algo = tk.Label(info, text="",
                                 font=("Consolas", 11, "bold"),
                                 bg=C_BG, fg=C_TREASURE)
        self.lbl_algo.pack(side="left", padx=14)
        self.lbl_desc = tk.Label(info, text="", font=("Consolas", 9),
                                 bg=C_BG, fg=C_TEXT,
                                 wraplength=500, justify="left")
        self.lbl_desc.pack(side="left", padx=4)

        # ── Score bar ────────────────────────────────────────────────────────
        sf = tk.Frame(self.root, bg=C_BG, pady=4)
        sf.pack(fill="x")
        for label, attr in [("Steps:", "lbl_steps"),
                             ("Path:",  "lbl_path"),
                             ("Score:", "lbl_score")]:
            tk.Label(sf, text=label, font=("Consolas", 10),
                     bg=C_BG, fg="#888").pack(side="left", padx=(14, 2))
            lbl = tk.Label(sf, text="--", font=("Consolas", 10, "bold"),
                           bg=C_BG, fg=C_TEXT)
            lbl.pack(side="left", padx=(0, 14))
            setattr(self, attr, lbl)

        # ── Legend ───────────────────────────────────────────────────────────
        leg = tk.Frame(self.root, bg=C_BG, pady=4)
        leg.pack(fill="x")
        legend_items = [
            ("Start",    C_START),
            ("Treasure", C_TREASURE),
            ("DFS",      ALGO_INFO["DFS"]["color"]),
            ("BFS",      ALGO_INFO["BFS"]["color"]),
            ("A*",       ALGO_INFO["A*"]["color"]),
            ("Fog",      C_FOG),
        ]
        for name, color in legend_items:
            tk.Label(leg, text="*", font=("Consolas", 14),
                     bg=C_BG, fg=color).pack(side="left", padx=(10, 1))
            tk.Label(leg, text=name, font=("Consolas", 9),
                     bg=C_BG, fg=C_TEXT).pack(side="left", padx=(0, 4))

    # ── Game ──────────────────────────────────────────────────────────────────
    def new_game(self):
        self._stop_animation()
        self.grid  = generate_maze(ROWS, COLS)
        self.start = (1, 1)
        self.goal  = (ROWS - 2, COLS - 2)
        self.fog   = [[True] * COLS for _ in range(ROWS)]
        self._reveal_fog(self.start, radius=2)
        for attr in ("lbl_steps", "lbl_path", "lbl_score"):
            getattr(self, attr).config(text="--")
        self.lbl_algo.config(text="Pick an algorithm and hit Search! or RACE!")
        self.lbl_desc.config(text="")
        self._draw_grid()

    def _reveal_fog(self, pos, radius=2):
        r, c = pos
        for dr in range(-radius, radius + 1):
            for dc in range(-radius, radius + 1):
                nr, nc = r + dr, c + dc
                if 0 <= nr < ROWS and 0 <= nc < COLS:
                    self.fog[nr][nc] = False

    # ── Drawing ───────────────────────────────────────────────────────────────
    def _draw_grid(self, layers=None, path=None, path_color=None):
        """
        layers : list of (visited_set, frontier_set, algo_name)
        path   : list of (r,c) for the winning path
        """
        layers     = layers or []
        path_set   = set(path) if path else set()

        # Build per-cell colour maps from layers
        visited_color  = {}
        frontier_color = {}
        for visited, frontier, algo in layers:
            vc = ALGO_INFO[algo]["color"]
            fc = ALGO_INFO[algo]["frontier"]
            for pos in visited:
                visited_color[pos] = vc
            for pos in frontier:
                frontier_color[pos] = fc

        self.canvas.delete("all")
        for r in range(ROWS):
            for c in range(COLS):
                x1, y1 = c * CELL, r * CELL
                pos = (r, c)
                if self.fog[r][c]:
                    color = C_FOG
                elif pos == self.start:
                    color = C_START
                elif pos == self.goal:
                    color = C_TREASURE
                elif pos in path_set:
                    color = path_color or "#ffffff"
                elif pos in visited_color:
                    color = visited_color[pos]
                elif pos in frontier_color:
                    color = frontier_color[pos]
                elif self.grid[r][c] == 1:
                    color = C_WALL
                else:
                    color = C_FLOOR
                self.canvas.create_rectangle(
                    x1, y1, x1 + CELL, y1 + CELL,
                    fill=color, outline="#0d0d1a", width=1)

        # Labels
        sr, sc = self.start
        if not self.fog[sr][sc]:
            self.canvas.create_text(
                sc * CELL + CELL // 2, sr * CELL + CELL // 2,
                text="S", font=("Consolas", 13, "bold"), fill="#0d0d1a")
        gr, gc = self.goal
        if not self.fog[gr][gc]:
            self.canvas.create_text(
                gc * CELL + CELL // 2, gr * CELL + CELL // 2,
                text="$", font=("Consolas", 14, "bold"), fill="#0d0d1a")

        # Path arrows
        if path and len(path) > 1:
            col = path_color or "#ffffff"
            for i in range(len(path) - 1):
                r1, c1 = path[i]
                r2, c2 = path[i + 1]
                if not self.fog[r1][c1]:
                    self.canvas.create_line(
                        c1 * CELL + CELL // 2, r1 * CELL + CELL // 2,
                        c2 * CELL + CELL // 2, r2 * CELL + CELL // 2,
                        fill=col, width=2, arrow=tk.LAST,
                        arrowshape=(8, 10, 4))

    # ── Single-algo search ────────────────────────────────────────────────────
    def start_search(self):
        self._stop_animation()
        self._mode = "single"
        algo = self.algo_var.get()
        info = ALGO_INFO[algo]
        self.lbl_algo.config(text=info["label"], fg=info["color"])
        self.lbl_desc.config(text=info["desc"])
        for attr in ("lbl_steps", "lbl_path", "lbl_score"):
            getattr(self, attr).config(text="...")
        self.fog = [[True] * COLS for _ in range(ROWS)]
        self._reveal_fog(self.start, radius=2)
        self._single_algo = algo
        self._gen = GENERATORS[algo](self.grid, self.start, self.goal)
        self.btn_run.config(state="disabled")
        self.btn_race.config(state="disabled")
        self._animate_single()

    def _animate_single(self):
        if self._gen is None:
            return
        try:
            visited, frontier, path = next(self._gen)
            algo = self._single_algo
            for pos in visited:
                self._reveal_fog(pos, radius=1)
            layers = [(visited, frontier, algo)]
            if path is not None:
                self._reveal_fog(self.goal, radius=3)
                self._draw_grid(layers, path, ALGO_INFO[algo]["color"])
                self._show_result(visited, path)
                self.btn_run.config(state="normal")
                self.btn_race.config(state="normal")
                return
            self._draw_grid(layers)
            self._after_id = self.root.after(
                self.speed_var.get(), self._animate_single)
        except StopIteration:
            self.btn_run.config(state="normal")
            self.btn_race.config(state="normal")

    # ── Race mode ─────────────────────────────────────────────────────────────
    def start_race(self):
        self._stop_animation()
        self._mode = "race"
        self.lbl_algo.config(
            text="RACE MODE  —  DFS vs BFS vs A*", fg="#cc88ff")
        self.lbl_desc.config(
            text="All three algorithms race to the treasure simultaneously!")
        for attr in ("lbl_steps", "lbl_path", "lbl_score"):
            getattr(self, attr).config(text="...")
        self.fog = [[True] * COLS for _ in range(ROWS)]
        self._reveal_fog(self.start, radius=2)

        # One generator per algorithm, track state separately
        self._race_gens = {
            algo: {
                "gen":      GENERATORS[algo](self.grid, self.start, self.goal),
                "visited":  set(),
                "frontier": set(),
                "done":     False,
                "path":     None,
                "steps":    0,
            }
            for algo in ["DFS", "BFS", "A*"]
        }
        self._race_winner = None
        self.btn_run.config(state="disabled")
        self.btn_race.config(state="disabled")
        self._animate_race()

    def _animate_race(self):
        if not self._race_gens:
            return

        all_done = True
        for algo, state in self._race_gens.items():
            if state["done"]:
                continue
            all_done = False
            try:
                visited, frontier, path = next(state["gen"])
                state["visited"]  = visited
                state["frontier"] = frontier
                state["steps"]   += 1
                for pos in visited:
                    self._reveal_fog(pos, radius=1)
                if path is not None:
                    state["done"] = True
                    state["path"] = path
                    if self._race_winner is None:
                        self._race_winner = algo
            except StopIteration:
                state["done"] = True

        layers = [
            (s["visited"], s["frontier"], algo)
            for algo, s in self._race_gens.items()
        ]
        self._draw_grid(layers)

        # Check if winner found
        if self._race_winner:
            winner = self._race_winner
            wstate = self._race_gens[winner]
            self._reveal_fog(self.goal, radius=3)
            self._draw_grid(layers, wstate["path"], ALGO_INFO[winner]["color"])
            self._announce_race_winner(winner, wstate)
            self.btn_run.config(state="normal")
            self.btn_race.config(state="normal")
            return

        if all_done:
            self.lbl_algo.config(text="No path found for any algorithm!")
            self.btn_run.config(state="normal")
            self.btn_race.config(state="normal")
            return

        self._after_id = self.root.after(
            self.speed_var.get(), self._animate_race)

    def _announce_race_winner(self, winner, state):
        info     = ALGO_INFO[winner]
        path_len = len(state["path"]) - 1 if state["path"] else 0
        steps    = len(state["visited"])
        score    = max(0, 1000 - steps * 2 - path_len * 3)

        self.lbl_algo.config(
            text=f"WINNER: {info['label']}!", fg=info["color"])
        self.lbl_desc.config(
            text="  |  ".join(
                f"{a}: {len(self._race_gens[a]['visited'])} steps"
                for a in ["DFS", "BFS", "A*"]
            ))
        self.lbl_steps.config(text=str(steps))
        self.lbl_path.config(text=str(path_len))
        self.lbl_score.config(text=str(score))

    # ── Helpers ───────────────────────────────────────────────────────────────
    def _stop_animation(self):
        if self._after_id:
            self.root.after_cancel(self._after_id)
            self._after_id = None
        self._gen       = None
        self._race_gens = {}

    def _show_result(self, visited, path):
        steps    = len(visited)
        path_len = len(path) - 1 if path else 0
        score    = max(0, 1000 - steps * 2 - path_len * 3) if path_len > 0 else 0
        self.lbl_steps.config(text=str(steps))
        self.lbl_path.config(text=str(path_len) if path_len else "No path!")
        self.lbl_score.config(text=str(score) if path_len else "0")
        if not path:
            messagebox.showinfo("No Path", "The treasure is unreachable!")


# ── Entry Point ───────────────────────────────────────────────────────────────
if __name__ == "__main__":
    root = tk.Tk()
    TreasureHuntApp(root)
    root.mainloop()
