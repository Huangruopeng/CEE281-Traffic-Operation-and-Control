#!/usr/bin/env python3
"""Held-out check of the demand/capacity rule (experiment_record.md, Section 4, prediction 11).

The CACC sweep (run_cav_sweep.py) showed, after the runs, that CACC traffic is half congested when the demand D is
about 0.9 of the steady-state capacity C(p). This script tests that rule on two demands that were not used to find it,
both 2,800 veh/h: (a) mainline 2,100 + ramp 700, (b) mainline 1,900 + ramp 900. CACC design, T = 1.0 s, 30 seeds.
Usage (from this folder):  python run_dc_check.py
Writes outputs/dc_check/ (all_seeds.csv, seed_means.csv).
"""

from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
import sys

import pandas as pd

sys.path.insert(0, "src")
from cavsim.metrics import ROOT, load_config, run_case, summarize
from run_time_gap_sweep import SEEDS, seed_means

OUT = ROOT / "outputs" / "dc_check"
SHARES = [round(0.1 * i, 1) for i in range(11)]
DEMANDS = ((2100.0, 700.0), (1900.0, 900.0))   # (mainline, ramp) [veh/h]


def one_run(args: tuple) -> dict:
    mainline, ramp, p, seed = args
    metric, tables, cfg = run_case(load_config(), T=1.0, ramp=ramp, mainline=mainline, penetration=p, seed=seed,
                                   controller="cacc")
    return {"mainline_vph": mainline, **summarize(cfg, metric, tables)}


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    jobs = [(m, r, p, seed) for m, r in DEMANDS for p in SHARES for seed in SEEDS]
    with ProcessPoolExecutor(max_workers=min(len(jobs), 200)) as pool:
        table = pd.DataFrame(list(pool.map(one_run, jobs, chunksize=2)))
    table.to_csv(OUT / "all_seeds.csv", index=False)
    means = seed_means(table, ["mainline_vph", "ramp_vph", "penetration"])
    means.to_csv(OUT / "seed_means.csv", index=False)
    pd.set_option("display.width", 200)
    print(means[["mainline_vph", "ramp_vph", "penetration", "demand_over_capacity_pct", "congested_share",
                 "total_delay_veh_h", "max_ramp_queue_veh", "ramp_overflow_veh"]].round(2).to_string(index=False))


if __name__ == "__main__":
    main()
