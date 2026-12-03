"""Digital twin (simulation/twin): the plant model, the Opta state machine and
the Dobot emulator, driven by the REAL dobot driver. No broker needed."""
import json
import os
import threading
import time

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CFG = os.path.join(ROOT, "simulation", "config")

pytest.importorskip("websockets")


@pytest.fixture
def twin():
    from simulation.twin.dobot import DobotEmulator
    from simulation.twin.world import World, load_json
    from tools.onix_simulator import OnixSimulator

    layout = load_json(os.path.join(CFG, "twin_layout.json"))
    layout["arm"]["project_time_s"] = 0.4
    layout["conveyor"].update(speed_mps=2.0, start_delay_s=0.05, settle_s=0.05, camera_time_s=0.05)
    site = load_json(os.path.join(ROOT, "site.json"))
    arm_cfg = load_json(os.path.join(CFG, "agents", "robot_01_arm.json"))
    world = World(layout, os.path.join(CFG, "stations.json"), site, arm_cfg["driver"]["projects"], seed=1)
    onix = OnixSimulator(ports=(0, 0, 0), start=(0.6, 0.0, 3.1416))
    world.onix = onix
    dobot = DobotEmulator(world, host="127.0.0.1", port=0)
    published = []
    world.publish_result = lambda payload, _s: published.append(payload)
    stop = threading.Event()

    def physics():
        while not stop.wait(0.02):
            world.tick(0.02)
    threading.Thread(target=physics, daemon=True).start()
    yield world, onix, dobot, arm_cfg, published
    stop.set()
    dobot.close()
    onix.close()


def _teleport(world, onix, location):
    x, y, th = world.location_pose(location)
    with onix._lock:
        onix.x, onix.y, onix.theta, onix.goal = x, y, th, None


def _arm(dobot, arm_cfg):
    from drivers import create_driver
    cfg = {**arm_cfg["driver"], "host": "127.0.0.1", "port": dobot.port, "poll_interval_s": 0.05}
    return create_driver(cfg)


def _run(drv, action, zone):
    return drv.execute({"subtask_id": f"t-{action}-{zone}", "action": action, "zone": zone}, threading.Event())


def test_full_part_cycle_routes_by_true_quality(twin):
    world, onix, dobot, arm_cfg, published = twin
    world.camera["defect_rate"] = 1.0          # this part is bad
    drv = _arm(dobot, arm_cfg)
    _teleport(world, onix, "manufacturing_1")
    assert _run(drv, "pick", "manufacturing_1")["state"] == "done"
    assert world.arm["holding"] is not None and world.arm["holding"].defective

    _teleport(world, onix, "quality_station")
    assert _run(drv, "place", "quality_station")["state"] == "done"
    end = time.time() + 5
    while time.time() < end and world.opta["state"] != "AT_EXIT":
        time.sleep(0.02)
    assert world.opta["state"] == "AT_EXIT"
    assert published and published[0]["result"] == "NG" and published[0]["valid"] is True
    assert json.loads(json.dumps(published[0]))["raw"].endswith(";NG;")

    assert _run(drv, "pick", "quality_station")["state"] == "done"      # from the belt exit S3
    assert world.opta["state"] == "IDLE" or world.opta["state"] == "AT_EXIT"

    _teleport(world, onix, "waste_area")
    assert _run(drv, "place", "waste_area")["state"] == "done"
    assert world.stats["delivered"] == 1 and world.stats["correct"] == 1 and world.stats["misrouted"] == 0
    assert world.bins["waste_area"]["bad"] == 1


def test_arm_refuses_when_base_is_elsewhere_and_on_injected_grasp_failure(twin):
    world, onix, dobot, arm_cfg, _ = twin
    drv = _arm(dobot, arm_cfg)
    _teleport(world, onix, "rest_position")
    r = _run(drv, "pick", "manufacturing_1")
    assert r["state"] == "failed" and "register = 2" in r["error"]
    _teleport(world, onix, "manufacturing_1")
    world.arm["fail_next"] = True
    assert _run(drv, "pick", "manufacturing_1")["state"] == "failed"
    assert _run(drv, "pick", "manufacturing_1")["state"] == "done"       # the retry works
    assert drv.get_state()["ready"] is True                             # back in the travel pose


def test_opta_faults_without_camera_result(twin):
    world, onix, dobot, arm_cfg, published = twin
    world.cv["result_timeout_s"] = 0.3
    world.opta["camera_online"] = False
    drv = _arm(dobot, arm_cfg)
    _teleport(world, onix, "manufacturing_1")
    _run(drv, "pick", "manufacturing_1")
    _teleport(world, onix, "quality_station")
    _run(drv, "place", "quality_station")
    end = time.time() + 5
    while time.time() < end and world.opta["state"] != "FAULT":
        time.sleep(0.02)
    assert world.opta["state"] == "FAULT" and world.opta["fault"] == "RESULT_TIMEOUT"
    assert not published
    world.opta["camera_online"] = True
    world.opta_reset()
    assert world.opta["state"] == "IDLE"
