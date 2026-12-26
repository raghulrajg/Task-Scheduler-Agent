"""
MQTT message contracts (mqtt_contracts.py) checked against what the code really
publishes.

The live tests run the scheduler, simulated robot agents and the reasoning
agent on a real broker (mqtt_fixtures: a local mosquitto, or TEST_MQTT_HOST),
drive a job, a prompt, a cancelled job and a status command through them,
record every message under the test's namespace and check each one against its
contract: required fields and types, the QoS the publisher used, and which
topics are retained. A payload change that is not reflected in mqtt_contracts.py
fails here.
"""
import json
import os
import signal
import subprocess
import sys
import threading
import time

import pytest

import config
import mqtt_contracts as mc
from mqtt_common import make_client
from reasoning_agent import ReasoningAgent
from validation import SiteConfig

from mqtt_fixtures import broker, purge_sessions, wait_for  # noqa: F401
from test_integration_mqtt import INSTRUCTION, ROOT, Listener, Stack


# ----------------------------------------------------------------- the table itself
def test_contract_filters_are_valid_and_unique():
    filters = [c.filter for c in mc.CONTRACTS]
    assert len(filters) == len(set(filters))
    for c in mc.CONTRACTS:
        assert mc.FILTER_RE.match(c.filter), c.filter
        assert c.qos in (0, 1, 2)
        assert c.retained in ("no", "yes", "terminal")
        assert c.publishers and c.subscribers and c.purpose
        assert c.required or c.variants


def test_every_configured_topic_has_a_contract():
    for name in ("INSTRUCTION_TOPIC", "COMMAND_TOPIC", "EVENT_TOPIC", "FLEET_STATUS_TOPIC",
                 "HMI_PROMPT_TOPIC", "HMI_FEEDBACK_TOPIC", "HMI_CONFIRM_TOPIC"):
        assert mc.contract_for(getattr(config, name)) is not None, name
    for kind in ("task", "status", "state"):
        assert mc.contract_for(f"robots/robot_01/amr/{kind}") is not None, kind


@pytest.mark.parametrize("filt,topic,ok", [
    ("robots/+/+/state", "robots/robot_01/amr/state", True),
    ("robots/+/+/state", "robots/robot_01/amr/status", False),
    ("robots/+/+/state", "robots/robot_01/state", False),
    ("twin/#", "twin/state", True),
    ("hmi/feedback", "hmi/feedback", True),
    ("hmi/feedback", "hmi/feedback/x", False),
])
def test_topic_matching(filt, topic, ok):
    assert mc.topic_matches(filt, topic) is ok


TASK = {"type": "task", "subtask_id": "t-1", "attempt": 1, "task_id": "t", "action": "navigate",
        "zone": "manufacturing_1", "dispatched_at": 1.0, "expires_at": 31.0}


@pytest.mark.parametrize("topic,payload,problem", [
    ("robots/robot_01/amr/task", TASK, None),
    ("robots/robot_01/amr/task", {"type": "cancel", "subtask_id": "t-1", "attempt": 1, "reason": "x"}, None),
    ("robots/robot_01/amr/task", {**TASK, "attempt": "1"}, "field 'attempt' is str"),
    ("robots/robot_01/amr/task", {**TASK, "attempt": True}, "field 'attempt' is bool"),
    ("robots/robot_01/amr/task", {k: v for k, v in TASK.items() if k != "action"}, "missing required field 'action'"),
    # as the Central Reasoning Agent sends it (models.Step.to_payload): no type, attempt or expiry
    ("robots/robot_01/amr/task", {"subtask_id": "j1.s1.a1", "task_id": "j1", "action": "pick", "target": "ABCD",
                                  "zone": "manufacturing_1", "requires": ["pick"], "require_manipulator": None,
                                  "branch": None, "group": "carrier"}, None),
    ("robots/robot_01/amr/task", {**TASK, "type": "teleport"}, "unknown message type"),
    ("robots/robot_01/amr/status", {"subtask_id": "t-1", "attempt": 1, "state": "done", "result": {}}, None),
    ("robots/robot_01/amr/status", {"subtask_id": "t-1", "attempt": 1, "state": "finished"}, "expected one of"),
    ("robots/robot_01/amr/state", {"online": False, "ready": False, "detail": "agent connection lost (last will)"}, None),
    ("robots/robot_01/amr/state", [1, 2, 3], "JSON list"),
    ("robots/robot_01/amr/state", b"", None),                   # clearing a retained message
    ("hmi/user_prompt", b"bring ABCD to packaging", None),     # plain text is allowed here
    ("hmi/user_prompt", {"prompt": "bring ABCD", "request_id": "r1"}, None),
    ("scheduler/instructions", b"\xff\xfe", "not UTF-8"),
    ("scheduler/instructions", b"bring ABCD", "not JSON"),
    ("scheduler/status", {"scheduler": "running", "tasks": [], "robots": [], "pending": 0, "ts": 1.0}, None),
    ("scheduler/status", {"tasks": [], "robots": [], "pending": 0, "ts": 1.0}, "missing required field 'scheduler'"),
    ("twin/state", {"anything": 1}, None),                      # not this repository's contract
])
def test_validate(topic, payload, problem):
    raw = payload if isinstance(payload, bytes) else json.dumps(payload).encode()
    problems = mc.validate(topic, raw)
    if problem is None:
        assert problems == []
    else:
        assert any(problem in p for p in problems), problems


