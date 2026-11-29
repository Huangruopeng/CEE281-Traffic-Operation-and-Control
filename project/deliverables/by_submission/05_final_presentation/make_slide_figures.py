#!/usr/bin/env python3
"""Large-font figures for the final presentation slides (run the experiment scripts first; see project/README.md).
Usage (from project/):  python deliverables/by_submission/05_final_presentation/make_slide_figures.py
Writes outputs/figures/slides/*.png.
"""

from __future__ import annotations

import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "src"))
from cavsim.metrics import load_config, run_case  # noqa: E402

OUT = ROOT / "outputs" / "figures" / "slides"
INK, GRAY, BLUE, ORANGE, GREEN = "#1E2328", "#8A9096", "#2B5B84", "#D9732B", "#3D8B5A"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 17, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.grid": True, "grid.color": "#e4e4e0", "grid.linewidth": 0.8,
                     "axes.facecolor": "#FAFAF7", "figure.facecolor": "#FAFAF7", "savefig.dpi": 150,
                     "axes.edgecolor": "#6B7178", "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK})
CAV = pd.read_csv(ROOT / "outputs" / "cav_sweep" / "seed_means.csv")


def sel(design: str, T: float = 1.0, main: float = 1900.0) -> pd.DataFrame:
    return CAV[(CAV.controller == design) & (CAV.T_s == T) & (CAV.mainline_vph == main)].sort_values("penetration")


def main_result() -> None:
    fig, ax = plt.subplots(figsize=(10.5, 5.6))
    for design, label, color, ls, lw in (("idm_short_gap", "mid-report CAV (IDM, short gap)", GRAY, "--", 2.0),
                                         ("acc", "ACC (no V2V)", ORANGE, "-", 3.0), ("cacc", "CACC (ours)", BLUE, "-", 3.5)):
        g = sel(design)
        x = 100 * g.penetration
        if design == "cacc":
            ax.fill_between(x, 100 * g.congested_share_low, 100 * g.congested_share_high, color=BLUE, alpha=0.13, lw=0)
        ax.plot(x, 100 * g.congested_share, color=color, ls=ls, lw=lw, marker="o", ms=6, label=label)
    ax.axvline(31, color=INK, ls=":", lw=1.6)
    ax.text(32.5, 8, "capacity theory:\nenough from 31%", fontsize=15, color=INK, va="bottom")
    ax.annotate("half of runs\nat 60%", xy=(60, 50), xytext=(64, 56), fontsize=15, color=BLUE,
                arrowprops=dict(arrowstyle="->", color=BLUE, lw=1.5))
    ax.set(xlabel="CACC / CAV share [%]", ylabel="runs congested [%]", xlim=(-2, 102), ylim=(-3, 104))
    ax.legend(loc="upper right", fontsize=14, frameon=False, bbox_to_anchor=(1.0, 0.93))
    fig.tight_layout(); fig.savefig(OUT / "slide_main.png"); plt.close(fig)


def theory_vs_experiment() -> None:
    t = pd.read_csv(ROOT / "outputs" / "time_gap_sweep" / "seed_means.csv")
    fig, ax = plt.subplots(figsize=(8.6, 6.0))
    ax.plot([0.55, 1.0, 1.0, 1.22], [0, 0, 100, 100], color=INK, ls="--", lw=2, label="theory: congested only above 1")
    for (T, main), ls, label in (((1.0, 1900.0), "-", "CACC, nominal"), ((1.0, 2000.0), "--", "CACC, demand 2,700"),
                                 ((1.2, 1900.0), ":", "CACC, cautious drivers")):
        g = sel("cacc", T, main)
        ax.plot(g.demand_over_capacity_pct / 100, 100 * g.congested_share, color=BLUE, ls=ls, lw=3, marker="o", ms=5,
                label=label)
    g = sel("idm_short_gap")
    ax.plot(g.demand_over_capacity_pct / 100, 100 * g.congested_share, color=GRAY, lw=2, marker="o", ms=4,
            label="mid-report CAV (IDM)")
    ax.scatter(t.demand_over_capacity_pct / 100, 100 * t.congested_share, color=INK, marker="s", s=70, zorder=5,
               label="human drivers (Runs 1-6)")
    ax.axvspan(0.885, 0.905, color=BLUE, alpha=0.15, lw=0)
    ax.text(0.86, 103, "CACC: half\ncongested at 0.9", color=BLUE, fontsize=14, ha="right", va="top")
    ax.set(xlabel="demand / steady-state capacity", ylabel="runs congested [%]", xlim=(0.55, 1.22), ylim=(-3, 106))
    ax.legend(loc="center left", fontsize=12.5, frameon=False, bbox_to_anchor=(0.0, 0.42))
    fig.tight_layout(); fig.savefig(OUT / "slide_theory.png"); plt.close(fig)


