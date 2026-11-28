# When does an on-ramp merge jam, and how many cooperative automated vehicles prevent it?

CEE C181/C281 design project, Fall 2026, final pathway: connected and automated vehicles (CAV).
Group 8: Seunghun Oh and Ruopeng Huang.

A one-lane, 2.5 km freeway with one on-ramp merge at 1.6 km, the only bottleneck. Mainline and ramp vehicles
arrive at random (Poisson) for 10 minutes; each run lasts 15 minutes. Human drivers follow the Intelligent Driver
Model (IDM, Treiber and Kesting Table 11.2). Ramp vehicles merge with a MOBIL-type safety check, or by zipper
(taking turns) when traffic is slower than 40 km/h. **CAVs** are driven by a vehicle-level controller
(`src/cavsim/cav.py`): the CACC law of Ploeg et al. (2011) with a 0.6 s time gap, using the command of the CAV
ahead received over V2V (sent every 0.1 s, with latency and possible loss); without a valid message (human ahead,
or the newest message older than 0.3 s) the same law runs without it at a 1.1 s gap (ACC, the fallback). Commands
stay within -3.5 / +2.0 m/s^2 (ISO 15622); a safety envelope (the IDM with T = 0) can brake up to the 9 m/s^2 cap;
the car follows the command with a 0.1 s lag. A ramp meter (fixed rate or ALINEA occupancy feedback, the basic
TMC) can control ramp releases; it is off unless stated. Detectors D1 (1,450 m) and D2 (2,050 m) report 30-s
counts, mean speeds and occupancies.

**Congested**: D1's 30-s mean speed is below 11.1 m/s (40 km/h) for at least 4 consecutive intervals.
**Queued**: upstream of the merge and slower than 40 km/h, or waiting at the road entry or in the ramp storage.

## Reproduce the results

Python 3.11 with the packages in `requirements.txt`:

```bash
python -m venv .venv && .venv/bin/pip install -r requirements.txt
```

From this folder, run the commands in this order (each experiment takes about a minute on a many-core machine and
up to an hour on a laptop; all use 30 random seeds, 281-310, unless stated):

| Command | What it produces |
|---|---|
| `python -m unittest discover -s tests` | Unit tests: IDM, CACC/ACC mode switching and message timeout, safety envelope, conservation, detector recount, no collisions, mid-report design reproduced |
| `python run_checks.py` | `outputs/checks/`: no queue without ramp traffic, detector recount, time-step sensitivity (0, 50, 100% CAVs), IDM queue discharge without a merge |
| `python run_platoon.py` | `outputs/platoon/`: lead-vehicle disturbance (string stability) for human, ACC, CACC, degraded V2V, mid-report design |
| `python run_time_gap_sweep.py` | `outputs/time_gap_sweep/`: human drivers, time gap 0.8/1.0/1.2 s x ramp 200/700 veh/h (Runs 1-6) |
| `python run_cav_sweep.py` | `outputs/cav_sweep/`: CAV share 0-100% for CACC, ACC and the mid-report design; human T = 1.2 s; demand 2,700 veh/h |
| `python run_dc_check.py` | `outputs/dc_check/`: held-out check of the demand/capacity rule (CACC, demand 2,800 veh/h as 2,100 + 700 and 1,900 + 900) |
| `python run_v2v_degradation.py` | `outputs/v2v_degradation/`: message loss 0-100% and latency 0.1-0.5 s at 50% and 100% CAVs |
| `python run_ablation.py` | `outputs/ablation/`: CACC without feedforward; ACC fallback at 1.0 s |
| `python run_sensitivity.py` | `outputs/sensitivity/`: merge-model uncertainty (gap re-check interval, merge braking limit) |
| `python make_demo_video.py` | `outputs/demo/demo_seed281.mp4`: presentation demo, seed 281 with human drivers, 70% CACC and 100% ACC side by side (needs ffmpeg) |
| `python run_tmc.py` | `outputs/tmc/`: ALINEA target chosen on seeds 311-330, then no meter / fixed 600, 900 / ALINEA, 0% and 50% CAVs, D2 lost, demand 2,700 |
| `python make_report_figures.py` | `outputs/figures/`: the figures of the report |
| `python make_report_tables.py` | `outputs/tables/`: the LaTeX rows of the report tables |

