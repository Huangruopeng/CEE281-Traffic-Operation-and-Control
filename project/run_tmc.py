#!/usr/bin/env python3
"""Basic TMC: ramp metering at the merge, Run 4 demand.
Step 1 (tuning seeds 311-330, human drivers): ALINEA with target occupancy 11-19%; the target with the lowest total
delay (no ramp overflow) is kept, so that it is not chosen on the seeds it is evaluated on.
Step 2 (evaluation seeds 281-310): no meter vs. fixed rate (600 or 900 veh/h) vs. ALINEA (17% = occupancy at
capacity, and the chosen target), with 0% and 50% CAVs (CACC), plus a degraded-information test (detector D2 lost
from 5 min on: the meter falls back to the fixed rate of 600 veh/h) and a changed-demand test (mainline 2,000 veh/h).
Usage (from this folder):  python run_tmc.py
Writes outputs/tmc/ (tuning.csv, all_seeds.csv, seed_means.csv, alinea_trace_seed281.csv).
"""

from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
import sys

import pandas as pd

sys.path.insert(0, "src")
from cavsim.metrics import ROOT, load_config, mean_ci, run_case, share_ci, summarize
from run_time_gap_sweep import SEEDS, TUNING_SEEDS

OUT = ROOT / "outputs" / "tmc"
TARGETS = [11.0, 12.0, 13.0, 14.0, 15.0, 16.0, 17.0, 18.0, 19.0]


def one_run(args: tuple) -> dict:
    label, mode, rate, target, p, failure, mainline, seed = args
    config = load_config()
    config["ramp_meter"].update(fixed_rate_vph=rate, target_occupancy_pct=target)
    metric, tables, cfg = run_case(config, penetration=p, seed=seed, meter_mode=mode, detector_failure_s=failure,
                                   controller="cacc", mainline=mainline)
    return {**summarize(cfg, metric, tables), "meter": label, "target_pct": target}


def run_all(jobs: list) -> pd.DataFrame:
    with ProcessPoolExecutor(max_workers=min(len(jobs), 200)) as pool:
        return pd.DataFrame(list(pool.map(one_run, jobs, chunksize=2)))


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    tuning = run_all([(f"ALINEA {t:.0f}%", "alinea", 600.0, t, 0.0, None, 1900.0, s) for t in TARGETS for s in TUNING_SEEDS])
    tuning.to_csv(OUT / "tuning.csv", index=False)
    by_target = tuning.groupby("target_pct").agg(delay=("total_delay_veh_h", "mean"), overflow=("ramp_overflow_veh", "mean"),
                                                 congested=("congested", "mean"))
    print(by_target.round(2).to_string())
    best = float(by_target[by_target.overflow < 0.5].delay.idxmin())
    print("chosen target occupancy:", best)

    cases = []
    for p in (0.0, 0.5):
        cases += [("no meter", "unmetered", 600.0, 17.0, p, None, 1900.0),
                  ("fixed 600 veh/h", "fixed", 600.0, 17.0, p, None, 1900.0),
                  ("fixed 900 veh/h", "fixed", 900.0, 17.0, p, None, 1900.0),
                  ("ALINEA 17%", "alinea", 600.0, 17.0, p, None, 1900.0),
                  (f"ALINEA {best:.0f}% (tuned)", "alinea", 600.0, best, p, None, 1900.0)]
    cases.append((f"ALINEA {best:.0f}%, D2 lost at 5 min", "alinea", 600.0, best, 0.0, 300.0, 1900.0))
    cases += [("no meter, mainline 2,000", "unmetered", 600.0, 17.0, 0.0, None, 2000.0),
              (f"ALINEA {best:.0f}%, mainline 2,000", "alinea", 600.0, best, 0.0, None, 2000.0)]
    table = run_all([(*case, seed) for case in cases for seed in SEEDS])
    table.to_csv(OUT / "all_seeds.csv", index=False)
    rows = []
    for (label, p), g in table.groupby(["meter", "penetration"], sort=False):
        share, low, high = share_ci(g.congested)
        row = {"meter": label, "penetration": p, "congested_share": share, "congested_share_low": low,
               "congested_share_high": high}
        for col in ("total_delay_veh_h", "boundary_delay_veh_h", "waiting_at_10min_veh", "max_ramp_queue_veh",
                    "ramp_overflow_veh", "throughput_vph"):
            row[col], row[col + "_ci"] = mean_ci(g[col])
        row.update(minimum_gap_m=g.minimum_gap_m.min(), hardest_braking_mps2=g.hardest_braking_mps2.min(),
                   overlap_steps=int(g.overlap_steps.sum()), conservation_ok=bool(g.conservation_ok.all()))
        rows.append(row)
    means = pd.DataFrame(rows)
    means.to_csv(OUT / "seed_means.csv", index=False)
    # decision trace of one run: what the meter saw and did every 30 s
    config = load_config()
    config["ramp_meter"]["target_occupancy_pct"] = best
    _, tables, _ = run_case(config, meter_mode="alinea", controller="cacc")
    tables["meter"].to_csv(OUT / "alinea_trace_seed281.csv", index=False)
    pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30)
    print(means.round(2).to_string(index=False))


if __name__ == "__main__":
    main()