def platoon() -> None:
    d = pd.read_csv(ROOT / "outputs" / "platoon" / "speeds.csv")
    s = pd.read_csv(ROOT / "outputs" / "platoon" / "summary.csv")
    d, s = d[d.disturbance == "normal"], s[s.disturbance == "normal"].set_index("case")
    fig, axes = plt.subplots(3, 1, figsize=(6.4, 7.2), sharex=True)
    shades = {"leader": "#1E2328", "f01": "#9fc0dc", "f05": "#5a8db8", "f10": "#1d4e79"}
    for ax, (case, title) in zip(axes, (("human drivers", "Human drivers"), ("ACC (no V2V)", "ACC (no V2V)"),
                                        ("CACC", "CACC (ours)"))):
        g = d[d.case == case]
        for vid, color in shades.items():
            h = g[g.vehicle == vid]
            ax.plot(h.time_s, h.speed_mps, color=color, lw=2.2, label={"leader": "leader", "f01": "1st", "f05": "5th",
                                                                      "f10": "10th"}[vid])
        amp = s.loc[case, "amplification_f10"]
        ax.set_title(f"{title}: 10th car slows {amp:.2f}x as much", fontsize=15, loc="left", color=INK)
        ax.set(xlim=(5, 45), ylim=(0, 28), ylabel="m/s")
    axes[0].legend(fontsize=11, frameon=False, ncol=4, loc="lower left")
    axes[-1].set_xlabel("time [s]")
    fig.tight_layout(); fig.savefig(OUT / "slide_platoon.png"); plt.close(fig)


def time_space() -> None:
    cfg = load_config()
    cases = [(0.0, "cacc", "No CAVs (today)"), (1.0, "acc", "100% ACC (no V2V)"), (0.7, "cacc", "70% CACC")]
    fig, axes = plt.subplots(1, 3, figsize=(13.5, 4.6), sharey=True)
    for ax, (p, design, title) in zip(axes, cases):
        _, tables, _ = run_case(cfg, penetration=p, seed=281, controller=design)
        tr = tables["trajectories"]
        sc = ax.scatter(tr.time_s / 60, tr.position_m / 1000, c=tr.speed_mps * 3.6, s=0.25, cmap="RdYlGn", vmin=0,
                        vmax=120, rasterized=True, linewidths=0)
        ax.axhline(cfg["simulation"]["ramp_position_m"] / 1000, color=INK, lw=1.2)
        ax.set(xlim=(0, 15), ylim=(0, 2.5), xlabel="time [min]")
        ax.set_title(title, fontsize=17, color=INK)
        ax.grid(False)
    axes[0].set_ylabel("position [km]")
    axes[0].text(0.4, 1.66, "merge", fontsize=13, color=INK)
    fig.colorbar(sc, ax=axes, label="speed [km/h]", pad=0.01, fraction=0.025)
    fig.savefig(OUT / "slide_timespace.png", bbox_inches="tight"); plt.close(fig)


