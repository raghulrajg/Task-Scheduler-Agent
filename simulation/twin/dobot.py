"""
simulation/twin/dobot.py
------------------------
Emulated Dobot Nova 2 controller: the TCP dashboard port (29999) that
drivers/dobot.py talks to, with the reply format of the Dobot TCP/IP Remote
Control Interface ("ErrorID,{values},Cmd(args);"). The real-time feedback
port (30004) is in feedback.py; it reports the joints and joint speeds this
module animates.

RunScript("<project>") runs one of the DobotStudio Pro projects named in the
arm's agent config. The emulator knows from that same projects map what each
project does (pick/place at which location), animates the joints, and at the
grasp moment moves the part in the twin world. Like a correctly written real
project it writes SetOutputInt(0, 1) on success and SetOutputInt(0, 2) when
the grasp check fails (base out of reach, empty gripper, no part at S3...),
and ends in the travel pose.
"""

import logging
import re
import socketserver
import threading
import time
from typing import List

from simulation.twin.world import World

logger = logging.getLogger("twin.dobot")

MODE_NAMES = {3: "POWEROFF", 4: "DISABLED", 5: "ENABLE", 7: "RUNNING", 9: "ERROR", 10: "PAUSE", 11: "COLLISION"}
_CMD = re.compile(r"^(\w+)\((.*)\)$")


def _lerp(a: List[float], b: List[float], t: float) -> List[float]:
    t = max(0.0, min(1.0, t))
    return [x + (y - x) * t for x, y in zip(a, b)]


