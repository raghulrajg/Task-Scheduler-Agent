# MQTT topic reference

Every topic the cell's programs use, read from the code on 2026-12-26. Topics are written **without** the namespace prefix: in TEST mode (simulation) every TSA program puts `sim/` in front of each topic, and clients on the twin broker's port 1884 get it added by Mosquitto ([architecture § 1](MQTT_COMMUNICATION_ARCHITECTURE.md#1-brokers-and-namespaces)).

"Retained" says whether the publisher sets the retain flag. QoS is the publisher's QoS; a subscriber receives at the lower of the two. Payload fields are listed in full in [message contracts](MQTT_MESSAGE_CONTRACTS.md). No topic was added, renamed or removed by this work.

## 1. Fleet topics (contract checked in CI)

These topics have a machine-readable contract in Task-Scheduler-Agent [`mqtt_contracts.py`](MQTT_MESSAGE_CONTRACTS.md#2-the-contract-module), and TSA's CI fails if live traffic breaks it.

| Topic | Publisher(s) | Subscriber(s) | Payload | QoS | Retained | Purpose |
|---|---|---|---|---|---|---|
| `hmi/user_prompt` | operator app (plain text), simulation GUI and smoke test (JSON) | reasoning agent; Central Reasoning Agent | `{prompt, request_id?}` or plain text | 1 | no | operator's request in natural language |
| `hmi/feedback` | reasoning agent | simulation GUI (operator app: not yet, gap G15) | `{request_id, ts, ok, error, prompt, instruction, needs_confirmation, how_to_confirm, forwarded, discarded, llm_output}` | 1 | no | what became of a prompt |
| `hmi/confirm` | simulation GUI, operator | reasoning agent when `REQUIRE_CONFIRMATION=1` | `{request_id, confirm}` | 1 | no | confirm or reject an instruction |
| `scheduler/instructions` | reasoning agent, smoke test, scenarios, GUI | task scheduler | `{product, source, quality_check, success_dest, fail_dest, request_id?}` | 1 | no | one structured transport job |
| `scheduler/commands` | simulation GUI, `tools/fleetctl.py`, operator | task scheduler | `{cmd, task_id?, robot_id?, on?}` | 1 | no | `status`, `snapshot`, `cancel_task`, `set_maintenance`, `reset_robot` |
| `scheduler/events` | task scheduler | simulation GUI, recorder, smoke test, scenarios | `{event, ts, task_id?, request_id?, …}` | 1 | no | task life cycle: `task_accepted`, `subtask_dispatched`, `qc_result`, `task_completed`, `task_cancelled`, `task_rejected`, `command_result`, … |
| `scheduler/status` | task scheduler, every 5 s and on `status` | simulation GUI, health check, `launch.py` | `{ts, scheduler: running|stopped, robots, tasks (≤ 50), pending}` | **0** | **yes** | snapshot of the scheduler |
| `robots/<robot>/<subsystem>/task` | task scheduler, or the Central Reasoning Agent (`ORCHESTRATOR=central`) | the robot agent of that robot and subsystem | task `{type: task, subtask_id, attempt, action, zone, target, …, expires_at}` or cancel `{type: cancel, subtask_id, attempt, reason}` | 1 | no | one subtask, or its cancellation |
| `robots/<robot>/<subsystem>/status` | robot agent | task scheduler or Central Reasoning Agent, GUI | `{subtask_id, attempt, state, result?, error?}` | 1 | **final states only** (`done`, `failed`, `cancelled`) | progress and result of a subtask |
| `robots/<robot>/<subsystem>/state` | robot agent (heartbeat every `heartbeat_s`, 5 s; last will) | task scheduler, GUI, health check, sibling agents (arm/AMR interlock) | `{online, ready, detail, ts, estop, battery, busy, current, …}` | 1 | **yes** | heartbeat; `{online: false}` from the will when an agent dies |

Robot and subsystem names in the site configuration: `robot_01/amr`, `robot_01/arm`, `qc_01/scanner` (twin); the real site's list is in `site.json`.

## 2. Conveyor (Opta firmware and its emulations)

| Topic | Publisher(s) | Subscriber(s) | Payload | QoS | Retained | Purpose |
|---|---|---|---|---|---|---|
| `autonomous/product/Transformation` | Opta deploy sketches (`opta-conveyor`); in the twin, the `twin` service; `tools/conveyor_sim.py` | QC robot agent (`drivers/conveyor.py`), Central Reasoning Agent (conveyor supervisor), `python/mqtt_monitor.py`, recorder | `{x, y, theta, result: OK|NG, valid, cycle, raw}`; `x, y, theta` are `null` when the camera text could not be parsed | **0** | no | one camera verdict per part |
| `conveyor/command` | Central Reasoning Agent | **none** (gap G7) | decision of the conveyor supervisor | 1 | no | intended for the conveyor; nothing acts on it |

## 3. Central Reasoning Agent

| Topic | Publisher | Subscriber(s) | Payload | QoS | Retained | Purpose |
|---|---|---|---|---|---|---|
| `cra/reports` | Central Reasoning Agent | operator tools, smoke test (`--central`) | `{t, kind, text, …}` (for example `kind: reply`, `goal_done`) | 1 | no | answers and progress reports |
| `cra/alerts` | Central Reasoning Agent | operator tools, smoke test | `{t, text, …}` | 1 | no | needs a human ("reply 'robot_01 fixed' when it is") |
| `cra/decisions` | Central Reasoning Agent | operator tools | decision records | 1 | no | what it decided and why |

The CRA also publishes `robots/<robot>/<subsystem>/task` (§ 1). Topic names are configurable (`REPORT_TOPIC`, `ALERT_TOPIC`, `DECISION_TOPIC`, `CONVEYOR_RESULT_TOPIC`, `CONVEYOR_COMMAND_TOPIC`, `HMI_PROMPT_TOPIC`).

## 4. Manipulator pick pipeline (manipulator-agent)

Configurable with `MQTT_READY_TOPIC`, `MQTT_POSE_TOPIC`, `MQTT_STATUS_TOPIC`; not under the `sim/` namespace by default (gap G8).

| Topic | Publisher | Subscriber | Payload | QoS | Retained | Purpose |
|---|---|---|---|---|---|---|
| `manipulator/ready` | arm (`pick_runner.py`) | vision PC (`foundationpose_mqtt.py`) | `{request_id, joints, stamp}` or plain `ready` | 1 | no | the arm is at the detection pose: find the object |
| `manipulator/object_pose` | vision PC | arm | `{request_id, T_camera_object (4×4, m), object, origin, symmetric, frame: camera, diameter, settle_s, stamp}` | 1 | no | the object's pose, sent once it has held still for 2.5 s |
| `manipulator/status` | arm (`pick_runner.py`) | none in the repositories (for operators and logs) | `{request_id, state, detail, stamp}` | 1 | no | pick progress |

## 5. Digital twin (TEST mode only)

| Topic | Publisher | Subscriber(s) | Payload | QoS | Retained | Purpose |
|---|---|---|---|---|---|---|
| `twin/state` | twin | simulation GUI, recorder | full world snapshot | 0 | no | about 5 per second |
| `twin/events` | twin | simulation GUI, recorder | `{…, level}` | 0 | no | what happened in the plant |
| `twin/links` | twin | simulation GUI | who is connected to each emulated device port | 0 | no | 0.5 per second |
| `twin/info` | twin, on connect | simulation GUI | layout, stations, emulated ports, state path, noise settings | 1 | yes | static description of the twin |
| `twin/control` | simulation GUI, scenario runner | twin | fault injection and operator actions (`belt_jam`, …) | 1 | no | change the plant |

## 6. Monitoring and test-only topics

| Topic | Publisher | Subscriber | Purpose |
|---|---|---|---|
| `$SYS/broker/#` | Mosquitto | simulation GUI's MQTT panel (QoS 0) | broker version, uptime, connected clients, message rates, retained count |
| `<prefix>bench/<id>/…` | `simulation/tools/mqtt_bench.py` | the same tool | latency and throughput measurement; never retained, never on fleet topics |

The GUI also subscribes, at QoS 0 and for counting only, to `scheduler/instructions` and `robots/+/+/task`; those messages are not logged or forwarded to browsers.

## 7. Recorder

The recorder (`simulation/recorder`) stores every message under the prefix (`#`) in TEST mode, and `robots/#, scheduler/#, hmi/#, autonomous/#` in REAL mode (`RECORDER_TOPICS` overrides), at QoS 1, into SQLite (`/app/state/fleet.db` in Docker).
