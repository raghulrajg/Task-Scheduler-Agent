"""What the digital twin keeps across its own restart (simulation/twin/persist.py):
counters, bins, stock, AMR/arm pose and numbering; in-flight parts are counted
lost, never resurrected; a bad file is set aside, never half-applied."""
import json
import os
import signal
import socket
import subprocess
import sys
import threading

import pytest

from mqtt_fixtures import Broker, broker, wait_for  # noqa: F401

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CFG = os.path.join(ROOT, "simulation", "config")

pytest.importorskip("websockets")


def _world():
    from simulation.twin.onix import TwinOnix
    from simulation.twin.world import World, load_json
    layout = load_json(os.path.join(CFG, "twin_layout.json"))
    arm_cfg = load_json(os.path.join(CFG, "agents", "robot_01_arm.json"))
    world = World(layout, os.path.join(CFG, "stations.json"), load_json(os.path.join(ROOT, "site.json")),
                  arm_cfg["driver"]["projects"], seed=3)
    world.onix = TwinOnix(ports=(0, 0, 0), noise=world.noise)
    return world


@pytest.fixture
def worlds():
    made = []

    def make():
        made.append(_world())
        return made[-1]
    yield make
    for w in made:
        w.onix.close()


def _deliver(world, defective, bin_name):
    """Book-keep one finished part the way arm_grasp does (no robots needed)."""
    from simulation.twin.world import Part
    world.part_seq += 1
    p = Part("PART", defective, pid=f"P{world.part_seq:04d}")
    world.parts.append(p)
    world.stats["picked"] += 1
    world.arm["holding"] = p
    with world.lock:
        sim = world.onix
        loc = bin_name
        x, y, th = world.location_pose(loc)
        with sim._lock:
            sim.x, sim.y, sim.theta = x, y, th
        assert world.arm_grasp("place", loc) is None


def test_roundtrip_keeps_counters_pose_and_numbering(worlds, tmp_path):
    from simulation.twin import persist
    a = worlds()
    bins = list(a.bins)
    good_bin = next(n for n, b in a.bins.items() if b["kind"] != "bad")
    bad_bin = next(n for n, b in a.bins.items() if b["kind"] == "bad")
    _deliver(a, False, good_bin)
    _deliver(a, True, bad_bin)
    _deliver(a, True, good_bin)                     # a misroute
    a.opta["cycle"] = 17
    a.arm["joints"] = [10.0, -20.0, 100.0, 5.0, 85.0, 30.0]
    with a.onix._lock:
        a.onix.x, a.onix.y, a.onix.theta, a.onix.battery = 1.25, -0.5, 0.75, 42.5
    stocked = next((n for n, s in a.sources.items() if s["stock"] is not None), None)
    if stocked:
        a.sources[stocked]["stock"] = 7
    path = str(tmp_path / "twin_state.json")
    persist.save(path, persist.dump(a))
    assert not os.path.exists(path + ".tmp")

    b = worlds()
    p = persist.Persister(b, path)
    assert p.restore() is True
    assert {k: b.stats[k] for k in ("picked", "delivered", "correct", "misrouted")} == {
        "picked": 3, "delivered": 3, "correct": 2, "misrouted": 1}
    assert len(b.stats["cycle_times"]) == 3
    assert {n: b.bins[n]["count"] for n in bins} == {n: a.bins[n]["count"] for n in bins}
    assert b.bins[good_bin]["bad"] == 1                 # the misrouted part is still in the wrong bin
    assert b.opta["cycle"] == 17 and b.part_seq == 3
    assert b.arm["joints"] == [10.0, -20.0, 100.0, 5.0, 85.0, 30.0]
    with b.onix._lock:
        assert (b.onix.x, b.onix.y, b.onix.theta, b.onix.battery) == (1.25, -0.5, 0.75, 42.5)
    if stocked:
        assert b.sources[stocked]["stock"] == 7
    # numbering continues: the next part is P0004, the next camera cycle 18
    _deliver(b, False, good_bin)
    assert b.parts[-1].id == "P0004"
    assert any(e["kind"] == "persist" and "restored 3 delivered" in e["text"] for e in b.events)


