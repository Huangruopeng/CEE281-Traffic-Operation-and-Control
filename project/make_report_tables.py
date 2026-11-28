#!/usr/bin/env python3
"""Tables of the final report, from the experiment outputs (run the experiment scripts first; see README).
Usage (from this folder):  python make_report_tables.py
Writes outputs/tables/*.tex (LaTeX rows) and prints them.
  summary_merge.tex     Table 3(a): every required test at the merge (means over 30 seeds)
  summary_platoon.tex   Table 3(b): lead-vehicle disturbance (platoon)
  ablation.tex          Table 4: CACC design ablation and merge-model uncertainty
"""

from __future__ import annotations

import pandas as pd

from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "outputs" / "tables"


def load(name: str) -> pd.DataFrame:
    return pd.read_csv(ROOT / "outputs" / name / "seed_means.csv")


def merge_row(label: str, r: pd.Series) -> str:
    return (f"{label} & {100 * r.congested_share:.0f} & {r.throughput_vph:,.0f} & "
            f"{r.total_delay_veh_h:.1f} $\\pm$ {r.total_delay_veh_h_ci:.1f} & {r.waiting_at_10min_veh:.0f} & "
            f"{r.minimum_gap_m:.1f} \\\\")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    cav, v2v, tmc = load("cav_sweep"), load("v2v_degradation"), load("tmc")

    def c(design: str, p: float, T: float = 1.0, main: float = 1900.0) -> pd.Series:
        g = cav[(cav.controller == design) & (cav.T_s == T) & (cav.mainline_vph == main) & (cav.penetration.round(2) == p)]
        return g.iloc[0]

    def v(kind: str, value: float, p: float) -> pd.Series:
        return v2v[(v2v.degradation == kind) & (v2v["value"].round(2) == value) & (v2v.penetration == p)].iloc[0]

    def t(meter: str, p: float) -> pd.Series:
        return tmc[(tmc.meter == meter) & (tmc.penetration == p)].iloc[0]

    tuned = [m for m in tmc.meter.unique() if "tuned" in m][0]
    target = tuned.split()[1].replace("%", "\\%")
    rows = ["\\multicolumn{6}{l}{\\emph{Nominal demand 2,600 veh/h (Run 4), human $T_h = 1.0$~s}} \\\\",
            merge_row("Human drivers (baseline)", c("cacc", 0.0))]
    rows += [merge_row(f"CACC, $p = {int(100 * p)}\\%$", c("cacc", p)) for p in (0.3, 0.5, 0.7, 1.0)]
    rows += [merge_row(f"ACC (no V2V), $p = {int(100 * p)}\\%$", c("acc", p)) for p in (0.5, 1.0)]
    rows += [merge_row("Mid-report CAV, $p = 50\\%$", c("idm_short_gap", 0.5))]
    rows += ["\\multicolumn{6}{l}{\\emph{Changed demand 2,700 veh/h (mainline 2,000)}} \\\\",
             merge_row("Human drivers", c("cacc", 0.0, main=2000.0))]
    rows += [merge_row(f"CACC, $p = {int(100 * p)}\\%$", c("cacc", p, main=2000.0)) for p in (0.5, 1.0)]
    rows += ["\\multicolumn{6}{l}{\\emph{Degraded V2V, nominal demand}} \\\\",
             merge_row("CACC $p = 50\\%$, 50\\% of messages lost", v("loss", 0.5, 0.5)),
             merge_row("CACC $p = 100\\%$, 50\\% of messages lost", v("loss", 0.5, 1.0)),
             merge_row("CACC $p = 100\\%$, 0.3~s latency", v("latency", 0.3, 1.0)),
             merge_row("CACC $p = 100\\%$, all messages lost (fallback)", v("loss", 1.0, 1.0))]
    rows += ["\\multicolumn{6}{l}{\\emph{More cautious human drivers, $T_h = 1.2$~s (Run 6)}} \\\\",
             merge_row("Human drivers", c("cacc", 0.0, T=1.2))]
    rows += [merge_row(f"CACC, $p = {int(100 * p)}\\%$", c("cacc", p, T=1.2)) for p in (0.7, 1.0)]
    rows += ["\\multicolumn{6}{l}{\\emph{Basic TMC (ramp metering), nominal demand}} \\\\",
             merge_row(f"ALINEA {target}, human drivers", t(tuned, 0.0)),
             merge_row(f"ALINEA {target}, D2 lost at 5 min (fallback)", t(tuned.replace(" (tuned)", ", D2 lost at 5 min"), 0.0)),
             merge_row(f"ALINEA {target}, CACC $p = 50\\%$", t(tuned, 0.5))]
    (OUT / "summary_merge.tex").write_text("\n".join(rows) + "\n")

    pl = pd.read_csv(ROOT / "outputs" / "platoon" / "summary.csv")
    names = {"human drivers": "Human drivers", "ACC (no V2V)": "ACC (no V2V)", "CACC": "CACC (ours)",
             "CACC, 30% of messages lost": "CACC, 30\\% lost", "CACC, 0.3 s latency": "CACC, 0.3~s latency",
             "CACC, 0.5 s latency (all messages too old)": "CACC, 0.5~s latency (fallback)",
             "mid-report CAV (IDM, 0.6 s)": "Mid-report CAV"}
    prow = []
    for case, label in names.items():
        n = pl[(pl.case == case) & (pl.disturbance == "normal")].iloc[0]
        s = pl[(pl.case == case) & (pl.disturbance == "strong")].iloc[0]
        prow.append(f"{label} & {n.amplification_f10:.2f} & {s.amplification_f10:.2f} & {s.minimum_gap_m:.1f} & "
                    f"{s.minimum_time_gap_s:.2f} & {s.hardest_braking_mps2:.1f} \\\\")
    (OUT / "summary_platoon.tex").write_text("\n".join(prow) + "\n")

    abl, sens = load("ablation"), load("sensitivity")
    arow = []
    for p in (0.5, 0.7, 1.0):
        cells = [f"{100 * abl[(abl.variant == var) & (abl.penetration.round(2) == p)].iloc[0].congested_share:.0f}"
                 for var in ("ours", "fallback 1.0 s", "no feedforward")]
        cells.append(f"{100 * c('idm_short_gap', p).congested_share:.0f}")
        arow.append(f"$p = {int(100 * p)}\\%$ & " + " & ".join(cells) + " \\\\")
    (OUT / "ablation.tex").write_text("\n".join(arow) + "\n")
    srow = []
    for setting, label in (("base (re-check every step, 17 m/s2)", "Base: re-check every 0.1~s, $b_{\\text{safe,max}} = 17$"),
                           ("re-check every 0.5 s", "Re-check every 0.5~s"), ("re-check every 1.0 s", "Re-check every 1.0~s"),
                           ("merge braking limit at rest 9 m/s2", "$b_{\\text{safe,max}} = 9$~m/s$^2$")):
        g = sens[sens.setting == setting].set_index("penetration")
        cells = [f"{100 * g.loc[p].congested_share:.0f} ({g.loc[p].max_ramp_queue_veh:.0f})" for p in (0.0, 0.5, 1.0)]
        srow.append(f"{label} & " + " & ".join(cells) + " \\\\")
    (OUT / "sensitivity.tex").write_text("\n".join(srow) + "\n")
    for f in ("summary_merge.tex", "summary_platoon.tex", "ablation.tex", "sensitivity.tex"):
        print(f"--- {f}\n" + (OUT / f).read_text())


if __name__ == "__main__":
    main()
