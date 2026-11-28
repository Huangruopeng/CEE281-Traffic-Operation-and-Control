"""Vehicle-level CAV controller.

A CAV drives with cooperative adaptive cruise control (CACC) when the vehicle ahead is also a CAV and its V2V
messages arrive; otherwise it falls back to adaptive cruise control (ACC) with a longer time gap. Both use the
constant-time-gap spacing policy and the feedback law of Ploeg et al. (2011); CACC adds the acceleration of the
vehicle ahead, received over V2V, as a feedforward term. ACC is the same law without it, which isolates the value
of communication. The ACC time gap is the shortest setting of production ACC (Shladover et al. 2012).
A safety envelope bounds the command from above: the IDM without its time-gap term (T = 0). It does not act near
the controller's own gap, accelerates toward the desired speed on a free road (cruise), never lets the gap fall
below s0 and brakes hard when closing fast (collision avoidance).

Inputs
  measured on board (radar): gap s to the vehicle (or merge slot) ahead and its speed v_l; own speed v and
  acceleration a
  communicated (V2V, only from a CAV ahead): its acceleration a_l, sent every 0.1 s, received after a latency,
  possibly lost; a message older than the timeout is ignored (then ACC)
Law (every time step)
  gap error  e = s - s0 - t v,   its rate  e' = (v_l - v) - t a,   t = 0.6 s (CACC) or 1.1 s (ACC)
  gap control  u_gap = k_p e + k_d e' (+ a_l in CACC), limited to [-b_auto, a_auto]
  envelope  u_env = a [1 - (v/v0)^delta - (s*/s)^2],  s* = s0 + max(0, v (v - v_l) / (2 sqrt(a b)))
  u = min(u_gap, u_env)
Output
  acceleration command u; the vehicle follows it with a first-order lag, within the braking cap (core.py). The merge
  rule reads the uncapped command, as it reads the uncapped IDM acceleration of a human driver.
"""

from __future__ import annotations

import math
from typing import Any


def safety_envelope(v: float, gap: float | None, v_lead: float | None, idm: dict[str, Any], v_set: float) -> float:
    """IDM acceleration with time gap T = 0 (free-road term plus the braking needed to keep s0)."""
    a, b = float(idm["maximum_accel_mps2"]), float(idm["comfortable_decel_mps2"])
    free = a * (1.0 - (v / max(v_set, 0.1)) ** float(idm["accel_exponent"]))
    if gap is None:
        return free
    s_star = float(idm["minimum_gap_m"]) + max(0.0, v * (v - v_lead) / (2.0 * math.sqrt(a * b)))
    return free - a * (s_star / max(gap, 0.1)) ** 2


def cav_command(v: float, a: float, gap: float | None, v_lead: float | None, a_lead_msg: float | None,
                p: dict[str, Any], idm: dict[str, Any], v_set: float) -> tuple[float, str]:
    """Acceleration command [m/s^2] and mode of one CAV (see the module docstring).

    gap / v_lead: radar measurement of the vehicle ahead, None if nothing is within radar range.
    a_lead_msg: acceleration of the vehicle ahead from a valid V2V message, None if there is no valid message.
    idm: the IDM parameters used by the safety envelope (the human ones; its time gap is not used).
    """
    if gap is not None and gap > float(p["radar_range_m"]):
        gap = v_lead = None
    u_env = safety_envelope(v, gap, v_lead, idm, v_set)
    if gap is None:
        u, mode = u_env, "cruise"
    else:
        cooperative = a_lead_msg is not None
        t_gap = float(p["cacc_time_gap_s"] if cooperative else p["acc_time_gap_s"])
        e = gap - float(p["standstill_gap_m"]) - t_gap * v
        e_dot = (v_lead - v) - t_gap * a
        u_gap = float(p["gap_kp_per_s2"]) * e + float(p["gap_kd_per_s"]) * e_dot + (a_lead_msg if cooperative else 0.0)
        u_gap = min(max(u_gap, -float(p["max_decel_mps2"])), float(p["max_accel_mps2"]))
        if u_gap <= u_env:
            u, mode = u_gap, "CACC" if cooperative else "ACC"
        else:
            u, mode = u_env, "collision avoidance" if u_env < -float(p["max_decel_mps2"]) else "cruise"
    return float(u), mode
