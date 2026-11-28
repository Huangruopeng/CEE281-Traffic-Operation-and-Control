from collections import deque
import math
import sys
from pathlib import Path
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from cavsim.cav import cav_command
from cavsim.core import FreewaySimulation, Vehicle, idm_acceleration
from cavsim.metrics import count_error_veh, equilibrium_spacing_m, load_config, run_case, summarize


class CoreTests(unittest.TestCase):
    def setUp(self):
        self.config = load_config()
        self.idm = self.config["human_idm"]
        self.v0 = self.config["simulation"]["free_speed_mps"]

    def test_idm_free_motion(self):
        """On an empty road a vehicle at rest accelerates at a."""
        vehicle = Vehicle("v", 0.0, 0.0, 0.0, "mainline", False, 0.0)
        self.assertAlmostEqual(idm_acceleration(vehicle, None, self.v0, self.idm, 5.0), self.idm["maximum_accel_mps2"])

    def test_idm_equilibrium(self):
        """At the equilibrium spacing s_e(v) and equal speeds the acceleration is zero."""
        v = 20.0
        spacing = float(equilibrium_spacing_m(np.array([v]), self.idm, 5.0, self.v0)[0])
        follower = Vehicle("f", 0.0, v, 0.0, "mainline", False, 0.0)
        leader = Vehicle("l", spacing, v, 0.0, "mainline", False, 0.0)
        self.assertAlmostEqual(idm_acceleration(follower, leader, self.v0, self.idm, 5.0), 0.0, places=6)

    def test_cacc_only_behind_cav_with_fresh_message(self):
        """CACC (short gap, feedforward) only behind a CAV whose newest message is within the timeout; else ACC."""
        c = self.config
        sim = FreewaySimulation(c["simulation"], c["human_idm"], c["cav"], c["ramp_meter"], c["base_scenario"])
        sim.time_s = 10.0
        leader_cav = Vehicle("lc", 20.0, 20.0, -1.0, "mainline", True, 0.0)   # gap 15 m
        leader_human = Vehicle("lh", 20.0, 20.0, -1.0, "mainline", False, 0.0)
        follower = Vehicle("f", 0.0, 20.0, 0.0, "mainline", True, 0.0)
        sim.messages["lc"] = deque([(9.95, 9.85, 20.0, -1.0)])           # sent 0.15 s ago: valid
        self.assertEqual(sim._follow_accel(follower, leader_cav)[1], "CACC")
        self.assertEqual(sim._follow_accel(follower, leader_human)[1], "ACC")
        sim.messages["lc"] = deque([(9.6, 9.5, 20.0, -1.0)])             # 0.5 s old: too old -> ACC
        self.assertEqual(sim._follow_accel(follower, leader_cav)[1], "ACC")
        slot = Vehicle("zipper_slot", 20.0, 0.0, 0.0, "virtual", True, 0.0)
        self.assertNotEqual(sim._follow_accel(follower, slot)[1], "CACC")   # the merge slot sends no messages

    def test_cav_equilibrium_gap(self):
        """At the CACC gap s0 + t v with equal speeds and no acceleration the gap command stays zero."""
        p = self.config["cav"]
        v = 20.0
        gap = p["standstill_gap_m"] + p["cacc_time_gap_s"] * v
        u, mode = cav_command(v, 0.0, 0.0, gap, v, 0.0, p, self.idm, self.v0, 0.1)
        self.assertEqual(mode, "CACC")
        self.assertAlmostEqual(u, 0.0, places=9)

    def test_cav_envelope_brakes_inside_s0(self):
        """Closer than s0 and closing, the safety envelope brakes harder than the automation limit."""
        p = self.config["cav"]
        u, mode = cav_command(5.0, 0.0, 0.0, 1.0, 4.0, None, p, self.idm, self.v0, 0.1)
        self.assertEqual(mode, "collision avoidance")
        self.assertLess(u, -p["max_decel_mps2"])

    def test_base_case_conservation_detectors_no_collision(self):
        metric, tables, cfg = run_case(self.config)
        row = summarize(cfg, metric, tables)
        self.assertTrue(row["conservation_ok"])
        self.assertEqual(metric["overlap_steps"], 0)
        self.assertEqual(count_error_veh(tables["observations"], tables["crossings"]), 0)
        self.assertEqual(row["waiting_at_10min_veh"], 99)       # Run 4, seed 281 (mid-report result)

    def test_cav_designs_no_collision(self):
        for design in ("cacc", "acc", "idm_short_gap"):
            for p in (0.5, 1.0):
                metric, tables, cfg = run_case(self.config, penetration=p, controller=design)
                self.assertEqual(metric["overlap_steps"], 0, (design, p))
                self.assertTrue(math.isfinite(metric["minimum_gap_m"]) and metric["minimum_gap_m"] > 0)

    def test_mid_report_cav_design_reproduced(self):
        """The mid-report CAV design gives the mid-report result (Run 4, seed 281, 50% CAVs: not congested)."""
        metric, tables, cfg = run_case(self.config, penetration=0.5, controller="idm_short_gap")
        self.assertFalse(summarize(cfg, metric, tables)["congested"])
        self.assertAlmostEqual(metric["total_delay_veh_h"], 1.661, places=3)


if __name__ == "__main__":
    unittest.main()
