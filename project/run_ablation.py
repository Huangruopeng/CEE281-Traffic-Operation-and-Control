#!/usr/bin/env python3
"""Ablation of the CACC design, Run 4 demand, 30 seeds: which design choice makes the difference?
  ours            CACC (0.6 s, feedforward) with ACC fallback at 1.1 s behind human drivers
  fallback 1.0 s  the same, but the ACC fallback keeps the human time gap 1.0 s
  no feedforward  CACC mode without the command of the vehicle ahead (0.6 s gap only)
Usage (from this folder):  python run_ablation.py
Writes outputs/ablation/ (all_seeds.csv, seed_means.csv).
"""

from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
import sys

import pandas as pd

sys.path.insert(0, "src")
from cavsim.metrics import ROOT, load_config, run_case, summarize
from run_time_gap_sweep import SEEDS, seed_means

OUT = ROOT / "outputs" / "ablation"
VARIANTS = [("ours", {}), ("fallback 1.0 s", {"acc_time_gap_s": 1.0}), ("no feedforward", {"cacc_feedforward": False})]
SHARES = [round(0.1 * i, 1) for i in range(1, 11)]


def one_run(args: tuple) -> dict:
    label, over, p, seed = args
    metric, tables, cfg = run_case(load_config(), penetration=p, seed=seed, controller="cacc", cav=over)
    return {"variant": label, **summarize(cfg, metric, tables)}


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    jobs = [(label, over, p, seed) for label, over in VARIANTS for p in SHARES for seed in SEEDS]
    with ProcessPoolExecutor(max_workers=min(len(jobs), 200)) as pool:
        table = pd.DataFrame(list(pool.map(one_run, jobs, chunksize=2)))
    table.to_csv(OUT / "all_seeds.csv", index=False)
    means = seed_means(table, ["variant", "penetration"])
    means.to_csv(OUT / "seed_means.csv", index=False)
    pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40)
    print(means[["variant", "penetration", "congested_share", "waiting_at_10min_veh", "total_delay_veh_h", "throughput_vph",
                 "stops_per_queued_vehicle", "minimum_gap_m", "overlap_steps"]].round(2).to_string(index=False))


if __name__ == "__main__":
    main()
