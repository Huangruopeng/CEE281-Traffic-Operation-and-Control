#!/usr/bin/env python3
"""Lead-vehicle disturbance test (string stability): a leader and 10 followers drive at 25 m/s at their equilibrium
gaps; the leader brakes (3 m/s^2 for 3 s, or 6 m/s^2 for 2 s in the strong case), keeps the lower speed for 5 s and
accelerates back. The followers use the same simulator code as the merge runs (controller, messages, lag, bounds).
Measured: speed drop of each follower divided by the leader's (amplification, > 1 = the disturbance grows), smallest
gap and time gap, hardest braking.
Usage (from this folder):  python run_platoon.py
Writes outputs/platoon/ (summary.csv, speeds.csv).
"""

from __future__ import annotations

import sys

import numpy as np
import pandas as pd

sys.path.insert(0, "src")
from cavsim.core import FreewaySimulation, Vehicle
from cavsim.metrics import ROOT, equilibrium_spacing_m, load_config

OUT = ROOT / "outputs" / "platoon"
N_FOLLOWERS, V_START = 10, 25.0
CASES = [  # (label, follower types, controller, CAV settings)
    ("human drivers", "human", "cacc", {}),
    ("ACC (no V2V)", "cav", "acc", {}),
    ("CACC", "cav", "cacc", {}),
    ("CACC, 30% of messages lost", "cav", "cacc", {"message_loss_prob": 0.3}),
    ("CACC, 0.3 s latency", "cav", "cacc", {"message_latency_s": 0.3}),
    ("CACC, 0.5 s latency (all messages too old)", "cav", "cacc", {"message_latency_s": 0.5}),
    ("mid-report CAV (IDM, 0.6 s)", "cav", "idm_short_gap", {}),
]
DISTURBANCES = {"normal": (3.0, 3.0), "strong": (6.0, 2.0)}   # leader deceleration [m/s^2] and its duration [s]


class Platoon(FreewaySimulation):
    """No arrivals; the first vehicle follows a prescribed speed profile."""

    def __init__(self, *args, decel: float, duration: float, **kwargs):
        super().__init__(*args, **kwargs)
        self.decel, self.duration = decel, duration

    def _process_arrivals(self) -> None:
        pass

    def _follow_accel(self, vehicle: Vehicle, leader: Vehicle | None) -> tuple[float, str]:
        if vehicle.vehicle_id != "leader":
            return super()._follow_accel(vehicle, leader)
        t0 = 10.0
        if t0 <= self.time_s < t0 + self.duration:
            return -self.decel, "leader"
        if self.time_s >= t0 + self.duration + 5.0:
            return min(1.0, (V_START - vehicle.v) / float(self.cfg["dt_s"])), "leader"
        return 0.0, "leader"


def start_gap(config: dict, kind: str, controller: str) -> float:
    """Equilibrium bumper-to-bumper gap at V_START for the follower type."""
    if kind == "human" or controller == "idm_short_gap":
        idm = dict(config["human_idm"])
        if controller == "idm_short_gap" and kind == "cav":
            idm["desired_time_gap_s"] = config["cav"]["idm_short_gap_s"]
        return float(equilibrium_spacing_m(np.array([V_START]), idm, 0.0, config["simulation"]["free_speed_mps"])[0])
    cav = config["cav"]
    t = cav["cacc_time_gap_s"] if controller == "cacc" else cav["acc_time_gap_s"]
    return cav["standstill_gap_m"] + t * V_START


def run(label: str, kind: str, controller: str, cav_over: dict, decel: float, duration: float) -> tuple[dict, pd.DataFrame]:
    config = load_config()
    cav = dict(config["cav"], controller=controller, **cav_over)
    sim_cfg = dict(config["simulation"], duration_s=60.0)
    scenario = dict(config["base_scenario"], mainline_demand_vph=0.0, ramp_demand_vph=0.0, penetration=0.0)
    sim = Platoon(sim_cfg, config["human_idm"], cav, config["ramp_meter"], scenario, decel=decel, duration=duration)
    length, gap = sim_cfg["vehicle_length_m"], start_gap(config, kind, controller)
    x = 1000.0
    sim.vehicles = [Vehicle("leader", x, V_START, 0.0, "mainline", kind == "cav", 0.0)]
    for i in range(1, N_FOLLOWERS + 1):
        sim.vehicles.append(Vehicle(f"f{i:02d}", x - i * (gap + length), V_START, 0.0, "mainline", kind == "cav", 0.0))
    rows = []
    while sim.time_s < sim_cfg["duration_s"] - 1e-9:
        order = {v.vehicle_id: v for v in sim.vehicles}
        rows += [{"case": label, "time_s": round(sim.time_s, 2), "vehicle": vid, "speed_mps": v.v,
                  "accel_mps2": v.a, "position_m": v.x, "mode": v.mode} for vid, v in order.items()]
        sim.step()
    d = pd.DataFrame(rows)
    ids = ["leader"] + [f"f{i:02d}" for i in range(1, N_FOLLOWERS + 1)]
    drop = {vid: V_START - d[d.vehicle == vid].speed_mps.min() for vid in ids}
    wide = d.pivot(index="time_s", columns="vehicle", values="position_m")[ids]
    speeds = d.pivot(index="time_s", columns="vehicle", values="speed_mps")[ids]
    gaps = wide.to_numpy()[:, :-1] - wide.to_numpy()[:, 1:] - length     # bumper-to-bumper, each follower
    time_gaps = gaps / np.maximum(speeds.to_numpy()[:, 1:], 0.1)
    accel = d[d.vehicle != "leader"].accel_mps2
    summary = {"case": label, "leader_decel_mps2": decel, "leader_speed_drop_mps": drop["leader"],
               "amplification_f01": drop["f01"] / drop["leader"], "amplification_f05": drop["f05"] / drop["leader"],
               "amplification_f10": drop["f10"] / drop["leader"],
               "max_amplification": max(drop[v] for v in ids[1:]) / drop["leader"],
               "minimum_gap_m": float(gaps.min()), "minimum_time_gap_s": float(time_gaps.min()),
               "hardest_braking_mps2": float(accel.min()), "collision": bool(gaps.min() < 0)}
    return summary, d


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    summaries, traces = [], []
    for name, (decel, duration) in DISTURBANCES.items():
        for label, kind, controller, over in CASES:
            s, d = run(label, kind, controller, over, decel, duration)
            summaries.append({"disturbance": name, **s})
            traces.append(d.assign(disturbance=name))
    table = pd.DataFrame(summaries)
    table.to_csv(OUT / "summary.csv", index=False)
    pd.concat(traces).to_csv(OUT / "speeds.csv", index=False)
    pd.set_option("display.width", 250); pd.set_option("display.max_columns", 20)
    print(table.round(2).to_string(index=False))


if __name__ == "__main__":
    main()