def test_parts_in_flight_are_counted_lost_not_resurrected(worlds, tmp_path):
    from simulation.twin import persist
    from simulation.twin.world import Part
    a = worlds()
    on_belt, in_gripper = Part("PART", True, pid="P0001"), Part("PART", False, pid="P0002")
    on_belt.where, on_belt.s = "belt", 0.4
    a.parts += [on_belt, in_gripper]
    a.arm["holding"] = in_gripper
    a.part_seq, a.stats["picked"] = 2, 2
    path = str(tmp_path / "s.json")
    persist.save(path, persist.dump(a))

    b = worlds()
    persist.Persister(b, path).restore()
    assert b.stats["lost_on_restart"] == 2 and b.stats["picked"] == 2
    assert b.parts == [] and b.arm["holding"] is None and b.opta["state"] == "IDLE"
    assert not any(b.sensors().values())
    lost = [e for e in b.events if "lost_on_restart" in e["text"]]
    assert len(lost) == 2 and all(e.get("level") == "warn" for e in lost)
    # the step that was handling the part fails visibly, at the right place too
    first_bin = next(iter(b.bins))
    x, y, th = b.location_pose(first_bin)
    with b.onix._lock:
        b.onix.x, b.onix.y, b.onix.theta = x, y, th
    assert b.arm_grasp("place", first_bin) == "gripper is empty"


@pytest.mark.parametrize("content", [
    "{not json",
    json.dumps({"version": 999}),
    json.dumps([1, 2]),
    json.dumps({"version": 1, "stats": {"delivered": 5}, "arm": {"joints": [1, 2, 3]}}),       # bad joints
    json.dumps({"version": 1, "stats": {"delivered": -1}}),
    json.dumps({"version": 1, "amr": {"x": "nan", "y": 0, "theta": 0, "battery": 50}}),
])
def test_unusable_file_is_set_aside_and_nothing_applied(worlds, tmp_path, content):
    from simulation.twin import persist
    path = tmp_path / "s.json"
    path.write_text(content, encoding="utf-8")
    w = worlds()
    with w.onix._lock:
        pose = (w.onix.x, w.onix.y, w.onix.theta, w.onix.battery)
    assert persist.Persister(w, str(path)).restore() is False
    assert w.stats["delivered"] == 0 and w.arm["joints"] == w.travel_joints
    with w.onix._lock:
        assert (w.onix.x, w.onix.y, w.onix.theta, w.onix.battery) == pose
    assert not path.exists()
    aside = [f for f in os.listdir(tmp_path) if f.startswith("s.json.bad-")]
    assert len(aside) == 1 and (tmp_path / aside[0]).read_text(encoding="utf-8") == content
    assert any(e.get("level") == "warn" and "unusable" in e["text"] for e in w.events)


def test_missing_file_is_a_fresh_start(worlds, tmp_path):
    from simulation.twin import persist
    w = worlds()
    assert persist.Persister(w, str(tmp_path / "none.json")).restore() is False
    assert any("starting fresh" in e["text"] for e in w.events)


def test_layout_changes_are_tolerated(worlds, tmp_path):
    from simulation.twin import persist
    a = worlds()
    data = persist.dump(a)
    data["bins"]["bin_that_was_removed"] = {"count": 4, "good": 4, "bad": 0}
    first = next(iter(a.bins))
    del data["bins"][first]                          # a bin added to the layout since the save
    path = str(tmp_path / "s.json")
    persist.save(path, data)
    b = worlds()
    assert persist.Persister(b, path).restore() is True
    assert b.bins[first]["count"] == 0 and "bin_that_was_removed" not in b.bins
    assert any("bin_that_was_removed" in e["text"] and e.get("level") == "warn" for e in b.events)


def test_saves_only_when_changed_and_not_too_often(worlds, tmp_path):
    from simulation.twin import persist
    w = worlds()
    path = tmp_path / "s.json"
    p = persist.Persister(w, str(path), period_s=5.0)
    assert p.save_now() is True and p.save_now() is False         # unchanged: no write
    saved = json.loads(path.read_text(encoding="utf-8"))
    assert saved["version"] == persist.TWIN_STATE_VERSION and "saved_at" in saved
    w.stats["picked"] += 1
    assert p.maybe_save(now=1000.0) is True
    w.stats["picked"] += 1
    assert p.maybe_save(now=1003.0) is False                       # within the period
    assert p.maybe_save(now=1005.5) is True
    assert json.loads(path.read_text(encoding="utf-8"))["stats"]["picked"] == 2
    assert p.saves == 3 and not (tmp_path / "s.json.tmp").exists()


