"""
simulation/twin/feedback.py
---------------------------
The Nova 2 controller's real-time feedback port (TCP 30004), emulated by the
digital twin, plus the packet layout and a parser for the twin and its tests.

Why: on the real controller this port pushes one 1440-byte little-endian
packet every 8 ms with the actual joint angles and robot mode, read-only,
to any number of clients ("TCP_IP Remote Control Interface Guide V4.6.0",
chapter 3, Real-time Feedback). It is the only way to follow the arm in
real time (the agent's heartbeat says only mode + travel pose, every 5 s),
so a hardware-mode twin will read it. Emulating it here lets that reader,
and anything else built on the port (e.g. manipulator-agent's 3D twin),
be tested against the simulated cell before it is pointed at the robot.

The layout is the one the guide gives and that the project's two existing
readers already use (manipulator-agent dobot_feedback.py, digital-twin
branch, and dobot-nova2-vla-control nova2_vla/robot/feedback.py).

What the twin models in each packet, and what it does not:
  modelled      robot_mode, timestamp_ms, q_target, q_actual, qd_actual (deg/s,
                from the emulated project motion), enable/running/error/
                collision status, robot_type (101 = Nova 2)
  constant      speed_scaling = 1.0 (the dashboard's SpeedFactor is not emulated),
                drag_status = 0, current_command_id = 0 (no motion queue: the
                twin runs DobotStudio projects, not MovJ/MovL)
  NOT emulated  tool_vector_actual is all zeros: the twin has no kinematic model
                of the controller. Use the joint angles.
Fields not listed are zero.
"""

import logging
import socket
import socketserver
import struct
import threading
import time
from typing import Any, Callable, Dict, List, Optional

logger = logging.getLogger("twin.feedback")

PACKET_SIZE = 1440
PERIOD_S = 0.008                      # the controller sends every 8 ms
TEST_VALUE = 0x0123456789ABCDEF       # bytes 48-55 of every packet (memory layout check)
NOVA2_ROBOT_TYPE = 101

# name: (byte offset, struct format), little-endian, guide chapter 3
FIELDS = {
    "message_size": (0, "<H"),
    "robot_mode": (24, "<Q"),
    "timestamp_ms": (32, "<Q"),
    "test_value": (48, "<Q"),
    "speed_scaling": (64, "<d"),
    "q_target": (192, "<6d"),
    "q_actual": (432, "<6d"),
    "qd_actual": (480, "<6d"),
    "tool_vector_actual": (624, "<6d"),
    "enable_status": (1026, "<B"),
    "drag_status": (1027, "<B"),
    "running_status": (1028, "<B"),
    "error_status": (1029, "<B"),
    "robot_type": (1031, "<B"),
    "collision_state": (1038, "<B"),
    "current_command_id": (1112, "<Q"),
}
VECTORS = ("q_target", "q_actual", "qd_actual", "tool_vector_actual")
ENABLED_MODES = (5, 6, 7, 8, 10)      # ENABLE, BACKDRIVE, RUNNING, SINGLE_MOVE, PAUSE


class FeedbackError(ValueError):
    pass


def pack_feedback(**values) -> bytes:
    """One packet; fields not given are 0 (size, test value and robot type are set)."""
    buf = bytearray(PACKET_SIZE)
    values = {"message_size": PACKET_SIZE, "test_value": TEST_VALUE, "robot_type": NOVA2_ROBOT_TYPE, **values}
    for name, value in values.items():
        offset, fmt = FIELDS[name]
        if name in VECTORS:
            vec = [float(v) for v in value]
            if len(vec) != 6:
                raise ValueError(f"{name} needs 6 values, got {len(vec)}")
            struct.pack_into(fmt, buf, offset, *vec)
        else:
            struct.pack_into(fmt, buf, offset, value)
    return bytes(buf)


def parse_feedback(packet: bytes) -> Dict[str, Any]:
    """One 1440-byte packet -> dict of FIELDS (vectors as lists of float)."""
    if len(packet) != PACKET_SIZE:
        raise FeedbackError(f"packet is {len(packet)} bytes, expected {PACKET_SIZE}")
    out = {}
    for name, (offset, fmt) in FIELDS.items():
        values = struct.unpack_from(fmt, packet, offset)
        out[name] = list(values) if name in VECTORS else values[0]
    if out["test_value"] != TEST_VALUE:
        raise FeedbackError(f"test value {out['test_value']:#x}: not a feedback packet (out of step?)")
    if out["message_size"] != PACKET_SIZE:
        raise FeedbackError(f"message size {out['message_size']}, expected {PACKET_SIZE}")
    return out


def packet_from_arm(arm: Dict[str, Any], now: Optional[float] = None) -> bytes:
    """The packet the controller would send for the twin's arm state (World.arm)."""
    mode = int(arm.get("mode", 5))
    q = [float(j) for j in arm.get("joints") or [0.0] * 6]
    return pack_feedback(
        robot_mode=mode, timestamp_ms=int((time.time() if now is None else now) * 1000), speed_scaling=1.0,
        q_target=[float(j) for j in arm.get("q_target") or q], q_actual=q,
        qd_actual=[float(j) for j in arm.get("qd") or [0.0] * 6],
        enable_status=int(mode in ENABLED_MODES), running_status=int(mode == 7),
        error_status=int(mode in (9, 11)), collision_state=int(mode == 11))


class FeedbackServer:
    """Pushes packet_from_arm(snapshot()) every 8 ms to every connected client.

    snapshot() must return a COPY of the arm state taken under the world lock,
    so packing never holds the lock."""

    def __init__(self, snapshot: Callable[[], Dict[str, Any]], host: str = "0.0.0.0", port: int = 30004,
                 period_s: float = PERIOD_S):
        self._snapshot = snapshot
        self.period_s = period_s
        self._stop = threading.Event()
        self._lock = threading.Lock()
        self.clients: List[str] = []          # "ip:port" of connected readers
        self.sent = 0                         # packets sent, all clients
        srv = self

        class Handler(socketserver.BaseRequestHandler):
            def handle(self):
                peer = f"{self.client_address[0]}:{self.client_address[1]}"
                with srv._lock:
                    srv.clients.append(peer)
                logger.info("feedback client %s connected", peer)
                sock = self.request
                sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
                next_t = time.monotonic()
                try:
                    while not srv._stop.is_set():
                        sock.sendall(packet_from_arm(srv._snapshot()))
                        with srv._lock:
                            srv.sent += 1
                        next_t += srv.period_s
                        delay = next_t - time.monotonic()
                        if delay > 0:
                            time.sleep(delay)
                        else:
                            next_t = time.monotonic()       # fell behind: don't burst to catch up
                except OSError:
                    pass                                   # reader went away
                finally:
                    with srv._lock:
                        srv.clients.remove(peer)
                    logger.info("feedback client %s disconnected", peer)

        socketserver.ThreadingTCPServer.allow_reuse_address = True
        self.server = socketserver.ThreadingTCPServer((host, port), Handler)
        self.server.daemon_threads = True
        threading.Thread(target=self.server.serve_forever, kwargs={"poll_interval": 0.1}, daemon=True).start()
        logger.info("Nova 2 real-time feedback emulator on %s:%s (every %.0f ms)", host, self.port,
                    period_s * 1000)

    @property
    def port(self) -> int:
        return self.server.server_address[1]

    def stats(self) -> Dict[str, Any]:
        with self._lock:
            return {"port": self.port, "clients": list(self.clients), "sent": self.sent}

    def close(self):
        self._stop.set()
        self.server.shutdown()
        self.server.server_close()