`all_seeds.csv` has one row per run; `seed_means.csv` has means over seeds with 95% confidence intervals (Student t
for means, Wilson for shares).

### Where each figure and table of the final report comes from

| Report item | Source |
|---|---|
| Fig. 1 (road and merge rule) | drawing of the model, no simulation output |
| Fig. 2 (capacity theory and its test) | `run_time_gap_sweep.py`, `run_cav_sweep.py`, `run_dc_check.py`, then `make_report_figures.py` -> `capacity_theory_vs_runs.png` (panel a needs no runs) |
| Fig. 3 (CAV share results) | `run_cav_sweep.py`, then `make_report_figures.py` -> `cav_sweep_results.png` |
| Fig. 4 (time-space diagrams) | `make_report_figures.py` -> `time_space_cav.png` (seed 302: delay near the median of the 30 seeds in all four panels) |
| Fig. 5 (lead-vehicle disturbance) | `run_platoon.py`, then `make_report_figures.py` -> `platoon_disturbance.png` |
| Appendix figures (ramp metering) | `run_tmc.py`, then `make_report_figures.py` -> `tmc_results.png`, `tmc_trace.png` |
| Table 1 (source-to-design) | `configs/scenarios.json`, `src/cavsim/cav.py`, `src/cavsim/core.py` |
| Table 2 (summary of all required tests) | all experiment scripts, then `make_report_tables.py` -> `summary_merge.tex`, `summary_platoon.tex` |
| Table 3 (ablation and merge-model uncertainty) | `run_ablation.py`, `run_sensitivity.py`, then `make_report_tables.py` -> `ablation.tex`, `sensitivity.tex` |
| Appendix verification table | `run_checks.py` -> `outputs/checks/checks.csv`, `queue_discharge.csv` |
| Other numbers in the text | `outputs/*/seed_means.csv` |

## Live view

```bash
python run_live.py --port 8781
```

Then open <http://127.0.0.1:8781>. Choose any run (Runs 1-6: time gap x ramp demand), CAV share (0-100%), CAV design
(CACC with V2V, ACC without V2V, or the mid-report CAV), ramp meter
(none, fixed 600/900 veh/h, ALINEA 17/15/13%, ALINEA 13% with D2 lost at 5 min) and seed. The side panel shows
the D1 congestion rule and what the TMC observes and decides every 30 s; the vehicle inspector shows each CAV's
controller mode (CACC, ACC, cruise, collision avoidance). The live view runs the same `FreewaySimulation.step()` as
the batch runs.

## Files

- `configs/scenarios.json`: every parameter value.
- `src/cavsim/core.py`: the simulator (IDM, merge rule and zipper, arrivals, detectors, ramp queue, ramp meter,
  V2V messages, command-to-motion lag).
- `src/cavsim/cav.py`: the CAV controller (CACC/ACC law, safety envelope, modes).
- `src/cavsim/metrics.py`: one run with given changes, congestion and queue definitions, wave measures, capacity.
- `deliverables/by_submission/`: assignment instructions and records for each submission, including the
  experiment record with predictions written before each final run (`04_final_report/experiment_record.md`).
  The Intermediate 1 and 2 folders are records made with earlier versions of the model.

## Known limitations

- The merge is a single point; a congested merge passes 1,500-1,590 veh/h, a capacity drop of about 37%, far above
  the 2-20% (7% default) of the Highway Capacity Manual. Most of it comes from the zipper at one point (the IDM's own
  queue discharge is only 9% below capacity).
- Results with human drivers depend on how aggressively ramp drivers merge (gap re-check interval, merge braking
  limit); see `run_sensitivity.py`.
- One lane, no lane changes, no sensor noise, no pure actuator delay; Poisson arrivals.
