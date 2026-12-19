"""Seeded sim-to-real disturbances of the digital twin (simulation/twin/noise.py,
onix.py): off by default and exactly reproducible when on. The AMR part runs
the REAL ONIX driver against the twin's ONIX, so the verified-arrival check
sees the disturbance as it would see a real robot's positioning error."""
import math
import threading

import pytest

import stations as st
from drivers import create_driver
from simulation.twin.noise import KNOBS, Noise

pytest.importorskip("websockets")

TARGET = {"x": 1.0, "y": 0.5, "theta": math.radians(90)}


def test_default_noise_is_off_and_draws_nothing():
    n = Noise()
    assert not n.active
    assert n.amr_goal(1.0, 2.0, 0.5) == (1.0, 2.0, 0.5, 1.0)
    assert n.arm_duration_factor() == 1.0 and not n.arm_grasp_fails()
    assert n.camera_delay_s() == 0.0 and n.belt_speed_factor() == 1.0
    assert sum(n.draws.values()) == 0
    assert set(Noise({k: 0 for k in KNOBS}).cfg) == set(KNOBS)


def test_same_seed_same_disturbances_per_subsystem():
    cfg = {"amr_stop_error_sd_m": 0.05, "amr_yaw_error_sd_deg": 2.0, "arm_time_jitter": 0.2,
           "arm_grasp_fail_p": 0.5, "camera_time_sd_s": 0.3, "belt_speed_jitter": 0.1, "amr_speed_jitter": 0.1}
    a, b, c = Noise(cfg, seed=7), Noise(cfg, seed=7), Noise(cfg, seed=8)
    seq_a = [a.amr_goal(0, 0, 0) for _ in range(5)]
    # interleaving other subsystems must not shift the AMR stream
    seq_b = []
    for _ in range(5):
        b.camera_delay_s()
        b.arm_grasp_fails()
        seq_b.append(b.amr_goal(0, 0, 0))
    assert seq_a == seq_b
    assert seq_a != [c.amr_goal(0, 0, 0) for _ in range(5)]
    for x, y, th, f in seq_a:
        assert 0.5 <= f <= 1.5 and (x, y) != (0, 0)


def test_factors_are_clipped_and_knobs_validated():
    n = Noise({"arm_time_jitter": 50.0}, seed=1)
    assert all(0.5 <= n.arm_duration_factor() <= 1.5 for _ in range(200))
    with pytest.raises(ValueError):
        Noise({"amr_stop_eror_sd_m": 0.1})                 # typo: refused, not silently ignored
    with pytest.raises(ValueError):
        Noise({"arm_grasp_fail_p": 1.5})
    with pytest.raises(ValueError):
        Noise({"camera_time_sd_s": -1})


def test_configure_in_place_reaches_every_holder():
    n = Noise()
    holder = {"noise": n}
    n.configure({"arm_grasp_fail_p": 1.0}, seed=3)
    assert holder["noise"].active and holder["noise"].arm_grasp_fails()
    n.configure({})
    assert not holder["noise"].active


# ---- the AMR: real ONIX driver against the twin's ONIX ----------------------------------------
@pytest.fixture
def stations_file(tmp_path):
    d = st.empty()
    d["stations"]["LM1"] = {"class": "LocationMark", **TARGET}
    d["locations"]["manufacturing_1"] = {"station": "LM1", **TARGET}
    path = str(tmp_path / "stations.json")
    st.save(path, d)
    return path


def _sim(noise):
    from simulation.twin.onix import TwinOnix
    return TwinOnix(map_body={"header": {"mapName": "t"}, "advancedPointList": []},
                    speed=3.0, turn_speed=4.0, status_hz=20, noise=noise)


def _nav(sim, path):
    drv = create_driver({"type": "onix", "host": "127.0.0.1", "ports": sim.ports, "stations_file": path,
                         "settle_s": 0.2, "start_timeout_s": 1.0, "stall_timeout_s": 1.0,
                         "mission_timeout_s": 10, "error_grace_s": 0.3})
    return drv.execute({"subtask_id": "s1", "action": "navigate", "zone": "manufacturing_1"}, threading.Event())


def test_twin_onix_without_noise_arrives_exactly(stations_file):
    sim = _sim(Noise())
    try:
        res = _nav(sim, stations_file)
        assert res["state"] == "done" and res["result"]["error_m"] < 0.01
        assert sim.last_offset is None
    finally:
        sim.close()


def test_small_arrival_noise_is_seen_but_within_tolerance(stations_file):
    sim = _sim(Noise({"amr_stop_error_sd_m": 0.02, "amr_yaw_error_sd_deg": 0.5}, seed=11))
    try:
        res = _nav(sim, stations_file)
        assert res["state"] == "done", res
        dx, dy, dyaw = sim.last_offset
        assert res["result"]["error_m"] == pytest.approx(math.hypot(dx, dy), abs=0.01)
        assert 0.0 < res["result"]["error_m"] < 0.1
    finally:
        sim.close()


def test_large_arrival_noise_fails_verified_arrival(stations_file):
    sim = _sim(Noise({"amr_stop_error_sd_m": 0.5}, seed=2))      # ~0.7 m typical miss: well over 0.1 m
    try:
        res = _nav(sim, stations_file)
        assert res["state"] == "failed"
        assert math.hypot(*sim.last_offset[:2]) > 0.1
    finally:
        sim.close()


def test_speed_jitter_survives_a_plant_speed_change():
    sim = _sim(Noise({"amr_speed_jitter": 0.3}, seed=5))
    try:
        sim.set_goal(5, 0, 0)
        factor = sim.speed / sim.nominal_speed
        assert factor != 1.0
        sim.set_nominal_speed(6.0, 8.0)                    # twin speed x2 while driving
        assert sim.speed == pytest.approx(6.0 * factor) and sim.turn_speed == pytest.approx(8.0 * factor)
    finally:
        sim.close()


# ---- the world: grasp failures and camera latency ------------------------------------------------
def test_world_grasp_failure_and_camera_latency():
    import os
    from simulation.twin.onix import TwinOnix
    from simulation.twin.world import World, load_json
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    cfg = os.path.join(root, "simulation", "config")
    layout = load_json(os.path.join(cfg, "twin_layout.json"))
    layout["noise"] = {"arm_grasp_fail_p": 1.0, "camera_time_sd_s": 2.0}
    arm_cfg = load_json(os.path.join(cfg, "agents", "robot_01_arm.json"))
    world = World(layout, os.path.join(cfg, "stations.json"), load_json(os.path.join(root, "site.json")),
                  arm_cfg["driver"]["projects"], seed=4)
    onix = TwinOnix(ports=(0, 0, 0), noise=world.noise)
    world.onix = onix
    try:
        x, y, th = world.location_pose("manufacturing_1")
        with onix._lock:
            onix.x, onix.y, onix.theta = x, y, th
        assert world.arm_grasp("pick", "manufacturing_1") == "grasp check failed (noise: arm_grasp_fail_p)"
        assert world.arm["holding"] is None and world.stats["picked"] == 0
        world.noise.configure({"camera_time_sd_s": 2.0}, seed=4)
        assert world.arm_grasp("pick", "manufacturing_1") is None              # grasp ok now
        delays = [world.noise.camera_delay_s() for _ in range(20)]
        assert all(d >= 0 for d in delays) and max(delays) > 0.5
    finally:
        onix.close()
