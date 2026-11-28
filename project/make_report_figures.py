#!/usr/bin/env python3
"""Figures of the final report (and the mid-report). Run the experiment scripts first (README).
Usage (from this folder):  python make_report_figures.py
Writes outputs/figures/*.png.
"""

from __future__ import annotations

import copy
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

sys.path.insert(0, "src")
from cavsim.metrics import ROOT, SLOW_MPS, capacity_vph, load_config, run_case, stop_and_go, summarize

OUT = ROOT / "outputs" / "figures"
BLUE, ORANGE, GRAY = "#2a78d6", "#eb6834", "#6b6b6b"     # human T = 1.0 s, human T = 1.2 s, reference lines
GREEN, PURPLE = "#1a9e5c", "#8a5cc2"
COLOR = {1.0: BLUE, 1.2: ORANGE}
DESIGN = {"cacc": ("CACC (ours)", BLUE), "acc": ("ACC, no V2V", ORANGE), "idm_short_gap": ("mid-report CAV", GRAY)}
plt.rcParams.update({"font.family": "serif", "font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.color": "#e6e6e6", "grid.linewidth": 0.6, "savefig.dpi": 200})
CFG = load_config()
S = CFG["simulation"]
X_MERGE = S["ramp_position_m"]
DEMAND = CFG["base_scenario"]["mainline_demand_vph"] + 700.0


def time_space(ax, traj, title, t_lim=(0, 15), x_lim=(0, 2.5), s=0.15):
    sc = ax.scatter(traj.time_s / 60, traj.position_m / 1000, c=traj.speed_mps * 3.6, s=s, cmap="RdYlGn",
                    vmin=0, vmax=120, rasterized=True, linewidths=0)
    ax.axhline(X_MERGE / 1000, color="black", lw=0.8)
    ax.set(xlim=t_lim, ylim=x_lim, title=title)
    ax.grid(False)
    return sc


def capacity_figure() -> None:
    """(a) Steady-state capacity C(p) (no runs needed). (b) The theory tested: congested runs vs demand / C(p)
    (needs run_time_gap_sweep.py, run_cav_sweep.py and run_dc_check.py)."""
    p = np.linspace(0, 1, 101)
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(7.0, 2.6))
    for design in ("cacc", "idm_short_gap", "acc"):
        label, color = DESIGN[design]
        for T, ls in ((1.0, "-"), (1.2, ":")):
            idm = dict(CFG["human_idm"], desired_time_gap_s=T)
            c = [capacity_vph(idm, S["vehicle_length_m"], S["free_speed_mps"], x, dict(CFG["cav"], controller=design)) for x in p]
            ax.plot(100 * p, c, color=color, lw=1.8 if T == 1.0 else 1.2, ls=ls,
                    label=f"{label}" if T == 1.0 else None)
    ax.plot([], [], color="#222222", ls=":", lw=1.2, label="human T = 1.2 s")
    ax.axhline(DEMAND, color=GRAY, ls="--", lw=1, label="demand 2,600 veh/h")
    ax.set(xlabel="CAV share p [%]", ylabel="capacity C(p) [veh/h]", xlim=(0, 100), ylim=(2000, 4600))
    ax.legend(fontsize=7, frameon=False, loc="upper left")

    m = pd.read_csv(ROOT / "outputs" / "cav_sweep" / "seed_means.csv")
    h = pd.read_csv(ROOT / "outputs" / "dc_check" / "seed_means.csv")
    t = pd.read_csv(ROOT / "outputs" / "time_gap_sweep" / "seed_means.csv")
    bx.plot([0.55, 1.0, 1.0, 1.25], [0, 0, 100, 100], color="#222222", ls="--", lw=1, label="theory")
    for design, T, main, label, color, ls in (("cacc", 1.0, 1900.0, "CACC, nominal", BLUE, "-"),
                                              ("cacc", 1.0, 2000.0, "CACC, 2,700 veh/h", BLUE, "--"),
                                              ("cacc", 1.2, 1900.0, "CACC, human 1.2 s", BLUE, ":"),
                                              ("idm_short_gap", 1.0, 1900.0, "mid-report CAV", GRAY, "-"),
                                              ("acc", 1.0, 1900.0, "ACC, no V2V", ORANGE, "-")):
        g = m[(m.controller == design) & (m.T_s == T) & (m.mainline_vph == main)].sort_values("penetration")
        bx.plot(g.demand_over_capacity_pct / 100, 100 * g.congested_share, color=color, ls=ls, lw=1.4, marker="o",
                ms=2.2, label=label)
    for (main, ramp), mk, label in (((2100.0, 700.0), "^", "held out: 2,100 + 700"),
                                    ((1900.0, 900.0), "v", "held out: 1,900 + 900")):
        g = h[(h.mainline_vph == main) & (h.ramp_vph == ramp)].sort_values("penetration")
        bx.plot(g.demand_over_capacity_pct / 100, 100 * g.congested_share, color=PURPLE, ls="-", lw=1.0, marker=mk,
                ms=3.2, label=label)
    bx.scatter(t.demand_over_capacity_pct / 100, 100 * t.congested_share, color="#222222", marker="s", s=12, zorder=5,
               label="humans, Runs 1-6")
    bx.axvline(0.9, color=BLUE, lw=0.8, alpha=0.5)
    bx.set(xlabel="demand / capacity C(p)", ylabel="runs congested at D1 [%]", xlim=(0.55, 1.22), ylim=(-3, 103))
    bx.legend(fontsize=7, frameon=False, loc="upper left", bbox_to_anchor=(1.01, 1.03))
    for a, letter in ((ax, "a"), (bx, "b")):
        a.set_title(f"({letter})", loc="left", fontsize=9)
    fig.subplots_adjust(left=0.085, right=0.77, bottom=0.17, top=0.9, wspace=0.32)
    fig.savefig(OUT / "capacity_theory_vs_runs.png"); plt.close(fig)


