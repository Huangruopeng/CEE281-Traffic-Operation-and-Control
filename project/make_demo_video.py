#!/usr/bin/env python3
"""Demo video for the final presentation: the same arrivals (seed 281) with human drivers, 70% CACC and 100% ACC.

The three cases are built exactly as in the live view (live_visualization/server.py: run 4 = 1,900 + 700 veh/h,
T = 1.0 s, no ramp meter) and stepped with the same simulator code as every experiment.
Usage (from this folder):  python make_demo_video.py   [needs ffmpeg on the PATH]
Writes outputs/demo/demo_seed281.mp4 and a still of the last frame (demo_seed281_end.png).
"""

from __future__ import annotations

import json
from pathlib import Path
import shutil
import subprocess

import matplotlib
matplotlib.use("Agg")
from matplotlib import font_manager
from matplotlib.collections import PolyCollection
import matplotlib.pyplot as plt
import numpy as np

from live_visualization.server import build_case

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "outputs" / "demo"
SEED = 281
CASES = [  # (CAV share, design, title, subtitle, color)
    (0.0, "cacc", "Human drivers", "today: all cars driven by people", "#3F4A54"),
    (0.7, "cacc", "70% CACC", "radar + V2V; 30% human drivers", "#2563A8"),
    (1.0, "acc", "100% ACC", "radar only, no V2V", "#C46A1C"),
]
HUMAN = "#9AA4AB"
SLOW_KMH, MID_KMH = 40.0, 70.0
SPEED_COLORS = {"free": "#3A9D5D", "mid": "#E3A21A", "slow": "#D23B2F", "none": "#DDE2E6"}
FPS, STEPS_PER_FRAME = 25, 5          # 5 x 0.1 s = 0.5 s of traffic per frame: 12.5 x real time
END_S = 600.0                         # 10 min: arrivals stop, queues are longest
HOLD_START, HOLD_END = 2.0, 5.0       # seconds of still frames
ENTRY_M = 150.0                       # slow cars closer than this to the road entrance: entrance queue
W, H = 1920, 1080
BIN_M = 25.0
INK, MUTED = "#1F2A33", "#56626C"


def use_font() -> None:
    for path in Path("/usr/share/texmf/fonts/opentype/public/tex-gyre").glob("texgyreheros-*.otf"):
        font_manager.fontManager.addfont(str(path))
    names = {f.name for f in font_manager.fontManager.ttflist}
    plt.rcParams["font.family"] = next(n for n in ("TeX Gyre Heros", "Liberation Sans", "DejaVu Sans") if n in names)


def counts(sim) -> dict:
    """Cars waiting at the merge (slower than 40 km/h upstream of it, plus the ramp storage) and at the road
    entrance (slow cars in its first 150 m plus cars not yet able to enter). The batch metric waiting_at_10min_veh
    is the sum of both."""
    x_merge = float(sim.cfg["ramp_position_m"])
    slow = [v.x for v in sim.vehicles if v.x < x_merge and v.v * 3.6 < SLOW_KMH]
    at_merge = sum(1 for x in slow if x >= ENTRY_M) + len(sim.ramp_queue)
    at_entry = sum(1 for x in slow if x < ENTRY_M) + len(sim.mainline_queue)
    return {"merge": at_merge, "entry": at_entry, "ramp": len(sim.ramp_queue)}


def simulate() -> list[list[dict]]:
    config = json.loads((ROOT / "configs" / "scenarios.json").read_text(encoding="utf-8"))
    frames = []
    for p, design, title, _, _ in CASES:
        sim, _ = build_case(config, {"run": 4, "penetration": p, "design": design, "meter": "none", "seed": SEED})
        rows = []
        while True:
            rows.append({"t": sim.time_s, "x": np.array([v.x for v in sim.vehicles]),
                         "v": np.array([v.v for v in sim.vehicles]), "cav": np.array([v.cav for v in sim.vehicles]),
                         **counts(sim)})
            if sim.time_s >= END_S - 1e-9:
                break
            for _ in range(STEPS_PER_FRAME):
                sim.step()
        frames.append(rows)
        start = next((r["t"] for r in rows if r["merge"] >= 10), None)
        print(f"{title}: 10+ cars waiting at the merge from {start} s; at 10 min {rows[-1]['merge']} at the merge, "
              f"{rows[-1]['entry']} at the entrance", flush=True)
    return frames


