"""
Message contracts of the fleet's MQTT topics, as the code publishes them today.

One entry per topic: who publishes it, who subscribes, the QoS and retain flag
the publisher uses, and the payload fields (required and optional, with their
JSON types). Topics are given without the namespace prefix (config.TOPIC_PREFIX,
"sim/" in test mode).

This module documents the existing interfaces; it changes no topic and no
payload. tests/test_mqtt_contracts.py runs the real scheduler, robot agents and
reasoning agent on a broker and checks every message against this table, so a
payload change that is not reflected here fails CI. Extra fields are allowed
(old subscribers ignore them), so adding a field is compatible; removing or
retyping a required field is not.

Only the topics of this repository's processes are listed. The twin
(twin/*), the Central Reasoning Agent (cra/*, conveyor/command), the Opta
firmware and the manipulator agent are described in the project's
MQTT_TOPIC_REFERENCE.md.
"""
import json
import re
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple

NUM = (int, float)
STR = (str,)
BOOL = (bool,)
INT = (int,)
LIST = (list,)
DICT = (dict,)
NONE = (type(None),)

# Result states a robot agent may report (robot_agent.py TERMINAL, scheduler.py PROGRESS_STATES).
SUBTASK_STATES = ("accepted", "running", "progress", "done", "failed", "cancelled")


@dataclass(frozen=True)
class Contract:
    filter: str                                   # MQTT topic filter, without the namespace prefix
    publishers: Tuple[str, ...]
    subscribers: Tuple[str, ...]
    qos: int                                      # QoS the publisher uses
    retained: str                                 # "no", "yes", or "terminal" (status: only final states)
    purpose: str
    required: Dict[str, tuple] = field(default_factory=dict)
    optional: Dict[str, tuple] = field(default_factory=dict)
    # payload["type"] -> (required, optional) for topics that carry several message kinds
    variants: Dict[str, Tuple[Dict[str, tuple], Dict[str, tuple]]] = field(default_factory=dict)
    variant_default: Optional[str] = None
    text_allowed: bool = False                    # a plain-text payload is valid too
    enums: Dict[str, Tuple[str, ...]] = field(default_factory=dict)

    def matches(self, topic: str) -> bool:
        return topic_matches(self.filter, topic)


HEARTBEAT_OPTIONAL = {
    "ts": NUM, "estop": BOOL, "battery": NUM + NONE, "busy": BOOL, "current": STR + NONE,
    # robot_agent.HEARTBEAT_EXTRAS, reported by drivers that know them
    "travel_pose": BOOL + NONE, "at_location": STR + NONE, "at_locations": LIST + NONE,
    "locations": LIST + DICT + NONE, "pose": DICT + LIST + NONE,
}

# What the robot agent needs (robot_agent._handle_task). The task scheduler always adds type,
# attempt, dispatched_at and expires_at; the Central Reasoning Agent (models.Step.to_payload)
# sends none of them, and the agent then assumes type "task", attempt 1 and no expiry.
TASK_REQUIRED = {"subtask_id": STR, "action": STR}
TASK_OPTIONAL = {"type": STR, "attempt": INT, "task_id": STR + NONE, "zone": STR + NONE, "target": STR + NONE,
                 "requires": LIST, "require_manipulator": BOOL + NONE, "depends_on": STR + NONE,
                 "branch": STR + NONE, "group": STR + NONE, "releases_robot": BOOL, "handover": STR + NONE,
                 "station": STR + NONE, "dispatched_at": NUM, "expires_at": NUM + NONE, "not_before": NUM + NONE,
                 "params": DICT}
CANCEL_REQUIRED = {"type": STR, "subtask_id": STR}
CANCEL_OPTIONAL = {"attempt": INT, "reason": STR + NONE}