def cav_sweep_figure() -> None:
    """Final report: congested share, total delay and stops per queued vehicle vs CAV share, for our CACC, ACC and
    the mid-report design (Run 4), plus CACC in Run 6 and at the higher demand."""
    m = pd.read_csv(ROOT / "outputs" / "cav_sweep" / "seed_means.csv")
    lines = [("cacc", 1.0, 1900.0, "CACC (ours)", BLUE, "-"), ("acc", 1.0, 1900.0, "ACC, no V2V", ORANGE, "-"),
             ("idm_short_gap", 1.0, 1900.0, "mid-report CAV", GRAY, "-"),
             ("cacc", 1.2, 1900.0, "CACC, human T = 1.2 s", BLUE, ":"),
             ("cacc", 1.0, 2000.0, "CACC, demand 2,700 veh/h", GREEN, "--")]
    fig, axes = plt.subplots(1, 3, figsize=(7.0, 2.5))
    for design, T, main, label, color, ls in lines:
        g = m[(m.controller == design) & (m.T_s == T) & (m.mainline_vph == main)].sort_values("penetration")
        x = 100 * g.penetration
        kw = dict(color=color, lw=1.6, ls=ls, marker="o", ms=2.8, label=label)
        if ls == "-":
            axes[0].fill_between(x, 100 * g.congested_share_low, 100 * g.congested_share_high, color=color, alpha=0.12, lw=0)
        axes[0].plot(x, 100 * g.congested_share, **kw)
        axes[1].plot(x, g.total_delay_veh_h, **kw)
        ok = g.stops_per_queued_vehicle.notna() & (g.congested_share * 30 >= 3)   # at least 3 congested runs
        axes[2].plot(x[ok], g.stops_per_queued_vehicle[ok], **kw)
    axes[0].set(ylabel="runs congested at D1 [%]", ylim=(-3, 103))
    axes[1].set(ylabel="total delay [veh$\\cdot$h]")
    axes[2].set(ylabel="stops per queued vehicle\n(points with $\\geq$3 congested runs)")
    for ax, letter in zip(axes, "abc"):
        ax.set(xlabel="CAV share p [%]", xlim=(-3, 103))
        ax.set_title(f"({letter})", loc="left", fontsize=9)
    fig.legend(*axes[0].get_legend_handles_labels(), loc="upper center", ncol=5, fontsize=6.5, frameon=False)
    fig.tight_layout(rect=(0, 0, 1, 0.9)); fig.savefig(OUT / "cav_sweep_results.png"); plt.close(fig)


