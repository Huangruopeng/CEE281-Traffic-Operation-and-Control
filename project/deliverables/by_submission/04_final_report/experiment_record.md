# Final report: experiment record

Seed sets: evaluation seeds 281-310 (30 per point); tuning seeds 311-330 (used only to choose the ALINEA target).

## 1. Design changes since the mid-report (and why)

1. **CAV controller.** The mid-report CAV was the IDM with a 0.6 s time gap behind a CAV. The course guide says a
   generic change in car-following parameters is not enough, and asks for a control law with measured inputs, update
   interval, bounds, fallback, the communicated states, handling of late or lost messages, and a command-to-motion
   response. New controller (`src/cavsim/cav.py`): the CACC law of Ploeg et al. (2011), constant-time-gap gap
   control plus the command of the CAV ahead received over V2V as feedforward (CACC, t = 0.6 s; see item 5).
   Without a valid message (vehicle ahead is human, or the newest message is older than 0.3 s) the same law runs
   without feedforward at t = 1.1 s (ACC, the fallback). Commands are limited to [-3.5, +2.0] m/s^2; a safety envelope
   (the IDM with T = 0) can brake harder, up to the 9 m/s^2 cap; the vehicle follows the command with a 0.1 s lag.
   The mid-report design is kept as `controller = "idm_short_gap"` and reproduces the mid-report numbers exactly.
2. **Debugging of the controller (before any reported run).** (a) Without feedforward, a CACC car closed in on a
   braking leader because its gap error was still positive (crash at t = 101.7 s, 100% CAVs, seed 281). (b) A
   kinematic collision-avoidance rule let cars creep into the vehicle ahead at low speed. (c) The merge check read
   the CAV command after the 9 m/s^2 cap, so it accepted merges that needed far more braking. Fixes: feedforward;
   the IDM-with-T=0 envelope; the merge check reads the uncapped command (as for human drivers).
   A smoke test after the fixes (20 seeds, Run 4 demand, CAV share 0.2/0.5/0.8/1.0, CACC and ACC) showed no
   collision; its numbers were seen before the predictions below (congested share CACC 100/60/10/0%, ACC
   100/100/95/100%), so predictions 1-2 below are not blind for those points. The platoon test (human, ACC, CACC,
   CACC with 30% loss, 0.5 s latency, mid-report design) was also run during debugging.
3. **Queue definition.** "Waiting" now also counts vehicles waiting at the road entry (mainline boundary queue),
   which happens only when the queue reaches the entry: queued = upstream of the merge and slower than 40 km/h, or
   waiting at the entry or in the ramp storage.
4. **Merge rule kept as in the mid-report.** We measured the capacity drop it causes: a congested merge passes
   1,490-1,590 veh/h (37% below the 2,519 veh/h capacity), while IDM queue discharge with no merge is 2,285 veh/h
   (9% below; `T = 1.0 s`), 2,032 (T = 1.2 s) and 2,854 (T = 0.6 s). So the merge itself causes most of the drop.
   Variants tried on 20 seeds (Run 4, p = 0/0.5/1.0, scripts in the session scratchpad): merge braking limit at rest
   9 m/s^2 (congested 40/15/0%, ramp queue up to 16), a yielding car that slows instead of stopping (discharge
   1,894-2,009 veh/h but 3-8 ramp vehicles per run overflow the storage), a "ghost" yield gap behind the car ahead
   (discharge 1,986 but ramp overflow 6.2), acceleration-lane insertion over 200 m (no change), gentle insertion
   (queue moves to the ramp). No cheap variant raised the discharge without starving the ramp; fixing it needs an
   acceleration lane with lane changes. We keep the rule, report the drop as a limitation and the 9 m/s^2 variant
   and the gap re-check interval as uncertainty tests.

