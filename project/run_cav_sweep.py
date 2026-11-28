#!/usr/bin/env python3
"""CAV share sweep at the merge, 30 seeds per point.

Main question: at the demand of Run 4 (1,900 + 700 veh/h, 103% of the human capacity), how large a CAV share is
needed so that the merge is no longer congested, and do queued vehicles stop fewer times?
Designs: CACC with ACC fallback (ours), ACC only (no V2V, isolates communication), and the mid-report design (IDM
with a 0.6 s gap behind a CAV). Human time gap T = 1.0 s (Run 4) and 1.2 s (Run 6, human-behavior uncertainty).
Changed demand: mainline 2,000 veh/h (total 2,700, 107%) for CACC and ACC.
Predictions were recorded before running in deliverables/by_submission/04_final_report/experiment_record.md.
Usage (from this folder):  python run_cav_sweep.py
Writes outputs/cav_sweep/ (all_seeds.csv, seed_means.csv).
"""

from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
import sys

import pandas as pd

sys.path.insert(0, "src")
from cavsim.metrics import ROOT, load_config, run_case, summarize
from run_time_gap_sweep import SEEDS, seed_means

OUT = ROOT / "outputs" / "cav_sweep"
SHARES = [round(0.1 * i, 1) for i in range(11)]
SETTINGS = (  # (design, human time gap T [s], mainline demand [veh/h])
    [(design, 1.0, 1900.0) for design in ("cacc", "acc", "idm_short_gap")]
    + [(design, 1.2, 1900.0) for design in ("cacc", "acc")]
    + [(design, 1.0, 2000.0) for design in ("cacc", "acc")]
)


def one_run(args: tuple) -> dict:
    design, T, mainline, p, seed = args
    metric, tables, cfg = run_case(load_config(), T=T, ramp=700.0, mainline=mainline, penetration=p, seed=seed,
                                   controller=design)
    return {"mainline_vph": mainline, **summarize(cfg, metric, tables)}


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    jobs = [(d, T, m, p, seed) for d, T, m in SETTINGS for p in SHARES for seed in SEEDS]
    with ProcessPoolExecutor(max_workers=min(len(jobs), 200)) as pool:
        table = pd.DataFrame(list(pool.map(one_run, jobs, chunksize=4)))
    table.to_csv(OUT / "all_seeds.csv", index=False)
    means = seed_means(table, ["controller", "T_s", "mainline_vph", "penetration"])
    means.to_csv(OUT / "seed_means.csv", index=False)
    pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40)
    print(means[["controller", "T_s", "mainline_vph", "penetration", "congested_share", "waiting_at_10min_veh",
                 "total_delay_veh_h", "throughput_vph", "stops_per_queued_vehicle", "minimum_gap_m",
                 "hardest_braking_mps2", "overlap_steps"]].round(2).to_string(index=False))


if __name__ == "__main__":
    main()
