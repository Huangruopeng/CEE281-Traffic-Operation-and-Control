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


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    main_result(); theory_vs_experiment(); platoon(); time_space()
    print("slide figures in", OUT)