5. **Controller refined after the source check (2026-11-27, about 17:20 PST, before any final result was looked
   at).** A full batch had been run with the simplified law u = k_p e + k_d e' + a_l; its outputs were overwritten
   unread. The reading of Ploeg et al. (2011) showed their law is the filter t du/dt + u = k_p e + k_d e' + u_l
   (eq. 7; k_p = 0.2, k_d = 0.7; vehicle lag 0.1 s; feedforward = the command u_l of the vehicle ahead, not its
   measured acceleration), and that with 150 ms message delay it is string stable only for t >= 0.67 s; without the
   feedforward (ACC) only for t >= 3.16 s. We now use exactly this law (anti-windup: the applied command is the
   filter state) and send the command over V2V. Platoon check (normal braking): CACC amplification 1.00 at the
   10th follower, 1.05 with strong braking, i.e. at the edge of string stability, as Ploeg's analysis predicts for
   t = 0.6 s; ACC 1.98. Smoke test (20 seeds): CACC congested 95/70/20/0% at p = 0.2/0.5/0.8/1.0, ACC 95/100/100/100%.
   Prediction 5 (stops) is therefore uncertain: the feedforward no longer damps waves, it only keeps them from growing.

## 2. Predictions, written before the final runs

1. **CACC share sweep, Run 4 (T = 1.0 s).** Capacity (zero gap error in steady state) reaches the 2,600 veh/h
   demand at p = 0.3-0.4. Congested share >= 80% up to p = 0.3, about 50% at p = 0.5, <= 10% from p = 0.8.
2. **ACC (no V2V).** Capacity stays at 2,514-2,602 veh/h for p <= 0.9 and ACC amplifies braking waves (platoon
   test), so the merge stays congested in >= 90% of runs at every share: ACC alone does not help.
3. **Run 6 (T = 1.2 s), CACC.** Capacity reaches 2,600 at p = 0.5-0.6; congested share >= 80% up to p = 0.5,
   <= 25% from p = 0.8. ACC: capacity grows a little (1.1 s < 1.2 s) but waves grow, so still >= 80% congested.
4. **Changed demand, mainline 2,000 veh/h (2,700 total, 107%), CACC.** Capacity reaches 2,700 at p = 0.45-0.5;
   congestion falls about 0.1-0.2 in p later than in Run 4.
5. **Stops per queued vehicle (congested runs).** With CACC about as many as with human drivers (about 4), not
   6-8 as with the mid-report design, because the feedforward damps waves.
6. **Degraded V2V (p = 0.5 and 1.0).** Loss 10% and 30%: congested share within 10 points of no loss (the 0.3 s
   timeout keeps most CACC time). Loss 50%: CACC time share falls by a third or more, congestion rises at p = 0.5.
   Loss 100% and latency 0.5 s (all messages too old): the same as the ACC design. Latency 0.2-0.3 s: small change
   in congestion, platoon amplification rises toward 1.
7. **Ramp metering.** Tuned ALINEA target about 13% (tuning seeds). Human drivers: congested share falls from about
   95% to about 30% and total delay by 20-30%, with ramp waiting instead; 50% CACC: metering changes little.
   D2 lost at 5 min: the fixed-rate fallback keeps most of the gain.
8. **Merge-model uncertainty (CACC design).** Gap re-check every 1 s lowers the congested share at p = 0 strongly
   (mid-report: 95 -> 5%) and raises the ramp queue; at p = 1 nothing changes (no congestion). Merge braking limit at
   rest 9 m/s^2: congested share at p = 0 falls to about 40% (exploration above) with a longer ramp queue.
9. **Safety.** No collision in any run; smallest gap about 1 m with CAVs (the envelope keeps s0 = 2 m except in
   brief transients); hardest braking 9 m/s^2 (merges), as with human drivers.