def speed_band(x: np.ndarray, v: np.ndarray, edges: np.ndarray) -> list[str]:
    """Road color by local speed, like a traffic map: mean speed of the cars in each 25 m bin (no car = gray)."""
    colors = []
    idx = np.digitize(x, edges) - 1
    for b in range(len(edges) - 1):
        s = v[idx == b]
        if len(s) == 0:
            colors.append(SPEED_COLORS["none"])
            continue
        kmh = 3.6 * float(s.mean())
        colors.append(SPEED_COLORS["slow" if kmh < SLOW_KMH else "mid" if kmh < MID_KMH else "free"])
    return colors


def build_figure(frames: list[list[dict]]):
    """The figure and a function that draws frame i into it."""
    use_font()
    fig = plt.figure(figsize=(W / 100, H / 100), dpi=100, facecolor="white")
    fig.text(0.04, 0.935, "Same arrivals, three designs", fontsize=32, weight="bold", color=INK)
    fig.text(0.04, 0.893, "1,900 mainline + 700 ramp veh/h for 10 min (seed 281) · same simulator code as every "
             "experiment · 12.5× real time", fontsize=16, color=MUTED)
    clock = fig.text(0.96, 0.925, "", fontsize=44, weight="bold", ha="right", color=INK)

    # color key, one line
    y, x0 = 0.842, 0.20
    items = [("label", "cars:"), ("rect", HUMAN, "human"), ("rect", CASES[1][4], "CACC"),
             ("rect", CASES[2][4], "ACC"), ("label", "road speed:"), ("band", SPEED_COLORS["free"], "> 70 km/h"),
             ("band", SPEED_COLORS["mid"], "40–70"), ("band", SPEED_COLORS["slow"], "< 40 km/h = queue")]
    for item in items:
        if item[0] == "label":
            x0 += 0.0 if x0 == 0.20 else 0.025
            fig.text(x0, y, item[1], fontsize=14, color=MUTED)
            x0 += 0.0065 * len(item[1]) + 0.006
            continue
        kind, col, txt = item
        w = 0.005 if kind == "rect" else 0.016
        hgt = 0.022 if kind == "rect" else 0.009
        fig.patches.append(plt.Rectangle((x0, y + (0.0 if kind == "rect" else 0.006)), w, hgt,
                                         transform=fig.transFigure, color=col))
        t = fig.text(x0 + w + 0.005, y, txt, fontsize=14, color=INK)
        x0 += w + 0.012 + 0.0062 * len(txt)

    edges = np.arange(0.0, 2500.0 + BIN_M, BIN_M)
    bin_verts = [[(a, -0.95), (b, -0.95), (b, -0.62), (a, -0.62)] for a, b in zip(edges[:-1], edges[1:])]
    tops = [0.665, 0.495, 0.325]
    cars, bands, ramp_boxes, numbers, notes = [], [], [], [], []
    for k, (p, design, title, sub, col) in enumerate(CASES):
        ax = fig.add_axes([0.20, tops[k], 0.64, 0.135])
        ax.set_xlim(-20, 2520)
        ax.set_ylim(-2.6, 1.6)
        ax.axis("off")
        ax.fill_between([0, 2500], -0.55, 0.55, color="#F1F3F5", zorder=0)
        ax.plot([1600, 1440], [-0.62, -2.3], color="#CDD3D8", lw=6, solid_capstyle="butt", zorder=0)
        ax.plot([1600, 1600], [-1.0, 1.0], color=INK, lw=1.3, ls=(0, (3, 3)), zorder=3)
        if k == 0:
            ax.text(1600, 1.15, "merge (bottleneck)", ha="center", va="bottom", fontsize=13, color=INK)
            ax.text(0, 1.15, "road entrance", ha="left", va="bottom", fontsize=13, color=MUTED)
            ax.text(2500, 1.15, "2.5 km", ha="right", va="bottom", fontsize=13, color=MUTED)
        ax.text(1425, -2.45, "on-ramp", ha="right", va="bottom", fontsize=12, color=MUTED)
        band = PolyCollection(bin_verts, linewidths=0, zorder=1)
        car = PolyCollection([], linewidths=0, zorder=2)
        box = PolyCollection([], linewidths=0, facecolors=HUMAN, zorder=2)
        for c in (band, car, box):
            ax.add_collection(c)
        fig.text(0.04, tops[k] + 0.085, title, fontsize=24, weight="bold", color=col)
        fig.text(0.04, tops[k] + 0.052, sub, fontsize=14, color=MUTED)
        notes.append(fig.text(0.04, tops[k] + 0.02, "", fontsize=13, color=MUTED))
        numbers.append(fig.text(0.965, tops[k] + 0.06, "", fontsize=40, weight="bold", ha="right", color=col))
        fig.text(0.965, tops[k] + 0.03, "cars waiting\nat the merge", fontsize=13, ha="right", va="top", color=MUTED,
                 linespacing=1.1)
        cars.append(car); bands.append(band); ramp_boxes.append(box)

    chart = fig.add_axes([0.20, 0.07, 0.64, 0.2])
    chart.set_xlim(0, END_S / 60)
    ymax = max(max(r["merge"] for r in rows) for rows in frames)
    chart.set_ylim(0, 1.15 * ymax)
    chart.set_xlabel("time [min]", fontsize=14, color=MUTED, labelpad=2)
    chart.set_ylabel("cars waiting\nat the merge", fontsize=14, color=MUTED)
    chart.set_xticks(range(0, int(END_S / 60) + 1))
    chart.tick_params(labelsize=13, colors=MUTED)
    for s in ("top", "right"):
        chart.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        chart.spines[s].set_color("#9AA3AA")
    chart.grid(axis="y", color="#E6E9EC", lw=0.8)
    lines = [chart.plot([], [], color=CASES[k][4], lw=3)[0] for k in range(3)]
    tags = [chart.text(0, 0, "", fontsize=14, color=CASES[k][4], weight="bold", va="center") for k in range(3)]
    t_all = [np.array([r["t"] for r in rows]) / 60 for rows in frames]
    w_all = [np.array([r["merge"] for r in rows]) for rows in frames]

    def draw(i: int) -> None:
        t = frames[0][i]["t"]
        clock.set_text(f"{int(t // 60)}:{int(t % 60):02d} min")
        for k in range(3):
            r = frames[k][i]
            x, v, cav = r["x"], r["v"], r["cav"]
            cars[k].set_verts([[(a - 5, -0.45), (a, -0.45), (a, 0.45), (a - 5, 0.45)] for a in x])
            cars[k].set_facecolors([CASES[k][4] if c else HUMAN for c in cav] if len(x) else [])
            bands[k].set_facecolors(speed_band(x, v, edges))
            boxes = []
            for j in range(min(r["ramp"], 35)):     # cars in the ramp storage, back from the merge along the ramp
                f = 0.08 + 0.026 * j
                cx, cy = 1600 - 160 * f, -0.62 - 1.68 * f
                boxes.append([(cx - 7, cy - 0.17), (cx + 7, cy - 0.17), (cx + 7, cy + 0.17), (cx - 7, cy + 0.17)])
            ramp_boxes[k].set_verts(boxes)
            numbers[k].set_text(f"{r['merge']}")
            extra = [f"on the ramp: {r['ramp']}"] if r["ramp"] else []
            if r["entry"] >= 5:
                extra.append(f"held at the road entrance: {r['entry']}")
            notes[k].set_text(" · ".join(extra))
            lines[k].set_data(t_all[k][: i + 1], w_all[k][: i + 1])
            tags[k].set_text(CASES[k][2] if t > 20 else "")
        y_prev = -np.inf                         # line labels: keep them at least 10 cars apart
        for k in sorted(range(3), key=lambda k: w_all[k][i]):
            y_prev = max(w_all[k][i], y_prev + 10)
            tags[k].set_position((t_all[k][i] + 0.06, y_prev))

    return fig, draw


def render(frames: list[list[dict]], path: Path) -> None:
    fig, draw = build_figure(frames)
    ffmpeg = shutil.which("ffmpeg")
    if ffmpeg is None:
        raise SystemExit("ffmpeg not found on the PATH")
    cmd = [ffmpeg, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20",
           "-preset", "medium", "-movflags", "+faststart", str(path)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    n = len(frames[0])
    order = [0] * int(HOLD_START * FPS) + list(range(n)) + [n - 1] * int(HOLD_END * FPS)
    last, buf = None, b""
    for i in order:
        if i != last:
            draw(i)
            fig.canvas.draw()
            buf = bytes(fig.canvas.buffer_rgba())
            last = i
        proc.stdin.write(buf)
    proc.stdin.close()
    proc.wait()
    fig.savefig(path.with_name(path.stem + "_end.png"), dpi=100)
    print(f"wrote {path} ({len(order) / FPS:.0f} s)")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    render(simulate(), OUT / "demo_seed281.mp4")


if __name__ == "__main__":
    main()