def test_a_stale_temp_file_never_wins(worlds, tmp_path):
    """A kill between write and rename leaves s.json.tmp: the real file is still the last good one."""
    from simulation.twin import persist
    a = worlds()
    a.stats["delivered"] = a.stats["correct"] = 2
    path = tmp_path / "s.json"
    persist.save(str(path), persist.dump(a))
    (tmp_path / "s.json.tmp").write_text('{"version": 1, "stats": {"delivered": 99', encoding="utf-8")
    b = worlds()
    assert persist.Persister(b, str(path)).restore() is True and b.stats["delivered"] == 2


# ------------------------------------------------------------------ the engine process: SIGTERM saves, start restores
def _free_ports(n):
    socks = [socket.socket() for _ in range(n)]
    for s in socks:
        s.bind(("127.0.0.1", 0))
    ports = [s.getsockname()[1] for s in socks]
    for s in socks:
        s.close()
    return ports


def _start_engine(broker, state_path):
    onix_a, onix_b, onix_c, dobot = _free_ports(4)
    env = dict(broker.env(), RUN_MODE="test", MQTT_TOPIC_PREFIX=broker.prefix, TWIN_STATE_PATH=state_path,
               TWIN_STATE_SAVE_S="0.5", TWIN_FEEDBACK_PORT="-1", PYTHONUNBUFFERED="1")
    proc = subprocess.Popen([sys.executable, "-m", "simulation.twin.engine", "--host", "127.0.0.1",
                             "--onix-ports", str(onix_a), str(onix_b), str(onix_c), "--dobot-port", str(dobot)],
                            cwd=ROOT, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)

    def up():
        try:
            socket.create_connection(("127.0.0.1", dobot), 0.5).close()
            return True
        except OSError:
            return proc.poll() is not None
    assert wait_for(up, timeout=20), "twin did not open its Dobot port"
    assert proc.poll() is None, proc.stdout.read()
    return proc


def _latest_state(broker, timeout=10.0):
    import config
    from mqtt_common import make_client
    got, ev = {}, threading.Event()
    c = make_client(f"pytest_twin_{os.getpid()}", clean_session=True)
    c.on_message = lambda _c, _u, m: (got.update(json.loads(m.payload)), ev.set())
    c.connect(broker.host, broker.port)
    c.subscribe(config.topic("twin/state"))
    c.loop_start()
    try:
        assert ev.wait(timeout), "no twin/state"
        return got
    finally:
        c.loop_stop()
        c.disconnect()


def _control(broker, cmd):
    import config
    from mqtt_common import make_client
    c = make_client(f"pytest_ctl_{os.getpid()}", clean_session=True)
    c.connect(broker.host, broker.port)
    c.loop_start()
    c.publish(config.topic("twin/control"), json.dumps(cmd), qos=1).wait_for_publish(5)
    c.loop_stop()
    c.disconnect()


def test_engine_saves_on_sigterm_and_restores_on_start(broker, tmp_path):
    state = str(tmp_path / "twin_state.json")
    proc = _start_engine(broker, state)
    try:
        assert wait_for(lambda: _latest_state(broker).get("amr") is not None, timeout=10)
        _control(broker, {"cmd": "amr_teleport", "x": 1.5, "y": -0.25, "theta": 0.5})
        _control(broker, {"cmd": "amr_battery", "value": 37})
        assert wait_for(lambda: abs((_latest_state(broker)["amr"]["battery"] or 0) - 37) < 0.5, timeout=10)
    finally:
        proc.send_signal(signal.SIGTERM)
        out, _ = proc.communicate(timeout=20)
    assert proc.returncode == 0, out
    assert "twin state saved" in out or os.path.exists(state), out
    saved = json.load(open(state, encoding="utf-8"))
    assert (round(saved["amr"]["x"], 3), round(saved["amr"]["y"], 3)) == (1.5, -0.25)
    assert abs(saved["amr"]["battery"] - 37) < 0.5

    proc = _start_engine(broker, state)
    try:
        snap = _latest_state(broker)
        assert (round(snap["amr"]["x"], 2), round(snap["amr"]["y"], 2)) == (1.5, -0.25)
        assert abs(snap["amr"]["battery"] - 37) < 0.5
    finally:
        proc.send_signal(signal.SIGTERM)
        out, _ = proc.communicate(timeout=20)
    assert "restored 0 delivered parts" in out, out
