#!/usr/bin/env python3
"""Uncertainty in the merge model, Run 4 demand, CACC design, 30 seeds: how the results change with
(a) the interval at which a rejected ramp driver checks the gap again (every step = 0.1 s, 0.5 s, 1.0 s) and
(b) the largest braking a merge may impose on the new follower at standstill (17 m/s^2, or 9 m/s^2 = the braking cap),
at 0, 50 and 100% CAVs.
Usage (from this folder):  python run_sensitivity.py
Writes outputs/sensitivity/ (all_seeds.csv, seed_means.csv).
"""

from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
import sys

import pandas as pd

sys.path.insert(0, "src")
from cavsim.metrics import ROOT, load_config, run_case, summarize
from run_time_gap_sweep import SEEDS, seed_means

OUT = ROOT / "outputs" / "sensitivity"
CASES = [("base (re-check every step, 17 m/s2)", {}),
         ("re-check every 0.5 s", {"merge_recheck_s": 0.5}),
         ("re-check every 1.0 s", {"merge_recheck_s": 1.0}),
         ("merge braking limit at rest 9 m/s2", {"merge_safe_decel_standstill_mps2": 9.0})]
SHARES = [0.0, 0.5, 1.0]


def one_run(args: tuple) -> dict:
    label, over, p, seed = args
    metric, tables, cfg = run_case(load_config(), penetration=p, seed=seed, controller="cacc", sim=over)
    return {"setting": label, **summarize(cfg, metric, tables)}


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    jobs = [(label, over, p, seed) for label, over in CASES for p in SHARES for seed in SEEDS]
    with ProcessPoolExecutor(max_workers=min(len(jobs), 200)) as pool:
        table = pd.DataFrame(list(pool.map(one_run, jobs, chunksize=2)))
    table.to_csv(OUT / "all_seeds.csv", index=False)
    means = seed_means(table, ["setting", "penetration"])
    means.to_csv(OUT / "seed_means.csv", index=False)
    pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40)
    print(means[["setting", "penetration", "congested_share", "waiting_at_10min_veh", "total_delay_veh_h",
                 "max_ramp_queue_veh", "ramp_overflow_veh", "merge_discharge_vph", "overlap_steps"]].round(2).to_string(index=False))


if __name__ == "__main__":
    main()
