#!/usr/bin/env python3
"""Verification checks: no queue without ramp traffic, detector counts vs. a recount of single crossings,
vehicle conservation, collisions, and time-step sensitivity (dt = 0.05, 0.1, 0.2 s) with 0, 50 and 100% CAVs. Seed 281.
Also the queue discharge of the IDM without any merge (a standing queue of 80 vehicles released), which the
congested merge discharge is compared with (capacity drop).
Usage (from this folder):  python run_checks.py
Writes outputs/checks/checks.csv and outputs/checks/queue_discharge.csv.
"""

from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, "src")
from cavsim.core import Vehicle, idm_acceleration
from cavsim.metrics import ROOT, capacity_vph, count_error_veh, load_config, run_case, summarize

OUT = ROOT / "outputs" / "checks"
CASES = [  # (check, ramp demand, CAV share, dt); CAVs use the CACC design
    ("no ramp traffic", 0.0, 0.0, 0.1), ("no ramp traffic, 100% CAV", 0.0, 1.0, 0.1),
    ("base (Run 4)", 700.0, 0.0, 0.1), ("base, dt 0.05 s", 700.0, 0.0, 0.05), ("base, dt 0.2 s", 700.0, 0.0, 0.2),
    ("50% CAV", 700.0, 0.5, 0.1), ("50% CAV, dt 0.05 s", 700.0, 0.5, 0.05), ("50% CAV, dt 0.2 s", 700.0, 0.5, 0.2),
    ("100% CAV", 700.0, 1.0, 0.1), ("100% CAV, dt 0.05 s", 700.0, 1.0, 0.05), ("100% CAV, dt 0.2 s", 700.0, 1.0, 0.2),
]


def one_check(case: tuple) -> dict:
    name, ramp, p, dt = case
    # the V2V message period stays 0.1 s; the controller runs every time step
    metric, tables, cfg = run_case(load_config(), ramp=ramp, penetration=p, dt=dt, controller="cacc")
    row = summarize(cfg, metric, tables)
    return {"check": name, "dt_s": dt, "detector_count_error_veh": count_error_veh(tables["observations"], tables["crossings"]),
            **{k: row[k] for k in ("penetration", "ramp_vph", "congested", "d1_slow_intervals", "waiting_at_10min_veh",
                                   "total_delay_veh_h", "throughput_vph", "conservation_ok", "overlap_steps",
                                   "minimum_gap_m", "hardest_braking_mps2")}}


def queue_discharge_vph(T: float, n: int = 80, dt: float = 0.1) -> float:
    """IDM outflow from a standing queue: n vehicles at gap s0 released at t = 0; flow 300 m downstream (vehicles
    21-70)."""
    config = load_config()
    idm, s = dict(config["human_idm"], desired_time_gap_s=T), config["simulation"]
    length, v0 = s["vehicle_length_m"], s["free_speed_mps"]
    cars = [Vehicle(str(i), -i * (length + idm["minimum_gap_m"]), 0.0, 0.0, "mainline", False, 0.0) for i in range(n)]
    crossings, t = [], 0.0
    while t < 600.0 and len(crossings) < n:
        accel = [idm_acceleration(c, cars[i - 1] if i else None, v0, idm, length) for i, c in enumerate(cars)]
        for c, a in zip(cars, accel):
            x_old = c.x
            c.v = max(c.v + a * dt, 0.0)
            c.x += c.v * dt
            if x_old < 300.0 <= c.x:
                crossings.append(t)
        t += dt
    return 3600.0 / float(np.mean(np.diff(crossings[20:70])))


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(max_workers=len(CASES)) as pool:
        table = pd.DataFrame(list(pool.map(one_check, CASES)))
    table.to_csv(OUT / "checks.csv", index=False)
    config = load_config()
    rows = []
    for T in (1.0, 1.2, 0.6):
        idm = dict(config["human_idm"], desired_time_gap_s=T)
        cap = capacity_vph(idm, config["simulation"]["vehicle_length_m"], config["simulation"]["free_speed_mps"])
        q = queue_discharge_vph(T)
        rows.append({"time_gap_s": T, "capacity_vph": round(cap), "queue_discharge_vph": round(q),
                     "drop_pct": round(100 * (1 - q / cap), 1)})
    pd.DataFrame(rows).to_csv(OUT / "queue_discharge.csv", index=False)
    print(pd.DataFrame(rows).to_string(index=False))
    pd.set_option("display.width", 250); pd.set_option("display.max_columns", 20)
    print(table.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