# ----------------------------------------------------------------- live traffic
class Recorder:
    """Records every message under the test namespace, at QoS 2 so the delivered QoS is the publisher's."""

    def __init__(self, broker):
        self.prefix = config.TOPIC_PREFIX
        self.messages = []
        self.client = make_client(f"contracts_{time.time_ns()}", clean_session=True)
        self.client.on_connect = lambda c, u, f, rc, p: c.subscribe(self.prefix + "#", qos=2)
        self.client.on_message = lambda c, u, m: self.messages.append(
            (mc.strip_prefix(m.topic, self.prefix), m.qos, bool(m.retain), m.payload))
        self.client.connect(broker.host, broker.port)
        self.client.loop_start()
        time.sleep(0.3)

    def close(self):
        self.client.loop_stop()
        self.client.disconnect()


def retained_now(broker):
    """Topic -> payload of every retained message under the test namespace."""
    out = {}
    c = make_client(f"retained_{time.time_ns()}", clean_session=True)
    c.on_connect = lambda cl, u, f, rc, p: cl.subscribe(config.TOPIC_PREFIX + "#", qos=1)
    c.on_message = lambda cl, u, m: out.__setitem__(mc.strip_prefix(m.topic, config.TOPIC_PREFIX), m.payload) \
        if m.retain else None
    c.connect(broker.host, broker.port)
    c.loop_start()
    time.sleep(1.0)
    c.loop_stop()
    c.disconnect()
    return out


def check_messages(messages):
    problems, uncovered = [], set()
    for topic, qos, _retain, payload in messages:
        contract = mc.contract_for(topic)
        if contract is None:
            uncovered.add(topic)
            continue
        problems += [f"{topic}: {p}" for p in mc.validate(topic, payload)]
        if qos != contract.qos:
            problems.append(f"{topic}: published at QoS {qos}, contract says {contract.qos}")
    return problems, uncovered


