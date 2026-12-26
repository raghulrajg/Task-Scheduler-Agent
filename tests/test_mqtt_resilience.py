"""
Fault tolerance of the MQTT layer, on a real broker: broker restart during a
job, duplicate and stale task delivery, malformed payloads sent to an agent,
and a subscriber that joins late.

The broker-restart test needs a broker it can stop and start, so it runs its
own mosquitto (skipped with TEST_MQTT_HOST or without mosquitto). It runs twice:
without persistence, like the twin's broker (simulation/mosquitto/mosquitto.conf),
and with persistence. Reconnection times are measured and recorded as test-suite
properties of the JUnit report (pytest --junitxml) and in MQTT_MEASUREMENTS_FILE;
no performance target is asserted, only that every client is back within the
configured reconnect back-off (mqtt_common: at most 30 s between attempts).
"""
import json
import os
import socket
import subprocess
import tempfile
import threading
import time
import uuid
from collections import Counter

import pytest

import config
from drivers.sim import SimDriver
from mqtt_common import make_client

from mqtt_fixtures import MOSQUITTO, Broker, _port_open, broker, wait_for  # noqa: F401
from test_integration_mqtt import INSTRUCTION, Listener, Stack

RECONNECT_BOUND_S = 35.0          # mqtt_common: reconnect_delay_set(max_delay=30), plus margin


def record_measurement(record, name, value):
    record(name, value)         # a test-suite property: the JUnit XML default (xunit2) drops per-test ones
    path = os.environ.get("MQTT_MEASUREMENTS_FILE")
    if path:
        with open(path, "a") as f:
            f.write(json.dumps({"test": os.environ.get("PYTEST_CURRENT_TEST", "").split(" ")[0],
                                "name": name, "value": value, "ts": time.time()}) + "\n")