def platoon_figure() -> None:
    """Lead-vehicle disturbance: speeds of the leader and followers 1, 5, 10, and the speed drop by position."""
    d = pd.read_csv(ROOT / "outputs" / "platoon" / "speeds.csv")
    summ = pd.read_csv(ROOT / "outputs" / "platoon" / "summary.csv")
    d = d[d.disturbance == "normal"]
    cases = [("human drivers", "human drivers"), ("ACC (no V2V)", "ACC, no V2V"), ("CACC", "CACC (ours)")]
    fig, axes = plt.subplots(1, 4, figsize=(7.0, 2.2), gridspec_kw={"width_ratios": [1, 1, 1, 1.15]})
    shades = {"leader": "#222222", "f01": "#9ecae1", "f05": "#4292c6", "f10": "#08306b"}
    for ax, (case, title) in zip(axes[:3], cases):
        g = d[d.case == case]
        for vid, color in shades.items():
            h = g[g.vehicle == vid]
            ax.plot(h.time_s, h.speed_mps, color=color, lw=1.1, label={"leader": "leader", "f01": "1st", "f05": "5th",
                                                                          "f10": "10th follower"}[vid])
        ax.set(title=title, xlabel="time [s]", xlim=(5, 45), ylim=(0, 28))
        ax.title.set_fontsize(8)
    axes[0].set_ylabel("speed [m/s]")
    axes[0].legend(fontsize=6, frameon=False, loc="lower right")
    ids = ["leader"] + [f"f{i:02d}" for i in range(1, 11)]
    for case, label, color in (("human drivers", "human", "#222222"), ("ACC (no V2V)", "ACC", ORANGE), ("CACC", "CACC", BLUE),
                               ("CACC, 30% of messages lost", "CACC, 30% lost", PURPLE)):
        g = d[d.case == case]
        drop = [25.0 - g[g.vehicle == v].speed_mps.min() for v in ids]
        axes[3].plot(range(11), np.array(drop) / drop[0], color=color, marker="o", ms=2.5, lw=1.3, label=label)
    axes[3].axhline(1.0, color=GRAY, ls="--", lw=0.8)
    axes[3].set(xlabel="position in platoon", ylabel="speed drop / leader's", title="amplification", ylim=(0.5, 1.6))
    axes[3].title.set_fontsize(8)
    axes[3].legend(fontsize=6, frameon=False, loc="upper left")
    fig.tight_layout(); fig.savefig(OUT / "platoon_disturbance.png"); plt.close(fig)


def cav_time_space_figure() -> None:
    # Seed 302: the one seed whose total delay is within 10 percentile points of the median of the 30 seeds in all
    # four cases and whose verdict (congested or not) is the majority verdict in each (experiment_record.md, Sec. 4).
    cases = [(0.0, "cacc", "no CAVs"), (1.0, "acc", "100% ACC (no V2V)"), (0.5, "cacc", "50% CACC"),
             (0.7, "cacc", "70% CACC")]
    fig, axes = plt.subplots(1, 4, figsize=(7.0, 2.3), sharey=True)
    for ax, (p, design, title) in zip(axes, cases):
        _, tables, _ = run_case(CFG, penetration=p, seed=302, controller=design)
        sc = time_space(ax, tables["trajectories"], title)
        ax.title.set_fontsize(8)
        ax.set_xlabel("time [min]")
    axes[0].set_ylabel("position [km]")
    fig.colorbar(sc, ax=axes, label="speed [km/h]", pad=0.01, fraction=0.03)
    fig.savefig(OUT / "time_space_cav.png", bbox_inches="tight"); plt.close(fig)


def six_runs_figure() -> None:
    runs = [(1, 0.8, 200.0), (3, 1.0, 200.0), (5, 1.2, 200.0), (2, 0.8, 700.0), (4, 1.0, 700.0), (6, 1.2, 700.0)]
    fig, axes = plt.subplots(2, 3, figsize=(7.0, 4.6), sharex=True, sharey=True)
    fig.subplots_adjust(hspace=0.45)
    for ax, (n, T, ramp) in zip(axes.flat, runs):
        metric, tables, cfg = run_case(CFG, T=T, ramp=ramp)
        row = summarize(cfg, metric, tables)
        verdict = "congested" if row["congested"] else "not congested"
        sc = time_space(ax, tables["trajectories"],
                        f"Run {n}: T = {T} s, ramp {ramp:.0f}\n{row['demand_over_capacity_pct']:.0f}% of C, {verdict}")
        ax.title.set_fontsize(8)
    for ax in axes[1]:
        ax.set_xlabel("time [min]")
    for ax in axes[:, 0]:
        ax.set_ylabel("position [km]")
    fig.colorbar(sc, ax=axes, label="speed [km/h]", pad=0.01, fraction=0.03)
    fig.savefig(OUT / "six_runs_human.png", bbox_inches="tight"); plt.close(fig)


