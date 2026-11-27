"""
Closest pair of campus facilities: a simple interactive simulation.

Watch brute force or divide and conquer search the same facilities.
The animation runs our real brute_force.py and divide_conquer.py:
each one reports its steps through the optional on_step parameter.
Keep this file in the same folder as those two files.

Run from the project folder:
    pip install matplotlib
    python3 simulation.py

Buttons: Play/Pause, Step, Restart, New facilities, Switch algorithm.
Click anywhere on the map to add a facility there.
"""

import math
import random

import matplotlib.pyplot as plt
from matplotlib.widgets import Button

# Our project's own algorithms
from brute_force import brute_force
from divide_conquer import divide_and_conquer

WIDTH, HEIGHT = 100, 60     # campus size in metres
N_FACILITIES = 16
STEP_MS = 300               # time between steps when playing

BLUE, AMBER, RED, GREY, INK = "#1f6f8b", "#e0a024", "#b3261e", "#8a97a5", "#1c2530"


def make_facilities(n):
    return [{"facility_id": i + 1, "name": "F" + str(i + 1),
             "x": round(random.uniform(3, WIDTH - 3), 1),
             "y": round(random.uniform(3, HEIGHT - 3), 1)}
            for i in range(n)]


def distance(a, b):
    return math.sqrt((b["x"] - a["x"]) ** 2 + (b["y"] - a["y"]) ** 2)


# ------------------------------------------------------------------
# The two algorithms come straight from our project files. Each one
# takes an optional on_step function; here it collects every step so
# the window can play them back one at a time.
# ------------------------------------------------------------------

def brute_force_steps(facilities):
    events = []
    pair, minimum = brute_force(facilities, on_step=events.append)

    steps = []
    for e in events:
        a, b = e["a"], e["b"]
        steps.append({"compare": (a, b), "pair": e["pair"], "min": e["minimum"],
                      "text": f"Compare {a['name']} and {b['name']}: "
                              f"{e['distance']:.2f} m"})
    if pair:
        steps.append({"text": "Done", "pair": pair, "min": minimum})
    return steps


def divide_conquer_steps(facilities):
    events = []
    pair, minimum = divide_and_conquer(facilities, on_step=events.append)

    # Same order divide_conquer.py sorts in, used only to shade the group
    by_x = sorted(facilities, key=lambda f: (f["x"], f["y"]))

    steps = []
    splits = []          # dividing lines of the groups we are inside
    for e in events:
        low, high = e["low"], e["high"]
        while splits and not (splits[-1][0] <= low and high <= splits[-1][1]):
            splits.pop()
        group = by_x[low:high + 1]

        if e["kind"] == "split":
            splits.append((low, high, e["midline"]))
            steps.append({"group": group, "lines": [s[2] for s in splits],
                          "text": f"Divide {len(group)} facilities at "
                                  f"x = {e['midline']} m"})
            continue

        frame = {"group": group, "lines": [s[2] for s in splits],
                 "pair": e["pair"], "min": e["minimum"]}
        if e["kind"] == "base":
            frame["compare"] = (e["a"], e["b"])
            frame["text"] = (f"Base case: {e['a']['name']} to {e['b']['name']} "
                             f"is {e['distance']:.2f} m")
        elif e["kind"] == "strip":
            frame["strip"] = (e["midline"], e["delta"], e["strip"])
            frame["text"] = (f"Halves give δ = {e['delta']:.2f} m. Only "
                             f"{len(e['strip'])} of {len(group)} facilities are "
                             f"within δ of the line.")
            strip_now = frame["strip"]
        elif e["kind"] == "strip_check":
            frame["strip"] = strip_now
            frame["compare"] = (e["a"], e["b"])
            frame["text"] = (f"Strip check: {e['a']['name']} to {e['b']['name']} "
                             f"is {e['distance']:.2f} m")
        steps.append(frame)

    if pair:
        steps.append({"text": "Done", "pair": pair, "min": minimum})
    return steps


def count_checks(steps):
    return sum(1 for s in steps if "compare" in s)


# ------------------------------------------------------------------
# The window
# ------------------------------------------------------------------

