"""
simulation/twin/noise.py
------------------------
Seeded sim-to-real disturbances for the digital twin.

Why: the ideal twin arrives exactly on every station (error 0.000 m), runs
every arm project in exactly project_time_s and gets every camera result in
exactly camera_time_s. Real cells don't, and the code that copes with that
-- the ONIX driver's verified arrival (0.1 m / 5 deg), the arm's result
register, the Opta's result timeout, the scheduler's retries -- is only
exercised when the plant is a little wrong. Domain randomisation is the
usual sim-to-real remedy (e.g. the Robotic Sim2Real competition systems,
arXiv 2503.11012); here it is opt-in and reproducible.

Every knob is in twin_layout.json -> "noise" and defaults to 0, which keeps
the exact behaviour the tests and smoke run were written for (no random
number is drawn at all). Each subsystem has its OWN random stream derived
from the seed (TWIN_SEED / --seed), so the n-th AMR goal gets the same
disturbance for a given seed whatever the threads interleave.

  amr_stop_error_sd_m     sd of the arrival position error (m), x and y each
  amr_yaw_error_sd_deg    sd of the arrival heading error (deg)
  amr_speed_jitter        sd of a per-mission speed factor around 1
  arm_time_jitter         sd of a per-project duration factor around 1
  arm_grasp_fail_p        probability that a grasp check fails
  camera_time_sd_s        extra camera latency |N(0, sd)| (s) per result
  belt_speed_jitter       sd of a per-cycle belt speed factor around 1
"""

import math
import random
from typing import Any, Dict, Optional, Tuple

KNOBS = ("amr_stop_error_sd_m", "amr_yaw_error_sd_deg", "amr_speed_jitter", "arm_time_jitter",
         "arm_grasp_fail_p", "camera_time_sd_s", "belt_speed_jitter")
FACTOR_MIN, FACTOR_MAX = 0.5, 1.5     # speed / duration factors are clipped to this range


class Noise:
    def __init__(self, cfg: Optional[Dict[str, Any]] = None, seed: Optional[int] = None):
        self.configure(cfg, seed)

    def configure(self, cfg: Optional[Dict[str, Any]] = None, seed: Optional[int] = None):
        """(Re)set every knob and restart the random streams. In place, so the
        ONIX emulator and the world that share this object see the change."""
        cfg = cfg or {}
        unknown = [k for k in cfg if not k.startswith("_") and k not in KNOBS]
        if unknown:
            raise ValueError(f"unknown noise knob(s) {unknown}; known: {', '.join(KNOBS)}")
        values = {k: float(cfg.get(k, 0.0) or 0.0) for k in KNOBS}
        for k, v in values.items():
            if v < 0 or (k == "arm_grasp_fail_p" and v > 1):
                raise ValueError(f"noise knob {k} = {v} is out of range")
        self.cfg = values
        self.seed = seed
        self._rng = {name: random.Random(None if seed is None else f"{seed}-{name}")
                     for name in ("amr", "arm", "camera", "belt")}
        self.draws = {name: 0 for name in self._rng}     # how many disturbances were applied (shown in twin/state)

    @property
    def active(self) -> bool:
        return any(self.cfg.values())

    def view(self) -> Dict[str, Any]:
        return {"seed": self.seed, "knobs": {k: v for k, v in self.cfg.items() if v}, "draws": dict(self.draws)}

    def _factor(self, stream: str, sd: float) -> float:
        self.draws[stream] += 1
        return max(FACTOR_MIN, min(FACTOR_MAX, self._rng[stream].gauss(1.0, sd)))

    # ---- AMR ----------------------------------------------------------------------------
    def amr_goal(self, x: float, y: float, theta: float) -> Tuple[float, float, float, float]:
        """Where the base really stops for a goal, and the speed factor for this mission."""
        sd_xy, sd_yaw, jit = (self.cfg["amr_stop_error_sd_m"], self.cfg["amr_yaw_error_sd_deg"],
                              self.cfg["amr_speed_jitter"])
        if not (sd_xy or sd_yaw or jit):
            return x, y, theta, 1.0
        r = self._rng["amr"]
        self.draws["amr"] += 1
        dx, dy = (r.gauss(0.0, sd_xy), r.gauss(0.0, sd_xy)) if sd_xy else (0.0, 0.0)
        dth = math.radians(r.gauss(0.0, sd_yaw)) if sd_yaw else 0.0
        factor = max(FACTOR_MIN, min(FACTOR_MAX, r.gauss(1.0, jit))) if jit else 1.0
        return x + dx, y + dy, theta + dth, factor

    # ---- arm -------------------------------------------------------------------------------
    def arm_duration_factor(self) -> float:
        jit = self.cfg["arm_time_jitter"]
        return self._factor("arm", jit) if jit else 1.0

    def arm_grasp_fails(self) -> bool:
        p = self.cfg["arm_grasp_fail_p"]
        if not p:
            return False
        self.draws["arm"] += 1
        return self._rng["arm"].random() < p

    # ---- conveyor + camera --------------------------------------------------------------
    def camera_delay_s(self) -> float:
        sd = self.cfg["camera_time_sd_s"]
        if not sd:
            return 0.0
        self.draws["camera"] += 1
        return abs(self._rng["camera"].gauss(0.0, sd))

    def belt_speed_factor(self) -> float:
        jit = self.cfg["belt_speed_jitter"]
        return self._factor("belt", jit) if jit else 1.0