def detector_figure() -> None:
    fig, (a, b) = plt.subplots(2, 1, figsize=(3.4, 3.6), sharex=True)
    for p, color, label in ((0.0, BLUE, "Run 4, no CAVs"), (0.5, ORANGE, "Run 4, 50% CACC")):
        _, tables, _ = run_case(CFG, penetration=p, controller="cacc")
        d1 = tables["observations"].query("sensor_id == 'D1'")
        t = d1.interval_end_s / 60
        a.step(t, d1.mean_speed_mps, where="post", color=color, lw=1.4, label=label)
        b.step(t, d1.occupancy_pct, where="post", color=color, lw=1.4, label=label)
    a.axhline(SLOW_MPS, color=GRAY, ls="--", lw=1)
    a.text(14.8, SLOW_MPS + 0.8, "11.1 m/s (40 km/h)", ha="right", fontsize=7)
    a.set(ylabel="D1 30-s mean speed [m/s]", ylim=(0, 36))
    b.set(ylabel="D1 occupancy [%]", xlabel="time [min]", xlim=(0, 15))
    a.legend(fontsize=7, frameon=False, loc="lower left")
    fig.tight_layout(); fig.savefig(OUT / "detector_d1.png"); plt.close(fig)


def waves_figure() -> None:
    metric, tables, cfg = run_case(CFG)
    traj = tables["trajectories"]
    row = summarize(cfg, metric, tables)
    fig, (a, b) = plt.subplots(1, 2, figsize=(7.0, 2.6), gridspec_kw={"width_ratios": [1.5, 1]})
    zoom = traj[traj.time_s.between(300, 800) & traj.position_m.between(300, 1700)]
    sc = time_space(a, zoom, "Run 4 queue (seed 281): dark red = stopped", t_lim=(5, 13.3), x_lim=(0.3, 1.7), s=0.4)
    c = row["wave_speed_kmh"]
    t0, x0 = 9.0, 1.55
    tt = np.array([t0, t0 + 3.0])
    a.plot(tt, x0 + c * (tt - t0) / 60, color="#104281", lw=1.8, ls="--")
    a.text(9.4, 0.45, f"wave moves backward\nat {abs(c):.1f} km/h", color="#104281", fontsize=8)
    a.set(xlabel="time [min]", ylabel="position [km]")
    fig.colorbar(sc, ax=a, label="speed [km/h]", pad=0.01)
    ids = traj[traj.position_m.between(900, 1000) & traj.time_s.between(560, 600)].vehicle_id.unique()
    vid = ids[len(ids) // 2]
    d = traj[traj.vehicle_id == vid].sort_values("time_s")
    b.plot(d.time_s / 60, d.speed_mps * 3.6, color="#222222", lw=1.2)
    b.set(xlabel="time [min]", ylabel="speed [km/h]", ylim=(0, 125), title=f"one queued vehicle ({vid})")
    fig.tight_layout(); fig.savefig(OUT / "waves_run4.png"); plt.close(fig)


def tmc_results_figure() -> None:
    m = pd.read_csv(ROOT / "outputs" / "tmc" / "seed_means.csv")
    order = list(dict.fromkeys(m.meter))
    names = [c.replace(" veh/h", "").replace("ALINEA ", "A ").replace(" (tuned)", "\n(tuned)")
             .replace(", D2 lost at 5 min", ",\nD2 lost").replace("no meter", "no\nmeter").replace("fixed ", "fixed\n")
             for c in order]
    fig, axes = plt.subplots(1, 2, figsize=(7.0, 2.6))
    for k, (p, color, label) in enumerate(((0.0, BLUE, "no CAVs"), (0.5, ORANGE, "50% CACC"))):
        g = m[m.penetration == p].set_index("meter").reindex(order).dropna(subset=["congested_share"])
        x = np.array([order.index(c) for c in g.index]) + (k - 0.5) * 0.18
        axes[0].errorbar(x, 100 * g.congested_share, yerr=[100 * (g.congested_share - g.congested_share_low).clip(lower=0),
                         100 * (g.congested_share_high - g.congested_share)], fmt="o", color=color, ms=4, capsize=2,
                         elinewidth=0.8, label=label)
        axes[1].errorbar(x, g.total_delay_veh_h, yerr=g.total_delay_veh_h_ci, fmt="o", color=color, ms=4, capsize=2,
                         elinewidth=0.8, label=label)
        for xi, (_, r) in zip(x, g.iterrows()):
            if r.ramp_overflow_veh >= 0.5:
                axes[1].text(xi, r.total_delay_veh_h + r.total_delay_veh_h_ci + 0.4, f"{r.ramp_overflow_veh:.0f}",
                             ha="center", fontsize=6.5, color="#222222")
    for ax in axes:
        ax.set_xticks(range(len(order)), names, fontsize=6.5)
        ax.grid(axis="x", visible=False)
    axes[0].set(ylabel="runs congested at D1 [%]", ylim=(-3, 103))
    axes[1].set(ylabel="total delay [veh$\\cdot$h]", ylim=(0, None))
    axes[0].legend(fontsize=7, frameon=False, loc="upper right")
    for ax, letter in zip(axes, "ab"):
        ax.set_title(f"({letter})", loc="left", fontsize=9)
    fig.tight_layout(); fig.savefig(OUT / "tmc_results.png"); plt.close(fig)


def tmc_trace_figure() -> None:
    fig, axes = plt.subplots(3, 1, figsize=(3.4, 4.2), sharex=True)
    config = copy.deepcopy(CFG)
    trace = pd.read_csv(ROOT / "outputs" / "tmc" / "alinea_trace_seed281.csv")
    target = float(pd.read_csv(ROOT / "outputs" / "tmc" / "all_seeds.csv").query("meter.str.contains('tuned')",
                                                                                    engine="python").target_pct.iloc[0])
    config["ramp_meter"]["target_occupancy_pct"] = target
    for failure, color, label in ((None, BLUE, f"ALINEA {target:.0f}%"), (300.0, ORANGE, f"ALINEA {target:.0f}%, D2 lost at 5 min")):
        _, tables, cfg = run_case(config, meter_mode="alinea", detector_failure_s=failure, controller="cacc")
        meter, queues = tables["meter"], tables["queues"]
        if failure is None:
            axes[0].step(meter.time_s / 60, meter.observed_occupancy_pct, where="post", color=color, lw=1.3)
        axes[1].step(meter.time_s / 60, meter.rate_vph, where="post", color=color, lw=1.3)
        axes[2].plot(queues.time_s / 60, queues.ramp_queue_veh, color=color, lw=1.2, label=label)
    axes[0].axhline(target, color=GRAY, ls="--", lw=1)
    axes[0].text(14.8, target + 1, f"target {target:.0f}%", ha="right", fontsize=7)
    axes[2].axhline(cfg["ramp_meter"]["storage_vehicles"], color=GRAY, ls="--", lw=1)
    axes[2].text(14.8, cfg["ramp_meter"]["storage_vehicles"] - 4.5, "storage 35", ha="right", fontsize=7)
    axes[0].set(ylabel="D2 occupancy [%]", ylim=(0, 30))
    axes[1].set(ylabel="release rate\n[veh/h]", ylim=(150, 1000))
    axes[2].set(ylabel="ramp queue [veh]", xlabel="time [min]", xlim=(0, 15), ylim=(0, 40))
    axes[2].legend(fontsize=6.5, frameon=False, loc="upper left")
    fig.tight_layout(); fig.savefig(OUT / "tmc_trace.png"); plt.close(fig)


def breakdown_figure() -> None:
    """Run 2 (88% of capacity): no breakdown with seed 281, breakdown with seed 284 (used in the slides)."""
    fig, axes = plt.subplots(1, 2, figsize=(7.0, 2.8), sharey=True)
    for ax, seed in zip(axes, (281, 284)):
        metric, tables, cfg = run_case(CFG, T=0.8, ramp=700.0, seed=seed)
        row = summarize(cfg, metric, tables)
        verdict = f"congested for {(row['congested_to_s'] - row['congested_from_s']) / 60:.1f} min" if row["congested"] else "not congested"
        sc = time_space(ax, tables["trajectories"], f"seed {seed}: {verdict}")
        ax.set_xlabel("time [min]")
    axes[0].set_ylabel("position [km]")
    fig.colorbar(sc, ax=axes, label="speed [km/h]", pad=0.01, fraction=0.03)
    fig.savefig(OUT / "breakdown_run2.png", bbox_inches="tight"); plt.close(fig)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    if len(sys.argv) > 1:                       # e.g. python make_report_figures.py platoon_figure
        for name in sys.argv[1:]:
            globals()[name]()
        return
    capacity_figure()
    cav_sweep_figure()
    cav_time_space_figure()
    platoon_figure()
    six_runs_figure()
    detector_figure()
    waves_figure()
    tmc_results_figure()
    tmc_trace_figure()
    breakdown_figure()
    print("figures in", OUT)


if __name__ == "__main__":
    main()
