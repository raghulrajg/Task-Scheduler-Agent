"""
simulation/twin/onix.py
-----------------------
The twin's ONIX AMR: tools/onix_simulator.py (the same HTTP :3000 / WS :4000
/ WS :7000 API the real robot speaks, also used by the driver tests) plus
the twin's optional arrival disturbances.

Why a subclass instead of changing tools/onix_simulator.py: that simulator
is shared with the deployment tests and tools; the twin only needs to hook
the moment a goal arrives. With noise off (the default) this class behaves
exactly like OnixSimulator.

The disturbance is applied where it happens on a real robot: the base stops
a little off the commanded goal and reports the pose it really reached, so
the ONIX driver's verified-arrival check (position and heading tolerance)
sees a real error and passes or fails on it.
"""

import math
import time
from typing import Optional

from simulation.twin.noise import Noise
from tools.onix_simulator import OnixSimulator


class TwinOnix(OnixSimulator):
    def __init__(self, *args, noise: Optional[Noise] = None, **kwargs):
        self.noise = noise
        self._factor = 1.0
        self.last_goal = None            # commanded goal of the current/last mission
        self.last_goal_at = None         # when it arrived (links panel)
        self.last_offset = None          # (dx m, dy m, dyaw deg) the noise added to it
        self.ws_clients = {"control": 0, "status": 0}     # open WebSocket connections (links panel)
        # The ONIX driver opens a WebSocket per request and closes it, so between
        # requests 0 clients is normal: the time of the last connection shows use.
        self.ws_last = {"control": None, "status": None}
        super().__init__(*args, **kwargs)
        self.nominal_speed, self.nominal_turn = self.speed, self.turn_speed

    # who is connected: counted around the simulator's own handlers, which stay unchanged
    async def _control_handler(self, ws):
        self.ws_clients["control"] += 1
        self.ws_last["control"] = time.time()
        try:
            await super()._control_handler(ws)
        finally:
            self.ws_clients["control"] -= 1
            self.ws_last["control"] = time.time()

    async def _status_handler(self, ws):
        self.ws_clients["status"] += 1
        self.ws_last["status"] = time.time()
        try:
            await super()._status_handler(ws)
        finally:
            self.ws_clients["status"] -= 1
            self.ws_last["status"] = time.time()

    def set_nominal_speed(self, speed: float, turn_speed: float):
        """Plant speed changed (twin speed factor): keep this mission's jitter on top."""
        with self._lock:
            self.nominal_speed, self.nominal_turn = float(speed), float(turn_speed)
            self.speed, self.turn_speed = self.nominal_speed * self._factor, self.nominal_turn * self._factor

    def set_goal(self, x, y, theta):
        x, y, theta = float(x), float(y), float(theta)
        self.last_goal_at = time.time()
        if self.noise is None or not self.noise.active:
            self.last_goal, self.last_offset = (x, y, theta), None
            return super().set_goal(x, y, theta)
        rx, ry, rth, factor = self.noise.amr_goal(x, y, theta)
        with self._lock:
            self._factor = factor
            self.speed, self.turn_speed = self.nominal_speed * factor, self.nominal_turn * factor
            self.last_goal = (x, y, theta)
            self.last_offset = (round(rx - x, 4), round(ry - y, 4), round(math.degrees(rth - theta), 2))
        return super().set_goal(rx, ry, rth)