10. **Ablation (added after the CAV share sweep, before running it).** The CAV share sweep showed our CACC needs a
    larger share than the mid-report design (50% congested at p = 0.6 vs 0.5 -> 37%). Two design choices differ:
    the ACC fallback behind a human driver (1.1 s, string unstable) and the feedforward. Prediction: with the fallback
    at the human gap 1.0 s, the CACC curve moves close to the mid-report design (congested share at p = 0.5 within
    15 points of 37%); without feedforward, congestion is higher than ours at p = 0.5-0.8 (by 10 points or more) and
    queued vehicles stop more often.

## 3. Results (30 seeds; outputs/*/seed_means.csv; prediction check)

| # | Prediction | Result | Matched? |
|---|---|---|---|
| 1 | CACC Run 4: >= 80% congested to p = 0.3, ~50% at 0.5, <= 10% from 0.8 | 97% to p = 0.3, 87% at 0.4, 70% at 0.5, 50% at 0.6, 23% at 0.7-0.8, 10% at 0.9, 3% at 1.0 | partly: the fall comes about 0.1-0.2 later in p than the capacity curve |
| 2 | ACC: >= 90% congested at every share | 93-100% at every share; delay rises from 10.1 to 20.9 veh h at p = 1; throughput falls 1,818 -> 1,480 veh/h | yes, and ACC is worse than human drivers |
| 3 | Run 6 CACC: >= 80% to p = 0.5, <= 25% from 0.8; ACC still >= 80% | 100% to 0.4, 90% at 0.5, 87% at 0.6, 50% at 0.7, 23% at 0.8, 3% at 1.0; ACC 100% at every share | yes |
| 4 | Demand 2,700: congestion falls 0.1-0.2 later | 77% at 0.5, 70% at 0.6, 47% at 0.7, 33% at 0.8, 10% at 1.0 | yes |
| 5 | Stops per queued vehicle with CACC ~4 | 3.8-4.6 for p <= 0.7; 0.8-2.3 at p >= 0.8 (few congested runs: the queue crawls); ACC 4.4 -> 7.4; mid-report design 6-8 at p >= 0.8 | yes (fewer at high p) |
| 6 | V2V loss 10-30%: within 10 points; 50%: worse at p = 0.5; 100% loss / 0.5 s latency = ACC | loss 10/30%: 70/77% (p = 0.5), 3/3% (p = 1); 50%: 77%, 10%; 100% and 0.5 s: 100% congested; latency 0.2-0.3 s: 73%, 7% | yes |
| 7 | ALINEA ~13%; humans 95 -> ~30%, delay -20-30%; 50% CACC little change; D2-lost keeps most gain | target 13% chosen on tuning seeds; 97 -> 33%, delay 10.1 -> 7.6 (-25%); with 50% CACC 70 -> 17%, 8.2 -> 4.1 veh h; D2 lost 37%, 9.0 veh h, 1.8 ramp vehicles unserved | mostly; metering still helps a lot with 50% CACC |
| 8 | Re-check 1 s lowers p = 0 congestion strongly; b_safe,max = 9 -> ~40% | re-check 1.0 s: 57% (p = 0), 23% (0.5), 0% (1); 0.5 s: no change; b_safe,max 9: 37%, 67%, 0% | yes (re-check effect smaller than mid-report's 95 -> 5%) |
| 9 | No collision; min gap ~1 m with CAVs; braking 9 m/s^2 at merges | no collision in any run; min gap 0.8-1.0 m with CAVs (human 1.8 m); hardest braking 9 m/s^2 in every setting with merges | yes |
| 10 | Ablation: fallback 1.0 s near mid-report design (within 15 points of 37% at p = 0.5); no feedforward >= 10 points worse, more stops | fallback 1.0 s: 60% (p = 0.5), 13% (0.7); no feedforward: 87%, 87%, 40% at p = 1, stops 6-9 | partly: feedforward matters far more than the fallback gap |

Platoon (lead-vehicle disturbance, speed drop of the 10th follower / leader's): human 0.70 (strong braking 0.73), ACC 1.98
(1.69), CACC 1.00 (1.05), CACC 30% loss 1.04, 0.3 s latency 1.32, 0.5 s latency 1.67, mid-report design 0.85. No collision.

Interpretation. CACC removes congestion only at high shares, later than its steady-state capacity suggests, because
(a) a CAV behind a human driver falls back to ACC (1.1 s gap, string unstable), so at p = 0.5 half the CAVs amplify
merge disturbances, and (b) at t = 0.6 s the Ploeg law is only at the edge of string stability. Communication is the
key: the same law without feedforward is far worse, and ACC alone is worse than human drivers. Ramp metering and CACC
add up. The mid-report design overstated the CAV benefit (it assumed CAVs behind humans drive like humans and used
the well-damped IDM).

## 4. Post-hoc finding and a held-out check (prediction written 2026-11-27 22:04 PT, before running)

Finding (after the runs above, so not a prediction). Plotted against demand / steady-state capacity D / C(p), the three
CACC cases (nominal, demand 2,700, human T = 1.2 s) are half congested at the same ratio, 0.89-0.90 (interpolated
between shares); the mid-report design at 0.96; human drivers between 0.96 (Run 5, 0%) and 1.03 (Run 4, 97%); ACC is
100% congested even at 0.95 (p = 1). The order is the order of the platoon amplification (ACC 1.98 > CACC 1.00 >
mid-report 0.85 > human 0.70): the more a stream amplifies disturbances, the further below capacity it breaks down.
Rule fitted on these runs: CACC traffic is half congested when C(p) = D / 0.9.

11. **Held-out check of the rule (new demands, not used to fit it; script run_dc_check.py).** CACC design, T = 1.0 s,
    30 seeds (281-310), p = 0-1.
    (a) Demand 2,800 veh/h as mainline 2,100 + ramp 700: C(p) = 2,800 / 0.9 = 3,111 at p = 0.72, so half the runs
        congested at p = 0.72 (between 0.65 and 0.80), and at most about 25% at p = 0.9.
    (b) Demand 2,800 veh/h as mainline 1,900 + ramp 900: the rule uses only total demand, so it again says p = 0.72.
        More ramp vehicles mean more merges per minute, so if merge disturbances set the margin, congestion falls later
        than in (a); we expect p(50%) between 0.72 and 0.85.

Result (outputs/dc_check/seed_means.csv, 30 seeds):

| # | Prediction | Result | Matched? |
|---|---|---|---|
| 11a | 2,100 + 700: half congested at p = 0.72 (0.65-0.80); <= ~25% at p = 0.9 | 90% at p = 0.5, 83% at 0.6, 67% at 0.7, 43% at 0.8, 17% at 0.9, 3% at 1.0: half at p = 0.77 (D/C = 0.86) | yes, within the range, 0.05 later than the rule |
| 11b | 1,900 + 900: half congested later than (a), p = 0.72-0.85 | 97% at 0.6, 83% at 0.7, 57% at 0.8, 30% at 0.9, 13% at 1.0: half at p = 0.83 (D/C = 0.82) | yes |

So the rule C(p) = D / 0.9 is a little optimistic at higher demand: the margin below capacity grows with demand and with
the ramp share (more merges, more disturbances), from 10% to about 18%. Capacity plus a 10-20% margin predicts the
share for half congestion within about 0.1. In both held-out demands every run with ramp overflow is a congested run
(at high p the few congested runs discharge slowly and the ramp storage fills); the same holds in the main CACC sweep
(e.g. nominal p = 0.8-0.9: 2 overflowed ramp vehicles per run on average, up to 35 in one run).

Time-space figure (Fig. 4) now uses seed 302 instead of seed 281: seed 281 at 50% CACC was not congested (delay 1.5 veh h)
while 70% of runs are (median 8.1 veh h). Seed 302 is the only seed whose total delay is within 10 percentile points of
the median in all four panels (no CAVs 9.8, 100% ACC 21.5, 50% CACC 5.0, 70% CACC 1.4 veh h) and whose verdict is the
majority verdict in each.