class DobotEmulator:
    def __init__(self, world: World, host: str = "0.0.0.0", port: int = 29999):
        self.world = world
        self._job = None          # running project thread
        self._abort = threading.Event()
        self.clients: List[str] = []         # connected dashboard clients (links panel)
        self.last_command = None             # (time, command name)
        emu = self

        class Handler(socketserver.StreamRequestHandler):
            def handle(self):
                peer = "%s:%s" % self.client_address[:2]
                emu.clients.append(peer)
                try:
                    for raw in self.rfile:
                        line = raw.decode("utf-8", "replace").strip()
                        if line:
                            emu.last_command = (time.time(), line.split("(")[0])
                            try:
                                reply = emu.respond(line)
                            except Exception:      # never kill the connection on a bad command
                                logger.exception("dobot emulator error on %r", line)
                                reply = f"-1,{{}},{line};"
                            self.wfile.write((reply + "\n").encode())
                finally:
                    emu.clients.remove(peer)

        socketserver.ThreadingTCPServer.allow_reuse_address = True
        self.server = socketserver.ThreadingTCPServer((host, port), Handler)
        self.server.daemon_threads = True
        threading.Thread(target=self.server.serve_forever, kwargs={"poll_interval": 0.1}, daemon=True).start()
        logger.info("Dobot Nova 2 emulator on %s:%s", host, self.server.server_address[1])

    @property
    def port(self) -> int:
        return self.server.server_address[1]

    def close(self):
        self._abort.set()
        self.server.shutdown()
        self.server.server_close()

    # ---- protocol ------------------------------------------------------------------------
    def respond(self, cmd: str) -> str:
        m = _CMD.match(cmd)
        if not m:
            return f"-10000,{{}},{cmd};"
        name, args = m.group(1).lower(), m.group(2)
        arm = self.world.arm

        def ok(values=""):
            return f"0,{{{values}}},{cmd};"

        def err(code=-1):
            return f"{code},{{}},{cmd};"

        with self.world.lock:
            if name == "robotmode":
                return ok(arm["mode"])
            if name == "getangle":
                return ok(",".join(f"{j:.4f}" for j in arm["joints"]))
            if name == "geterrorid":
                return ok("[" + ",".join(f"[{a}]" for a in arm["alarms"]) + "]" if arm["alarms"] else "[]")
            if name == "requestcontrol":
                return ok()
            if name == "enablerobot":
                if arm["mode"] in (3, 4):
                    arm["mode"] = 5
                return ok()
            if name == "disablerobot":
                if arm["mode"] != 7:
                    arm["mode"] = 4
                return ok()
            if name == "clearerror":
                arm["alarms"] = []
                if arm["mode"] in (9, 11):
                    arm["mode"] = 5
                    self.world.event("arm", "alarms cleared")
                return ok()
            if name in ("stop", "stopscript"):
                self._abort.set()
                return ok()
            if name in ("setoutputint", "getoutputint"):
                parts = [p.strip() for p in args.split(",")]
                if name == "setoutputint":
                    arm["register"][int(parts[0])] = int(parts[1])
                    return ok()
                return ok(arm["register"].get(int(parts[0]), 0))
            if name == "runscript":
                project = args.strip().strip('"')
                if project not in self.world.projects:
                    return err(-1)
                if arm["mode"] != 5:
                    return err(-1)
                arm["mode"] = 7
                self._abort.clear()
                self._job = threading.Thread(target=self._run_project, args=(project,), daemon=True)
                self._job.start()
                return ok()
        return err(-10000)

    # ---- one project run -------------------------------------------------------------------
    def _run_project(self, project: str):
        w = self.world
        action, location = w.projects[project]
        cfg = w.layout["arm"]
        travel = w.travel_joints
        work = [float(j) for j in cfg.get("work_joints", {}).get(action, travel)]
        total = float(cfg.get("project_time_s", 6.0)) * w.noise.arm_duration_factor()   # 1.0 unless arm_time_jitter
        with w.lock:
            w.arm.update(project=project, action=action, location=location, phase="approach", progress=0.0)
            w.event("arm", f"RunScript {project} ({action} at {location})")

        def move(frm, to, seconds) -> bool:
            t0 = time.time()
            while True:
                if self._abort.is_set():
                    return _halt()
                with w.lock:
                    if w.arm["mode"] in (9, 11):         # alarm injected mid-motion: controller halts
                        return _halt()
                    t = (time.time() - t0) * w.speed / max(0.01, seconds)
                    w.arm["joints"] = _lerp(frm, to, t)
                    w.arm["progress"] = min(1.0, t)
                    w.arm["q_target"] = list(to)
                    # constant joint speed along the segment (deg/s), as the real-time feedback reports it
                    w.arm["qd"] = ([0.0] * 6 if t >= 1.0
                                   else [(b - a) * w.speed / max(0.01, seconds) for a, b in zip(frm, to)])
                if t >= 1.0:
                    return True
                time.sleep(0.05)

        def _halt() -> bool:
            with w.lock:
                w.arm["qd"], w.arm["q_target"] = [0.0] * 6, None
            return False

        result = 1
        if not move(travel, work, total * 0.4):
            return self._aborted()
        # a pick from the belt exit waits for the part at S3 (the project waits on the S3 input)
        if action == "pick" and w.is_conveyor_location(location):
            with w.lock:
                w.arm["phase"] = "waiting for part at S3"
            end = time.time() + float(cfg.get("exit_wait_s", 20.0))
            while time.time() < end and not w.exit_part_ready():
                if self._abort.is_set():
                    return self._aborted()
                time.sleep(0.1)
        with w.lock:
            w.arm["phase"] = "grasp" if action == "pick" else "release"
        why = w.arm_grasp(action, location)
        if why:
            result = 2
            with w.lock:
                w.event("arm", f"{project}: grasp check FAILED: {why}", level="warn")
        time.sleep(0.3 / max(0.1, w.speed))
        with w.lock:
            w.arm["phase"] = "retract"
        if not move(list(w.arm["joints"]), travel, total * 0.4):
            return self._aborted()
        with w.lock:
            w.arm["joints"] = list(travel)
            w.arm["qd"], w.arm["q_target"] = [0.0] * 6, None
            w.arm["register"][0] = result
            w.arm.update(mode=5, project=None, action=None, location=None, phase=None, progress=0.0)
            w.event("arm", f"{project} finished, result register = {result}")

    def _aborted(self):
        w = self.world
        with w.lock:
            stopped = self._abort.is_set()
            if w.arm["mode"] == 7:
                w.arm["mode"] = 5
            w.arm.update(project=None, action=None, location=None, phase=None, progress=0.0)
            w.event("arm", "project stopped" + (" (Stop())" if stopped else " by an alarm"), level="warn")
