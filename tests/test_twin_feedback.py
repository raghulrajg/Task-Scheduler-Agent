"""The twin's Nova 2 real-time feedback port (simulation/twin/feedback.py):
packet layout per the Dobot TCP/IP guide V4.6.0 ch. 3, the 8 ms stream, and
joints/mode that follow the emulated projects run by the REAL dobot driver."""
import os
import socket
import struct
import threading
import time

import pytest

from simulation.twin.feedback import (FIELDS, NOVA2_ROBOT_TYPE, PACKET_SIZE, TEST_VALUE, FeedbackError,
                                      FeedbackServer, pack_feedback, packet_from_arm, parse_feedback)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CFG = os.path.join(ROOT, "simulation", "config")


def test_layout_matches_the_guide_offsets():
    # the offsets the project's other readers use (manipulator-agent, dobot-nova2-vla-control)
    assert PACKET_SIZE == 1440 and TEST_VALUE == 0x0123456789ABCDEF
    assert {k: v[0] for k, v in FIELDS.items() if k in ("robot_mode", "timestamp_ms", "test_value", "q_target",
                                                         "q_actual", "qd_actual", "tool_vector_actual")} == {
        "robot_mode": 24, "timestamp_ms": 32, "test_value": 48, "q_target": 192, "q_actual": 432,
        "qd_actual": 480, "tool_vector_actual": 624}
    raw = pack_feedback(robot_mode=7, q_actual=[1, 2, 3, 4, 5, 6])
    assert len(raw) == PACKET_SIZE
    assert struct.unpack_from("<H", raw, 0)[0] == PACKET_SIZE
    assert struct.unpack_from("<Q", raw, 48)[0] == TEST_VALUE
    assert struct.unpack_from("<6d", raw, 432) == (1, 2, 3, 4, 5, 6)


def test_roundtrip_and_rejects_garbage():
    p = parse_feedback(pack_feedback(robot_mode=5, q_actual=[0, -30, 120, 0, 90, 0], timestamp_ms=123))
    assert p["robot_mode"] == 5 and p["q_actual"] == [0, -30, 120, 0, 90, 0] and p["timestamp_ms"] == 123
    assert p["robot_type"] == NOVA2_ROBOT_TYPE
    with pytest.raises(FeedbackError):
        parse_feedback(b"\0" * 100)
    with pytest.raises(FeedbackError):
        parse_feedback(b"\0" * PACKET_SIZE)                       # no test value
    with pytest.raises(ValueError):
        pack_feedback(q_actual=[1, 2, 3])


@pytest.mark.parametrize("mode,enable,running,error,collision", [
    (4, 0, 0, 0, 0), (5, 1, 0, 0, 0), (7, 1, 1, 0, 0), (9, 0, 0, 1, 0), (11, 0, 0, 1, 1)])
def test_status_bytes_follow_the_mode(mode, enable, running, error, collision):
    p = parse_feedback(packet_from_arm({"mode": mode, "joints": [0] * 6}))
    assert (p["robot_mode"], p["enable_status"], p["running_status"], p["error_status"],
            p["collision_state"]) == (mode, enable, running, error, collision)
    assert p["tool_vector_actual"] == [0.0] * 6                   # documented as not emulated
    assert p["speed_scaling"] == 1.0 and p["drag_status"] == 0


def _read_packets(port, n, timeout=3.0):
    out, buf = [], b""
    with socket.create_connection(("127.0.0.1", port), timeout) as s:
        s.settimeout(timeout)
        while len(out) < n:
            chunk = s.recv(65536)
            assert chunk, "server closed"
            buf += chunk
            while len(buf) >= PACKET_SIZE:
                out.append((time.monotonic(), parse_feedback(buf[:PACKET_SIZE])))
                buf = buf[PACKET_SIZE:]
    return out


def test_server_streams_every_8_ms_to_several_readers():
    state = {"mode": 5, "joints": [1, 2, 3, 4, 5, 6], "qd": [0] * 6, "q_target": None}
    srv = FeedbackServer(lambda: dict(state), host="127.0.0.1", port=0)
    try:
        results = {}

        def reader(i):
            results[i] = _read_packets(srv.port, 60)
        ts = [threading.Thread(target=reader, args=(i,)) for i in range(2)]
        [t.start() for t in ts]
        [t.join(10) for t in ts]
        for pkts in results.values():
            assert len(pkts) == 60 and pkts[-1][1]["q_actual"] == [1, 2, 3, 4, 5, 6]
            rate = (len(pkts) - 1) / (pkts[-1][0] - pkts[0][0])
            assert 60 < rate < 200, rate                          # nominally 125 Hz
        time.sleep(0.2)
        assert srv.stats()["clients"] == []                       # disconnects are noticed
    finally:
        srv.close()


def test_feedback_follows_a_project_run_by_the_real_driver():
    pytest.importorskip("websockets")
    from drivers import create_driver
    from simulation.twin.dobot import DobotEmulator
    from simulation.twin.onix import TwinOnix
    from simulation.twin.world import World, load_json

    layout = load_json(os.path.join(CFG, "twin_layout.json"))
    layout["arm"]["project_time_s"] = 1.0
    arm_cfg = load_json(os.path.join(CFG, "agents", "robot_01_arm.json"))
    world = World(layout, os.path.join(CFG, "stations.json"), load_json(os.path.join(ROOT, "site.json")),
                  arm_cfg["driver"]["projects"], seed=1)
    onix = TwinOnix(ports=(0, 0, 0), noise=world.noise)
    world.onix = onix
    x, y, th = world.location_pose("manufacturing_1")
    with onix._lock:
        onix.x, onix.y, onix.theta = x, y, th
    dobot = DobotEmulator(world, host="127.0.0.1", port=0)
    srv = FeedbackServer(world.arm_feedback_state, host="127.0.0.1", port=0)
    seen = []
    stop = threading.Event()

    def watch():
        with socket.create_connection(("127.0.0.1", srv.port), 3) as s:
            buf = b""
            while not stop.is_set():
                buf += s.recv(65536)
                while len(buf) >= PACKET_SIZE:
                    seen.append(parse_feedback(buf[:PACKET_SIZE]))
                    buf = buf[PACKET_SIZE:]
    t = threading.Thread(target=watch, daemon=True)
    t.start()
    try:
        drv = create_driver({**arm_cfg["driver"], "host": "127.0.0.1", "port": dobot.port, "poll_interval_s": 0.05})
        res = drv.execute({"subtask_id": "t1", "action": "pick", "zone": "manufacturing_1"}, threading.Event())
        assert res["state"] == "done", res
        time.sleep(0.1)
    finally:
        stop.set()
        t.join(2)
        srv.close()
        dobot.close()
        onix.close()
    modes = [p["robot_mode"] for p in seen]
    assert 7 in modes and modes[-1] == 5                         # RUNNING during the project, ENABLE after
    assert any(max(abs(v) for v in p["qd_actual"]) > 1.0 for p in seen if p["robot_mode"] == 7)
    work = [float(j) for j in layout["arm"]["work_joints"]["pick"]]
    closest = min(seen, key=lambda p: sum(abs(a - b) for a, b in zip(p["q_actual"], work)))
    assert sum(abs(a - b) for a, b in zip(closest["q_actual"], work)) < 5.0   # reached the work pose
    assert seen[-1]["q_actual"] == [float(j) for j in layout["arm"]["travel_joints"]]
    assert seen[-1]["qd_actual"] == [0.0] * 6