CONTRACTS: Tuple[Contract, ...] = (
    Contract("hmi/user_prompt", ("operator app (robot_scheduler)", "simulation GUI"), ("reasoning agent",),
             qos=1, retained="no", text_allowed=True,
             purpose="operator's request in natural language; JSON {prompt, request_id} or plain text",
             required={"prompt": STR}, optional={"request_id": STR}),
    Contract("hmi/feedback", ("reasoning agent",), ("operator app", "simulation GUI"),
             qos=1, retained="no",
             purpose="what the reasoning agent made of a prompt: the instruction, an error, or a confirmation request",
             required={"request_id": STR, "ts": NUM},
             optional={"ok": BOOL, "error": STR + NONE, "prompt": STR, "instruction": DICT,
                       "needs_confirmation": BOOL, "how_to_confirm": DICT, "forwarded": BOOL,
                       "discarded": BOOL, "llm_output": STR + DICT + LIST + NONE}),
    Contract("hmi/confirm", ("operator app", "simulation GUI"), ("reasoning agent (REQUIRE_CONFIRMATION=1)",),
             qos=1, retained="no",
             purpose="operator confirms or rejects an instruction that awaits confirmation",
             required={"request_id": STR, "confirm": BOOL}),
    Contract("scheduler/instructions", ("reasoning agent", "smoke test / scenarios"), ("task scheduler",),
             qos=1, retained="no",
             purpose="one structured transport job",
             required={"product": STR, "source": STR, "quality_check": STR, "success_dest": STR, "fail_dest": STR},
             optional={"request_id": STR + NONE}),
    Contract("scheduler/commands", ("simulation GUI", "fleetctl", "operator"), ("task scheduler",),
             qos=1, retained="no",
             purpose="operator commands: status, snapshot, cancel_task, set_maintenance, reset_robot",
             required={"cmd": STR},
             optional={"task_id": STR, "robot_id": STR, "on": BOOL}),
    Contract("scheduler/events", ("task scheduler",), ("simulation GUI", "recorder", "smoke test / scenarios"),
             qos=1, retained="no",
             purpose="task lifecycle events (task_accepted, subtask_dispatched, qc_result, task_completed, ...)",
             required={"event": STR, "ts": NUM},
             optional={"task_id": STR + NONE, "request_id": STR + NONE, "instruction": DICT,
                       "subtask_id": STR, "action": STR, "zone": STR + NONE, "robot_id": STR + NONE,
                       "attempt": INT, "passed": BOOL + NONE, "details": DICT + STR + NONE,
                       "branch": STR + NONE, "error": STR + NONE, "carrier_robot": STR + NONE,
                       "product_on_board": BOOL,
                       # scheduler_service.py: task_rejected and command_result
                       "command": DICT + STR + LIST + NUM + NONE, "ok": BOOL, "message": STR + NONE}),
    Contract("scheduler/status", ("task scheduler (every 5 s)",), ("simulation GUI", "healthcheck", "launch.py"),
             qos=0, retained="yes",
             purpose="snapshot of the scheduler: running/stopped, tasks, robots",
             required={"scheduler": STR, "tasks": LIST},
             optional={"robots": LIST + DICT, "pending": INT, "ts": NUM},
             enums={"scheduler": ("running", "stopped")}),
    Contract("robots/+/+/task", ("task scheduler", "Central Reasoning Agent (ORCHESTRATOR=central)"), ("robot agent of that robot/subsystem",),
             qos=1, retained="no",
             purpose="a subtask for one robot subsystem, or the cancellation of one",
             variants={"task": (TASK_REQUIRED, TASK_OPTIONAL), "cancel": (CANCEL_REQUIRED, CANCEL_OPTIONAL)},
             variant_default="task"),
    Contract("robots/+/+/status", ("robot agent",), ("task scheduler", "simulation GUI"),
             qos=1, retained="terminal",
             purpose="progress and result of a subtask; final states are retained so a restarted scheduler sees them",
             required={"subtask_id": STR, "attempt": INT, "state": STR},
             optional={"result": DICT + NONE, "error": STR + NONE, "detail": STR + NONE},
             enums={"state": SUBTASK_STATES}),
    Contract("robots/+/+/state", ("robot agent (heartbeat, last will)",),
             ("task scheduler", "simulation GUI", "healthcheck", "sibling agents (interlock)"),
             qos=1, retained="yes",
             purpose="retained heartbeat every heartbeat_s; last will {online: false} if the agent dies",
             required={"online": BOOL, "ready": BOOL, "detail": STR}, optional=HEARTBEAT_OPTIONAL),
)


def topic_matches(filt: str, topic: str) -> bool:
    """MQTT filter matching for '+' and a trailing '#'."""
    f, t = filt.split("/"), topic.split("/")
    for i, part in enumerate(f):
        if part == "#":
            return True
        if i >= len(t) or (part != "+" and part != t[i]):
            return False
    return len(f) == len(t)


def contract_for(topic: str) -> Optional[Contract]:
    """The contract of a topic given without the namespace prefix, or None if it has none here."""
    for c in CONTRACTS:
        if c.matches(topic):
            return c
    return None


def _check_fields(obj: Dict[str, Any], required: Dict[str, tuple], optional: Dict[str, tuple]) -> List[str]:
    problems = []
    for name, types in required.items():
        if name not in obj:
            problems.append(f"missing required field '{name}'")
        elif not _is(obj[name], types):
            problems.append(f"field '{name}' is {type(obj[name]).__name__}, expected {_names(types)}")
    for name, types in optional.items():
        if name in obj and not _is(obj[name], types):
            problems.append(f"field '{name}' is {type(obj[name]).__name__}, expected {_names(types)}")
    return problems


def _is(value: Any, types: tuple) -> bool:
    if isinstance(value, bool) and bool not in types:
        return False            # JSON true/false is not a number here
    return isinstance(value, types)


def _names(types: tuple) -> str:
    return "|".join("null" if t is type(None) else t.__name__ for t in types)


def validate(topic: str, payload: bytes) -> List[str]:
    """Problems with one message (topic without the namespace prefix). Empty list: it meets its contract.
    An empty payload is the MQTT way of clearing a retained message and is always valid."""
    c = contract_for(topic)
    if c is None or not payload:
        return []
    try:
        text = payload.decode("utf-8")
    except UnicodeDecodeError:
        return ["payload is not UTF-8"]
    try:
        obj = json.loads(text)
    except ValueError:
        return [] if c.text_allowed and text.strip() else ["payload is not JSON"]
    if not isinstance(obj, dict):
        return [] if c.text_allowed and isinstance(obj, str) else [f"payload is a JSON {type(obj).__name__}, expected an object"]
    if c.variants:
        kind = obj.get("type", c.variant_default)
        if kind not in c.variants:
            return [f"unknown message type {kind!r}; expected one of {sorted(c.variants)}"]
        problems = _check_fields(obj, *c.variants[kind])
    else:
        problems = _check_fields(obj, c.required, c.optional)
    for name, allowed in c.enums.items():
        if isinstance(obj.get(name), str) and obj[name] not in allowed:
            problems.append(f"field '{name}' is {obj[name]!r}, expected one of {list(allowed)}")
    return problems


def strip_prefix(topic: str, prefix: str) -> str:
    return topic[len(prefix):] if prefix and topic.startswith(prefix) else topic


FILTER_RE = re.compile(r"^(?:[^/#+]+|\+)(?:/(?:[^/#+]+|\+))*(?:/#)?$")