def test_live_traffic_meets_its_contracts(broker, tmp_path, monkeypatch):
    outputs = {"good": dict(INSTRUCTION), "no job": {"error": "no transport requested"}}
    rec = Recorder(broker)
    stack = Stack(broker, str(tmp_path), durations=0.2)
    agent = ReasoningAgent(SiteConfig.load("site.json"), llm=lambda prompt, system: outputs[prompt],
                           client_id=f"reasoner_{time.time_ns()}")
    monkeypatch.setattr(config, "MQTT_BROKER_HOST", broker.host)
    monkeypatch.setattr(config, "MQTT_BROKER_PORT", broker.port)
    t = threading.Thread(target=agent.run_forever, daemon=True)
    t.start()
    ev = Listener(broker, [config.topic(config.EVENT_TOPIC), config.topic(config.HMI_FEEDBACK_TOPIC)])
    try:
        assert wait_for(stack.all_healthy, 15)
        # a second client with the same ID would make the broker drop the first one (MQTT 3.1.1 § 3.1.4)
        ids = [c._client_id for c in [stack.mqtt._client, agent._client] + [a._client for a in stack.agents.values()]]
        assert len(set(ids)) == len(ids), f"duplicate MQTT client IDs: {ids}"
        # a prompt in each accepted form: JSON object and plain text
        ev.publish(config.topic(config.HMI_PROMPT_TOPIC), {"prompt": "good", "request_id": "c-1"})
        ev.publish(config.topic(config.HMI_PROMPT_TOPIC), "no job", raw=True)
        assert wait_for(lambda: len(ev.json(config.topic(config.HMI_FEEDBACK_TOPIC))) == 2, 10)
        assert wait_for(lambda: any(e["event"] == "task_completed" for e in ev.json(config.topic(config.EVENT_TOPIC))), 30)
        # a second job, cancelled while it runs: task 'cancel' messages and cancelled results
        ev.publish(config.topic(config.INSTRUCTION_TOPIC), {**INSTRUCTION, "request_id": "c-2"})
        assert wait_for(lambda: any(e["event"] == "subtask_dispatched" and e.get("request_id") == "c-2"
                                    for e in ev.json(config.topic(config.EVENT_TOPIC))), 10)
        task_id = next(e["task_id"] for e in ev.json(config.topic(config.EVENT_TOPIC)) if e.get("request_id") == "c-2")
        ev.publish(config.topic(config.COMMAND_TOPIC), {"cmd": "cancel_task", "task_id": task_id})
        assert wait_for(lambda: any(e["event"] == "task_cancelled" for e in ev.json(config.topic(config.EVENT_TOPIC))), 10)
        stack.mqtt.publish_fleet_status({**stack.scheduler.snapshot(), "scheduler": "running"})
        time.sleep(1.0)
    finally:
        agent._stop.set()
        t.join(5)
        ev.close()
        stack.close()
        purge_sessions(broker, [agent._client._client_id])
    retained = retained_now(broker)
    rec.close()

    topics = {m[0] for m in rec.messages}
    for expected in ("hmi/user_prompt", "hmi/feedback", "scheduler/instructions", "scheduler/commands",
                     "scheduler/events", "scheduler/status"):
        assert expected in topics, f"no {expected} traffic recorded"
    for kind in ("task", "status", "state"):
        assert any(mc.topic_matches(f"robots/+/+/{kind}", t) for t in topics), kind

    problems, uncovered = check_messages(rec.messages)
    assert not problems, "\n".join(problems[:20])
    assert not uncovered, f"traffic on topics without a contract: {sorted(uncovered)}"

    for topic, payload in retained.items():
        contract = mc.contract_for(topic)
        assert contract is not None and contract.retained != "no", f"{topic} is retained but its contract says not"
        if contract.retained == "terminal" and payload:
            assert json.loads(payload)["state"] in ("done", "failed", "cancelled"), (topic, payload)


@pytest.mark.skipif(sys.platform == "win32", reason="stops the service with SIGTERM")
def test_scheduler_service_status_messages_meet_the_contract(broker, tmp_path):
    """The real scheduler_service process: periodic status, the snapshot it republishes on a
    'status' command, and the final 'stopped' snapshot all carry the same fields."""
    rec = Recorder(broker)
    env = broker.env()
    env.update(SCHEDULER_STATE_PATH=str(tmp_path / "state.json"), PYTHONUNBUFFERED="1",
               MQTT_CLIENT_ID_SUFFIX=f"-{time.time_ns()}")
    proc = subprocess.Popen([sys.executable, os.path.join(ROOT, "scheduler_service.py")], cwd=ROOT, env=env,
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    status = lambda: [json.loads(p) for t, q, r, p in rec.messages if t == config.FLEET_STATUS_TOPIC and p]
    try:
        assert wait_for(lambda: any(s.get("scheduler") == "running" for s in status()), 20), "no periodic status"
        n = len(status())
        cmd = Listener(broker, [])
        cmd.publish(config.topic(config.COMMAND_TOPIC), {"cmd": "status"})
        cmd.close()
        assert wait_for(lambda: len(status()) > n, 5), "no status snapshot after the 'status' command"
    finally:
        proc.send_signal(signal.SIGTERM)
        proc.wait(15)
    assert wait_for(lambda: any(s.get("scheduler") == "stopped" for s in status()), 5), "no final 'stopped' status"
    rec.close()
    problems, _ = check_messages([m for m in rec.messages if m[0] == config.FLEET_STATUS_TOPIC])
    assert not problems, "\n".join(problems)