def cav_rows() -> None:
    """Slide 5: a follower and its leader, top view, gaps to scale at 100 km/h: human (1.0 s), ACC (radar only,
    1.1 s), CACC (radar + V2V, 0.6 s). One picture per row."""
    from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Polygon, Arc
    v = 100 / 3.6
    rows = [("human", GRAY, GRAY, 1.0), ("acc", ORANGE, GRAY, 1.1), ("cacc", BLUE, BLUE, 0.6)]
    for name, col, lead_col, T in rows:
        gap = 2.0 + T * v
        fig = plt.figure(figsize=(8.2, 8.2 * 5.8 / 45), dpi=200)
        ax = fig.add_axes([0, 0, 1, 1])
        ax.set_xlim(-1, 44); ax.set_ylim(-1.6, 4.2); ax.set_aspect("equal"); ax.axis("off")
        ax.add_patch(plt.Rectangle((-1, -1.45), 45, 2.9, color="#E9EDF1", lw=0, zorder=0))
        for x0, c in ((0.0, col), (5.0 + gap, lead_col)):
            ax.add_patch(FancyBboxPatch((x0, -0.9), 5.0, 1.8, boxstyle="round,pad=0,rounding_size=0.5", fc=c, ec="none",
                                        zorder=3))
            ax.add_patch(plt.Rectangle((x0 + 3.2, -0.65), 0.6, 1.3, color="white", alpha=0.75, lw=0, zorder=4))
        if name != "human":   # radar beam from the follower's front
            ax.add_patch(Polygon([(5.0, 0), (5.0 + gap, 1.25), (5.0 + gap, -1.25)], closed=True, fc=col, alpha=0.16,
                                 ec="none", zorder=1))
        ax.add_patch(FancyArrowPatch((5.3, 0), (4.7 + gap, 0), arrowstyle="<|-|>", mutation_scale=16, lw=1.8,
                                     color=INK, zorder=2))
        ax.text(5.0 + gap / 2, 0.22, f"{T:.1f} s", ha="center", va="bottom", fontsize=17, weight="bold", color=INK,
                zorder=5)
        if name == "cacc":    # V2V message from the leader back to the follower
            lx = 6.5 + gap
            for r in (0.8, 1.4, 2.0):
                ax.add_patch(Arc((lx, 1.0), 2 * r, 2 * r, theta1=95, theta2=165, color=BLUE, lw=1.8, zorder=2))
            ax.add_patch(FancyArrowPatch((lx - 1.6, 1.6), (2.5, 1.2), connectionstyle="arc3,rad=0.17",
                                         arrowstyle="-|>", mutation_scale=16, lw=1.8, ls=(0, (4, 3)), color=BLUE,
                                         zorder=2))
            ax.text(lx + 1.2, 2.75, "V2V: \u201cbraking at 2 m/s\u00b2\u201d", ha="left", va="center", fontsize=13,
                    color=BLUE, weight="bold")
        fig.savefig(OUT / f"slide_cav_{name}.png", dpi=200, facecolor="#FAFAF7")
        plt.close(fig)


def capacity_margin() -> None:
    """Slide 10 (left): lane capacity of CACC traffic by share (theory) vs. our demand, and 90% of it, where CACC
    traffic is half congested in our runs (Fig. 2b of the report)."""
    cfg = load_config()
    from cavsim.metrics import capacity_vph
    sim = cfg["simulation"]
    ps = np.linspace(0, 1, 201)
    cap = np.array([capacity_vph(cfg["human_idm"], sim["vehicle_length_m"], sim["free_speed_mps"], p,
                                 dict(cfg["cav"], controller="cacc")) for p in ps])
    demand = 2600.0
    p_theory, p_margin = ps[np.argmax(cap >= demand)], ps[np.argmax(0.9 * cap >= demand)]
    fig, ax = plt.subplots(figsize=(6.0, 3.67))
    ax.plot(100 * ps, cap, color=BLUE, lw=3, label="lane capacity (theory)")
    ax.plot(100 * ps, 0.9 * cap, color=BLUE, lw=2.5, ls="--", label="90% of it: CACC traffic breaks down")
    ax.axhline(demand, color=INK, lw=2)
    ax.text(2, demand + 40, "our demand 2,600 veh/h", fontsize=14, color=INK, va="bottom")
    ax.plot(100 * p_theory, demand, "o", ms=11, color=BLUE, zorder=5)
    ax.plot(100 * p_margin, demand, "o", ms=11, color=ORANGE, zorder=5)
    ax.annotate(f"theory: {100 * p_theory:.0f}% is enough", (100 * p_theory, demand - 25), (1, 2110), fontsize=15,
                weight="bold", color=BLUE, arrowprops={"arrowstyle": "-|>", "color": BLUE, "lw": 1.5})
    ax.text(100 * p_margin + 2, 2420, f"runs: {100 * p_margin:.0f}%", fontsize=15, weight="bold", color=ORANGE)
    ax.set_xlim(0, 100); ax.set_ylim(2000, 4000)
    ax.set_xlabel("CACC share [%]"); ax.set_ylabel("veh/h")
    ax.legend(loc="upper left", fontsize=13, frameon=False)
    fig.tight_layout(); fig.savefig(OUT / "slide_capacity_margin.png"); plt.close(fig)


