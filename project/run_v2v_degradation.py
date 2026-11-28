#!/usr/bin/env python3
"""Degraded communication: CACC with lost or late V2V messages, Run 4 demand, 30 seeds.
A CAV ignores a message older than the timeout and then drives with ACC (the fallback).
Cases: message loss 0, 10, 30, 50, 100% (100% = never cooperative) and latency 0.1 (nominal), 0.2, 0.3 and 0.5 s
(0.5 s is longer than the 0.3 s timeout, so every message is too old), at 50% and 100% CAVs.
Usage (from this folder):  python run_v2v_degradation.py
Writes outputs/v2v_degradation/ (all_seeds.csv, seed_means.csv).
"""

from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
import sys

import pandas as pd

sys.path.insert(0, "src")
from cavsim.metrics import ROOT, load_config, run_case, summarize
from run_time_gap_sweep import SEEDS, seed_means

OUT = ROOT / "outputs" / "v2v_degradation"
CASES = ([("loss", x, {"message_loss_prob": x}) for x in (0.0, 0.1, 0.3, 0.5, 1.0)]
         + [("latency", x, {"message_latency_s": x}) for x in (0.2, 0.3, 0.5)])
SHARES = [0.5, 1.0]


def one_run(args: tuple) -> dict:
    kind, value, over, p, seed = args
    metric, tables, cfg = run_case(load_config(), penetration=p, seed=seed, controller="cacc", cav=over)
    return {"degradation": kind, "value": value, **summarize(cfg, metric, tables)}


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    jobs = [(k, x, o, p, seed) for k, x, o in CASES for p in SHARES for seed in SEEDS]
    with ProcessPoolExecutor(max_workers=min(len(jobs), 200)) as pool:
        table = pd.DataFrame(list(pool.map(one_run, jobs, chunksize=2)))
    table.to_csv(OUT / "all_seeds.csv", index=False)
    means = seed_means(table, ["degradation", "value", "penetration"])
    means.to_csv(OUT / "seed_means.csv", index=False)
    pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40)
    print(means[["degradation", "value", "penetration", "congested_share", "waiting_at_10min_veh", "total_delay_veh_h",
                 "throughput_vph", "cacc_time_share", "minimum_gap_m", "hardest_braking_mps2",
                 "overlap_steps"]].round(3).to_string(index=False))


if __name__ == "__main__":
    main()