class Simulation:

    def __init__(self):
        self.mode = "Divide and conquer"
        self.playing = False

        self.fig = plt.figure(figsize=(12, 7.5))
        self.ax = self.fig.add_axes([0.06, 0.24, 0.90, 0.66])
        self.fig.canvas.mpl_connect("button_press_event", self.add_facility)

        self.info = self.fig.text(0.06, 0.155, "", fontsize=11, color=INK)
        self.counts = self.fig.text(0.06, 0.115, "", fontsize=10, color="#5d6b79",
                                    family="monospace")

        buttons = [("Play", self.play), ("Step", self.step_once),
                   ("Restart", lambda _: self.restart()),
                   ("New facilities", self.new_facilities),
                   ("Switch algorithm", self.switch)]
        self.buttons = []
        for i, (label, action) in enumerate(buttons):
            b = Button(self.fig.add_axes([0.06 + i * 0.182, 0.03, 0.17, 0.06]),
                       label, color="white", hovercolor="#e8eef3")
            b.on_clicked(action)
            self.buttons.append(b)

        self.timer = self.fig.canvas.new_timer(interval=STEP_MS)
        self.timer.add_callback(self.tick)
        self.timer.start()

        self.new_facilities(None)

    # ---- running the algorithm
    def new_facilities(self, _):
        self.facilities = make_facilities(N_FACILITIES)
        self.restart()

    def restart(self):
        self.bf_steps = brute_force_steps(self.facilities)
        self.dc_steps = divide_conquer_steps(self.facilities)
        self.steps = (self.dc_steps if self.mode == "Divide and conquer"
                      else self.bf_steps)
        self.k = 0
        self.set_playing(False)
        self.draw()

    def advance(self):
        if self.k < len(self.steps):
            self.k += 1
            return True
        return False

    # ---- buttons and clicks
    def set_playing(self, on):
        self.playing = on
        self.buttons[0].label.set_text("Pause" if on else "Play")

    def play(self, _):
        if self.k >= len(self.steps):
            self.k = 0
        self.set_playing(not self.playing)
        self.draw()

    def step_once(self, _):
        self.set_playing(False)
        self.advance()
        self.draw()

    def switch(self, _):
        self.mode = ("Brute force" if self.mode == "Divide and conquer"
                     else "Divide and conquer")
        self.restart()

    def add_facility(self, event):
        if event.inaxes is not self.ax:
            return
        n = len(self.facilities) + 1
        self.facilities.append({"facility_id": n, "name": "F" + str(n),
                                "x": round(event.xdata, 1),
                                "y": round(event.ydata, 1)})
        self.restart()

    def tick(self):
        if self.playing:
            if not self.advance():
                self.set_playing(False)
            self.draw()

    # ---- drawing
    def draw(self):
        ax = self.ax
        ax.clear()
        ax.set_xlim(0, WIDTH)
        ax.set_ylim(0, HEIGHT)
        ax.set_aspect("equal", adjustable="box")
        ax.grid(True, color="#e3e7eb")
        ax.set_xlabel("x (metres)")
        ax.set_ylabel("y (metres)")
        ax.set_title(f"Closest Pair of Campus Facilities: {self.mode}",
                     fontsize=14, fontweight="bold", pad=12)

        s = self.steps[self.k - 1] if self.k > 0 else {}
        done = self.k == len(self.steps) and self.k > 0

        # Group being solved, dividing lines and strip (divide and conquer only)
        group_ids = None
        if "group" in s and not done:
            group = s["group"]
            group_ids = {f["facility_id"] for f in group}
            ax.axvspan(min(f["x"] for f in group) - 1.5,
                       max(f["x"] for f in group) + 1.5, color=BLUE, alpha=0.08)
            for i, x in enumerate(s["lines"]):
                last = i == len(s["lines"]) - 1
                ax.axvline(x, color=BLUE, linewidth=2.5 if last else 1,
                           linestyle="-" if last else "--",
                           alpha=1 if last else 0.4)
        strip_ids = set()
        if "strip" in s and not done:
            midline, delta, strip = s["strip"]
            ax.axvspan(midline - delta, midline + delta, color=AMBER, alpha=0.25)
            strip_ids = {f["facility_id"] for f in strip}

        # Closest pair so far (red) and the pair being measured (dashed)
        pair = s.get("pair")
        if pair:
            ax.plot([pair[0]["x"], pair[1]["x"]], [pair[0]["y"], pair[1]["y"]],
                    color=RED, linewidth=4 if done else 3, zorder=3)
        if "compare" in s and not done:
            a, b = s["compare"]
            ax.plot([a["x"], b["x"]], [a["y"], b["y"]], color=GREY,
                    linestyle="--", linewidth=1.5, zorder=3)

        # Facilities
        pair_ids = {f["facility_id"] for f in pair} if pair else set()
        for f in self.facilities:
            colour = (RED if f["facility_id"] in pair_ids else
                      AMBER if f["facility_id"] in strip_ids else INK)
            faded = group_ids is not None and f["facility_id"] not in group_ids
            ax.scatter(f["x"], f["y"], s=60, color=colour, zorder=4,
                       alpha=0.25 if faded else 1, edgecolors="white")
            ax.annotate(f["name"], (f["x"], f["y"]), xytext=(5, 4),
                        textcoords="offset points", fontsize=8, color="#5d6b79",
                        alpha=0.3 if faded else 1)

        # Text under the map
        if done and pair:
            self.info.set_text(f"Done. Closest facilities: {pair[0]['name']} and "
                               f"{pair[1]['name']}, {s['min']:.2f} m apart.")
        elif self.k == 0:
            self.info.set_text("Press Play or Step to start. "
                               "Click the map to add a facility.")
        else:
            self.info.set_text(s["text"])
        self.counts.set_text(
            f"Step {self.k} of {len(self.steps)}    |    Distance checks:  "
            f"brute force {count_checks(self.bf_steps)}   "
            f"divide and conquer {count_checks(self.dc_steps)}")
        self.fig.canvas.draw_idle()


if __name__ == "__main__":
    app = Simulation()
    plt.show()