def amplification_bars() -> None:
    """Slide 10 (right): a leader brakes in front of 10 followers; speed drop of the 10th car / the leader's."""
    vals = [("human", 0.70, GRAY), ("CACC", 1.00, BLUE), ("ACC", 1.98, ORANGE)]
    fig, ax = plt.subplots(figsize=(4.0, 3.67))
    for i, (name, v, c) in enumerate(vals):
        ax.bar(i, v, width=0.66, color=c)
        ax.text(i, v + 0.04, f"{v:.2f}\u00d7", ha="center", va="bottom", fontsize=15, weight="bold", color=INK)
    ax.axhline(1.0, color=INK, lw=1.2, ls=":")
    ax.set_xticks(range(3), [v[0] for v in vals], fontsize=15)
    ax.set_ylim(0, 2.4); ax.set_ylabel("10th car's speed drop\n\u00f7 leader's")
    ax.grid(axis="x", visible=False)
    fig.tight_layout(); fig.savefig(OUT / "slide_amplification.png"); plt.close(fig)


def meter_effect() -> None:
    """Slide 12: (a) congested runs with and without ALINEA (13%), human drivers and 50% CACC (outputs/tmc);
    (b) one run (seed 281, human drivers): cars waiting on the freeway and on the ramp, without and with the meter."""
    import json
    sys.path.insert(0, str(ROOT))
    from live_visualization.server import build_case
    tmc = pd.read_csv(ROOT / "outputs" / "tmc" / "seed_means.csv")
    get = lambda meter, p: 100 * float(tmc[(tmc.meter == meter) & (tmc.penetration == p)].congested_share.iloc[0])
    config = json.loads((ROOT / "configs" / "scenarios.json").read_text(encoding="utf-8"))
    series = {}
    for meter in ("none", "alinea13"):
        sim, _ = build_case(config, {"run": 4, "penetration": 0.0, "design": "cacc", "meter": meter, "seed": 281})
        t, fw, rp = [], [], []
        while sim.time_s < 900 - 1e-9:
            if round(sim.time_s * 10) % 50 == 0:
                slow = sum(1 for v in sim.vehicles if v.x < 1600 and v.v * 3.6 < 40)
                t.append(sim.time_s / 60); fw.append(slow + len(sim.mainline_queue)); rp.append(len(sim.ramp_queue))
            sim.step()
        series[meter] = (np.array(t), np.array(fw), np.array(rp))
    PURPLE = "#6B5CA5"
    fig, (a, b) = plt.subplots(1, 2, figsize=(11.1, 3.9), gridspec_kw={"width_ratios": [1, 1.5]})
    groups = [("human drivers", 0.0), ("50% CACC", 0.5)]
    for g, (name, p) in enumerate(groups):
        for k, (meter, c) in enumerate((("no meter", GRAY), ("ALINEA 13% (tuned)", PURPLE))):
            v = get(meter, p)
            a.bar(g + (k - 0.5) * 0.36, v, width=0.34, color=c, label=("no meter", "ramp meter")[k] if g == 0 else None)
            a.text(g + (k - 0.5) * 0.36, v + 2, f"{v:.0f}%", ha="center", va="bottom", fontsize=16, weight="bold")
    a.set_xticks(range(2), [g[0] for g in groups]); a.set_ylim(0, 115); a.set_ylabel("runs congested [%]")
    a.grid(axis="x", visible=False); a.legend(loc="upper right", fontsize=13, frameon=False)
    a.set_title("(a) 30 runs each", fontsize=15, loc="left")
    t0, fw0, rp0 = series["none"]; t1, fw1, rp1 = series["alinea13"]
    b.plot(t0, fw0, color=GRAY, lw=3, label="no meter: waiting on the freeway")
    b.plot(t1, fw1, color=PURPLE, lw=3, label="meter: waiting on the freeway")
    b.plot(t1, rp1, color=PURPLE, lw=2.5, ls="--", label="meter: waiting on the ramp")
    b.set_xlim(0, 15); b.set_ylim(0, 115); b.set_xlabel("time [min]"); b.set_ylabel("cars waiting")
    b.legend(loc="upper left", fontsize=13, frameon=False)
    b.set_title("(b) one run (seed 281), human drivers", fontsize=15, loc="left")
    fig.tight_layout(); fig.savefig(OUT / "slide_meter.png"); plt.close(fig)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    main_result(); theory_vs_experiment(); platoon(); time_space(); cav_rows(); capacity_margin(); amplification_bars(); meter_effect()
    print("slide figures in", OUT)