class RestartableBroker(Broker):
    """A mosquitto this test owns, stopped and started again on the same port."""

    def __init__(self, workdir, persistence, prefix):
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0))
            port = s.getsockname()[1]
        super().__init__("127.0.0.1", port, prefix)
        self.conf = os.path.join(workdir, "mosquitto.conf")
        lines = [f"listener {port} 127.0.0.1", "allow_anonymous true"]
        lines += [f"persistence true", f"persistence_location {workdir}/"] if persistence else ["persistence false"]
        with open(self.conf, "w") as f:
            f.write("\n".join(lines) + "\n")
        self.proc = None
        self.start()

    def start(self):
        self.proc = subprocess.Popen([MOSQUITTO, "-c", self.conf], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        assert wait_for(lambda: _port_open(self.host, self.port), 10), "mosquitto did not start"

    def stop(self):
        self.proc.terminate()          # SIGTERM: mosquitto saves its database first when persistence is on
        self.proc.wait(10)


@pytest.fixture(params=[False, True], ids=["broker-without-persistence", "broker-with-persistence"])
def own_broker(request, monkeypatch):
    if os.environ.get("TEST_MQTT_HOST"):
        pytest.skip("needs a broker this test can restart (unset TEST_MQTT_HOST)")
    if not MOSQUITTO:
        if os.environ.get("REQUIRE_MQTT_BROKER"):
            pytest.fail("REQUIRE_MQTT_BROKER is set but mosquitto is not installed")
        pytest.skip("mosquitto not installed")
    prefix = f"pytest/{uuid.uuid4().hex[:10]}/"
    monkeypatch.setattr(config, "TOPIC_PREFIX", prefix)
    b = RestartableBroker(tempfile.mkdtemp(), request.param, prefix)
    b.persistence = request.param
    yield b
    b.stop()


@pytest.fixture
def executions(monkeypatch):
    """(subtask_id, attempt) of every subtask a simulated driver really started."""
    runs = []
    original = SimDriver.execute

    def counting(self, subtask, cancel):
        runs.append((subtask.get("subtask_id"), subtask.get("attempt", 1)))
        return original(self, subtask, cancel)

    monkeypatch.setattr(SimDriver, "execute", counting)
    return runs


def task_state(stack, request_id):
    for t in stack.scheduler.snapshot()["tasks"]:
        if t.get("request_id") == request_id:
            return t["state"]
    return None


def test_job_survives_broker_restart(own_broker, tmp_path, executions, record_testsuite_property):
    stack = Stack(own_broker, str(tmp_path), durations=1.0)
    ev = None
    try:
        assert wait_for(stack.all_healthy, 15)
        ev = Listener(own_broker, [config.topic(config.EVENT_TOPIC)])
        ev.publish(config.topic(config.INSTRUCTION_TOPIC), {**INSTRUCTION, "request_id": "restart-1"})
        assert wait_for(lambda: executions, 10), "no subtask started"
        own_broker.stop()                      # the broker dies while a subtask runs
        time.sleep(2.0)
        own_broker.start()
        up_at = time.time()
        clients = [stack.mqtt._client] + [a._client for a in stack.agents.values()]
        assert wait_for(lambda: all(c.is_connected() for c in clients), RECONNECT_BOUND_S), \
            f"{sum(not c.is_connected() for c in clients)} of {len(clients)} clients did not reconnect"
        reconnect_s = round(time.time() - up_at, 3)
        assert wait_for(lambda: task_state(stack, "restart-1") == "completed", 90), \
            f"job did not complete after the broker restart: {task_state(stack, 'restart-1')}"
        twice = {k: n for k, n in Counter(executions).items() if n > 1}
        assert not twice, f"subtasks executed more than once: {twice}"
        assert wait_for(lambda: all(r.status == "idle" for r in stack.registry.all()), 10)
        label = "with" if own_broker.persistence else "without"
        record_measurement(record_testsuite_property, f"reconnect_all_clients_s_{label}_persistence", reconnect_s)
        record_measurement(record_testsuite_property, f"clients_{label}_persistence", len(clients))
    finally:
        if ev:
            ev.close()
        stack.close()


def test_duplicate_task_delivery_executes_once(broker, tmp_path, executions):
    """QoS 1 is at-least-once: the same task message can arrive twice. The agent must not run it
    again; it answers with the result it already has (robot_agent RESULT_CACHE)."""
    stack = Stack(broker, str(tmp_path), durations=0.2)
    tasks = Listener(broker, [config.topic("robots/+/+/task"), config.topic("robots/+/+/status")])
    try:
        assert wait_for(stack.all_healthy, 15)
        tasks.publish(config.topic(config.INSTRUCTION_TOPIC), {**INSTRUCTION, "request_id": "dup-1"})
        assert wait_for(lambda: task_state(stack, "dup-1") == "completed", 30)
        topic, raw = next((t, p) for t, p in tasks.messages if t.endswith("/task") and json.loads(p).get("type") == "task")
        first = json.loads(raw)
        key = (first["subtask_id"], first["attempt"])
        assert executions.count(key) == 1
        status_topic = topic[:-len("task")] + "status"

        def results():
            return [m for t, p in tasks.messages if t == status_topic
                    for m in [json.loads(p)] if (m.get("subtask_id"), m.get("attempt")) == key
                    and m.get("state") in ("done", "failed", "cancelled")]

        before = len(results())
        tasks.publish(topic, raw, raw=True)            # the identical message, delivered again
        assert wait_for(lambda: len(results()) > before, 10), "the agent did not answer the duplicate"
        time.sleep(0.5)
        assert executions.count(key) == 1, "a duplicate task message was executed again"
        assert results()[-1]["state"] == results()[0]["state"]
    finally:
        tasks.close()
        stack.close()


def test_malformed_and_stale_tasks_are_not_executed(broker, tmp_path, executions):
    stack = Stack(broker, str(tmp_path), durations=0.2)
    ev = Listener(broker, [config.topic(config.EVENT_TOPIC), config.topic("robots/robot_01/amr/state")])
    try:
        assert wait_for(stack.all_healthy, 15)
        topic = config.topic("robots/robot_01/amr/task")
        now = time.time()
        valid = {"type": "task", "subtask_id": "stale-1", "attempt": 1, "task_id": "stale", "action": "navigate",
                 "target": "ABCD", "zone": "manufacturing_1", "requires": ["navigate"], "group": "carrier",
                 "dispatched_at": now - 60, "expires_at": now - 30}
        for payload in (b"not json", b"\xff\xfe", b"[1, 2, 3]", b'"a string"', b'{"type": "task"}',
                        b'{"type": "teleport", "subtask_id": "x"}',
                        json.dumps({**valid, "subtask_id": "bad-attempt", "attempt": "one", "expires_at": now + 30}).encode(),
                        json.dumps(valid).encode()):    # well formed but expired 30 s ago
            ev.publish(topic, payload, raw=True)
        time.sleep(1.5)
        assert executions == [], f"malformed or stale tasks were executed: {executions}"
        assert stack.agents[("robot_01", "amr")]._client.is_connected()
        beats = [m for m in ev.json(config.topic("robots/robot_01/amr/state")) if m.get("online") is True]
        assert beats, "the agent stopped sending heartbeats"
        ev.publish(config.topic(config.INSTRUCTION_TOPIC), {**INSTRUCTION, "request_id": "after-garbage"})
        assert wait_for(lambda: task_state(stack, "after-garbage") == "completed", 30)
    finally:
        ev.close()
        stack.close()


def test_late_subscriber_gets_the_retained_fleet_state(broker, tmp_path):
    """A GUI, healthcheck or scheduler that (re)starts sees every agent's state at once,
    from the retained heartbeats, without waiting for the next beat."""
    stack = Stack(broker, str(tmp_path), durations=0.2)
    try:
        assert wait_for(stack.all_healthy, 15)
        seen = []                            # (topic, retain flag, payload)
        late = make_client(f"late_{time.time_ns()}", clean_session=True)
        late.on_connect = lambda c, u, f, rc, p: c.subscribe(config.topic("robots/+/+/state"), qos=1)
        late.on_message = lambda c, u, m: seen.append((m.topic, bool(m.retain), m.payload))
        late.connect(broker.host, broker.port)
        late.loop_start()
        expected = {config.topic(f"robots/{r}/{s}/state") for r, s in stack.agents}
        retained = lambda: {t for t, r, _ in seen if r}
        assert wait_for(lambda: retained() >= expected, 3), \
            f"no retained state for {sorted(expected - retained())}"
        assert all(json.loads(p).get("online") is True for t, r, p in seen if r and t in expected)
        late.loop_stop()
        late.disconnect()
    finally:
        stack.close()
