# MQTT communication architecture

Every program in the cell talks through one MQTT broker. This page describes who connects, what they exchange, how each client behaves when the connection breaks, and the gaps found while testing it. Facts were read from the code on 2026-12-26 (commits in the [repository inventory](GITHUB_REPOSITORY_INVENTORY.md)) and checked by running the programs against Mosquitto 2.0.18 and the twin's Mosquitto 2.0.20.

Related pages: [topic reference](MQTT_TOPIC_REFERENCE.md) (every topic), [message contracts](MQTT_MESSAGE_CONTRACTS.md) (every payload), [integration testing](MULTI_AGENT_INTEGRATION_TESTING.md) (how this was verified), [troubleshooting](COMMUNICATION_TROUBLESHOOTING.md).

## 1. Brokers and namespaces

| Broker | Where | Listeners | Persistence | Used by |
|---|---|---|---|---|
| Site broker | on the plant network (address and credentials in each program's `.env` or firmware constants; not reproduced here) | 1883, username and password | not known from the repositories | real robots, Opta, operator app, all agents in REAL mode |
| Twin broker | `broker` service of `simulation/docker-compose.yml`, `eclipse-mosquitto:2.0.20`, config `simulation/mosquitto/mosquitto.conf` (unchanged by this work) | 1883 anonymous; 1884 with `mount_point sim/`; 9001 MQTT over WebSockets. 1883 and 9001 are published on the host at `${BROKER_BIND:-127.0.0.1}`; 1884 is reachable only inside the compose network | `persistence false` | the digital twin and every agent in TEST mode |

**Namespaces.** In TEST mode (`RUN_MODE=test`) every TSA program prefixes its topics with `MQTT_TOPIC_PREFIX` (default `sim/`) and adds `-test` to its client ID (`MQTT_CLIENT_ID_SUFFIX`). The twin refuses to start in REAL mode, so simulated results cannot reach the real fleet. Programs that know nothing about the prefix connect to port **1884**, where Mosquitto's `mount_point` adds `sim/` for them; the twin's `central` service (the Central Reasoning Agent) does this. To point the operator app at the twin, 1884 would also have to be published on the host.

## 2. Who talks to whom

```mermaid
flowchart LR
    APP["Operator app<br/>(robot_scheduler, Flutter)"]
    GUI["Simulation GUI<br/>(TSA simulation/gui)"]
    RA["Reasoning agent<br/>(TSA reasoning_agent.py)"]
    CRA["Central Reasoning Agent<br/>(ORCHESTRATOR=central)"]
    SCH["Task scheduler<br/>(TSA scheduler_service.py)"]
    RAG["Robot agents<br/>(TSA robot_agent.py: AMR, arm, QC;<br/>amr-agent scheduler_link.py)"]
    OPTA["Opta conveyor<br/>(conveyor_agent firmware)"]
    MAN["Manipulator pick runner<br/>(manipulator-agent)"]
    VIS["Vision pose node<br/>(foundationpose_mqtt.py)"]
    REC["Recorder<br/>(simulation/recorder)"]
    B(("MQTT broker"))
    APP -- "hmi/user_prompt (text)" --> B
    GUI -- "hmi/user_prompt, hmi/confirm,<br/>scheduler/commands" --> B
    B -- "hmi/user_prompt, hmi/confirm" --> RA
    RA -- "hmi/feedback,<br/>scheduler/instructions" --> B
    B -- "scheduler/instructions,<br/>scheduler/commands" --> SCH
    SCH -- "robots/+/+/task,<br/>scheduler/events, scheduler/status" --> B
    B -- "robots/&lt;id&gt;/&lt;sub&gt;/task" --> RAG
    RAG -- "robots/&lt;id&gt;/&lt;sub&gt;/status,<br/>robots/&lt;id&gt;/&lt;sub&gt;/state (heartbeat, will)" --> B
    B -- "robots/+/+/status, /state" --> SCH
    OPTA -- "autonomous/product/Transformation<br/>(QoS 0)" --> B
    B -- "autonomous/product/Transformation" --> RAG
    B -- "hmi/user_prompt, robots/+/+/status,<br/>autonomous/product/Transformation" --> CRA
    CRA -- "robots/+/+/task (no scheduler),<br/>cra/reports|alerts|decisions,<br/>conveyor/command" --> B
    MAN -- "manipulator/ready" --> B
    B -- "manipulator/object_pose" --> MAN
    VIS -- "manipulator/object_pose" --> B
    B -- "everything (read only)" --> GUI
    B -- "scheduler/events, robots/+/+/#, twin/#" --> REC
```

The scheduler and the Central Reasoning Agent are alternatives: with `ORCHESTRATOR=central` the CRA sends robot tasks itself and the scheduler does not run. In the twin, the `twin` service replaces the hardware behind the robot agents and publishes the Opta's topic itself.

## 3. One job, message by message

```mermaid
sequenceDiagram
    autonumber
    participant Op as Operator (app or GUI)
    participant RA as Reasoning agent
    participant S as Task scheduler
    participant A as AMR agent
    participant M as Arm agent
    participant Q as QC agent
    participant C as Opta conveyor (or twin)
    Op->>RA: hmi/user_prompt {prompt, request_id}
    RA->>Op: hmi/feedback {request_id, ok, instruction}
    RA->>S: scheduler/instructions {product, source, quality_check, success_dest, fail_dest, request_id}
    S-->>Op: scheduler/events task_accepted
    S->>A: robots/robot_01/amr/task {type: task, subtask_id, attempt, action: navigate, expires_at}
    A->>S: robots/robot_01/amr/status {state: accepted}
    A->>S: robots/robot_01/amr/status {state: done} (retained)
    S->>M: robots/robot_01/arm/task pick
    M->>S: .../arm/status accepted, done
    Note over S,M: navigate to the QC station, place the part on the belt (handover "load")
    S->>Q: robots/qc_01/scanner/task quality_check
    C->>Q: autonomous/product/Transformation {result: OK|NG, valid, cycle}
    Q->>S: .../scanner/status {state: done, result: {passed}}
    S-->>Op: scheduler/events qc_result, task_completed
    loop every heartbeat_s (5 s)
        A->>S: robots/robot_01/amr/state {online, ready, busy, battery} (retained)
    end
```

## 4. Client behaviour, agent by agent

The twelve points the integration checklist asks for, as the code implements them. "Prefix" means `MQTT_TOPIC_PREFIX`; QoS is the publisher's.

| | Task scheduler | Robot agent (TSA) | Reasoning agent | AMR scheduler link | Central Reasoning Agent | Manipulator `MqttLink` | Opta firmware | Operator app |
|---|---|---|---|---|---|---|---|---|
| **1 Connection** | host, port, user, password from `.env` / environment (`config.py`) | same | same | same scheme (`.env`) | environment `MQTT_BROKER_HOST`, `_PORT` (+ user, password) | `MQTT_BROKER_HOST` (default `localhost`), `MQTT_BROKER_PORT` | constants compiled into the sketch | constants in `MqttConfig` (`lib/main.dart`) |
| **2 Start-up** | `connect_async` + `loop_start` (`mqtt_common.start`); works if the broker is not up yet | same | same | same | `connect` + `loop_start`: raises if the broker is down at start, and the service's restart policy (systemd `Restart=on-failure`, Docker `unless-stopped`) starts it again | `connect` + `loop_start` | MQTT thread: Wi-Fi, then broker, retries every 5 s | connects after login |
| **3 Client ID** | `task_scheduler_service` (+ `-test`); one instance per host (lock file) | `agent_<robot>_<subsystem>` (+ suffix) | `reasoning_agent` (+ suffix) | `<agent>_<robot>_<subsystem>`; refuses to start if another agent's live heartbeat serves the same AMR | `central_reasoning_agent` (`MQTT_CLIENT_ID`; `central_reasoning_agent_twin` in the twin) | `pick_runner_<6 hex>` (random) | `opta-conveyor` | `flutter_operator_<milliseconds>` |
| **4 Subscriptions** | in `on_connect`, so they are renewed after every reconnect: instructions, commands, `robots/+/+/status`, `robots/+/+/state` | in `on_connect`: its task topic, sibling heartbeats it interlocks with | in `on_connect`: prompt, confirm | in `on_connect`: its task topic, arm heartbeat | in `on_connect`: prompt, `robots/+/+/status`, conveyor result | in `on_connect` and on demand | none (publishes only) | none (publishes only) |
| **5 Publishes** | tasks, cancels, events, status | status, heartbeat | feedback, instructions | status, heartbeat | tasks, reports, alerts, decisions, conveyor command | `manipulator/ready` | conveyor result | prompt |
| **6 Serialization** | `json.dumps` | `json.dumps` | `json.dumps` | `json.dumps` | `json.dumps` | `json.dumps` | JSON built with `snprintf` | plain UTF-8 text |
| **7 Deserialization** | `json.loads`, errors logged, message dropped | same; tested with non-JSON, invalid UTF-8, lists, strings | JSON or plain text | same as robot agent; tested (`test_garbage_does_not_break_the_link`) | one `try` around the handler: errors logged, message dropped | queue of payloads | – | – |
| **8 Validation** | instructions: `validation.validate_instruction` (known locations, reachable QC); stale statuses ignored by `(subtask_id, attempt)` | task needs string `subtask_id` and `action` and (new) an integer `attempt`; `type` task or cancel; expired tasks (`expires_at`) refused | LLM output validated before it becomes an instruction; confirmation flow | same as robot agent (integer `attempt` check added) | statuses matched to in-flight steps by `subtask_id`; unknown ones ignored | request IDs deduplicated | camera text parsed; anything not `x;y;theta;result` is NG | – |
| **9 QoS** | 1 (status snapshot: 0, retained) | 1; final status and heartbeat retained | 1 | 1; same retain rules | 1 | 1 | **0**, with a 16-entry send queue in the firmware | 1 (`atLeastOnce`) |
| **10 Connection loss** | marks robots offline when heartbeats stop or a will arrives | last will, retained: `{online: false, ready: false, detail: "agent connection lost (last will)"}` | no will | last will, as robot agent | no will (gap G11) | no will | results queued (16), belt keeps running | `onDisconnected` shows it |
| **11 Reconnection** | paho automatic, back-off 1–30 s; persistent session (`clean_session=False`) keeps QoS 1 messages queued at the broker | same | same | same | paho automatic (default back-off); clean session | paho automatic; clean session | every 5 s | `autoReconnect` |
| **12 Shutdown** | SIGTERM: publishes a last retained status `scheduler: "stopped"`, then disconnects (tested) | SIGTERM: cancels the running subtask, publishes `{online: false, detail: "agent stopped"}` retained, disconnects | Ctrl-C only; no SIGTERM handler (gap G12) | SIGTERM: like the robot agent | SIGTERM/SIGINT: stops the loop, disconnects | `close()` | – | disconnect on logout |

Measured on a real broker ([integration testing](MULTI_AGENT_INTEGRATION_TESTING.md)): after a broker restart all 11 clients of a scheduler-and-agents stack were connected again 0.95 s after the broker came back, and the job that was running finished without being executed twice.

## 5. Delivery guarantees at application level

MQTT QoS 1 means *at least once*: a message can arrive twice (after a reconnect, or when a publisher retries). The fleet does not rely on QoS for exactly-once execution:

- **Robot agents deduplicate by `(subtask_id, attempt)`.** A repeat of a finished task re-sends the stored result without moving; a repeat of the running one is acknowledged again; a different task while busy is refused (`busy with …`). Tested in TSA (`test_duplicate_task_delivery_executes_once`) and AMR (`test_duplicate_after_done_resends_the_result_without_moving`, `test_duplicate_while_running_is_acknowledged_again`).
- **Retries are new attempts.** The scheduler bumps `attempt` on a retry, so a late status of the old attempt cannot be taken for the new one.
- **Stale tasks are refused.** The scheduler sets `expires_at`; an agent that receives a task after it expired (for example from its persistent session after an outage) reports `failed: stale task` instead of moving.
- **Final states are retained** on `…/status`, so a scheduler that restarts sees results that arrived while it was down.
- **The Opta uses QoS 0** and keeps up to 16 results while the broker or Wi-Fi is down; a result can still be lost if the link breaks right after it was sent. The QC agent then times out (60 s) and the scheduler retries.

## 6. Loops and other hazards checked

| Hazard | How it is avoided | Checked by |
|---|---|---|
| Duplicate client IDs | IDs carry the robot and subsystem, a random suffix, or a timestamp; the scheduler holds a lock file; the AMR link refuses to start next to a live twin of itself. Exceptions: `opta-monitor` (CONV PC tool, fixed ID, gap G10) | live traffic test asserts that the scheduler's, the reasoning agent's and every robot agent's client IDs differ |
| Message loops | no program re-publishes on a topic it subscribes to; the GUI's statistics-only subscriptions are never re-broadcast | live traffic test: every topic seen has a contract and a known publisher |
| Invalid JSON, missing fields | caught and logged; nothing executes | resilience test sends non-JSON, invalid UTF-8, lists, strings, missing fields, unknown type, string attempt, expired task |
| Duplicate command execution | `(subtask_id, attempt)` deduplication | resilience test republishes identical bytes |
| Unhandled disconnects | automatic reconnect, wills, retained heartbeats | broker restart test (with and without persistence), bench restart |
| Blocking in callbacks | robot agents execute subtasks on a worker thread, and the reasoning agent hands prompts to a worker thread, so the network loop is never held up by a robot move or an LLM call | code review; heartbeats measured every 5.0 s by the bench while the twin ran |

## 7. Gaps found and what was done

Fixed (each fix has a test that fails without it):

| ID | Where | Problem | Fix |
|---|---|---|---|
| G1 | CRA `brain.py` | The CRA treated the robot agent's first status, `accepted`, as a failure. Against real robot agents every step was re-dispatched at once, refused as `busy`, and escalated after six tries. Found by running the CRA against the twin. | Only `done`, `failed` and `cancelled` end a step; `accepted`, `running` and `progress` are ignored. Test: `test_progress_states_are_not_failures`. |
| G5 | TSA `scheduler_service.py` | The status re-published after a `status` command lacked the `scheduler` field that the GUI and the health check read. | Field added. Test: `test_scheduler_service_status_messages_meet_the_contract`. |
| G6 | TSA `robot_agent.py`, AMR `scheduler_link.py` | A task whose `attempt` was not an integer (for example `"one"`) was executed; its status could not be matched by the scheduler, which would retry and run it again. | Such a task is logged and not executed. Tests in both repositories. |
| G16 | CRA `service.py` | The CRA read a JSON prompt's text only from `text`; the contract, the GUI and the smoke test send `prompt` (with `request_id`), so the whole JSON string reached the goal parser. | `prompt` is read too. Test: `test_service_reads_every_prompt_form`. |

Open, with a proposed solution (not changed, because each one changes behaviour towards the robots or adds a topic, which needs the owner's decision):

| ID | Where | Problem | Proposal |
|---|---|---|---|
| G2 | CRA `planner.py` | The CRA plans `navigate → pick → navigate → quality_check`. Task-Scheduler-Agent now plans conveyor QC stations as `… → place (handover load) → quality_check → pick (handover unload) → …`. Against the twin (and a real conveyor station) the part is never put on the belt, the QC waits 60 s for a result and fails. | Give the CRA planner the same conveyor branch as TSA `task_decomposer.py` when the QC location has a conveyor in `site.json`, or let the CRA hand jobs to the scheduler (`scheduler/instructions`) instead of planning steps itself. Then enable the CRA's twin job ([GitHub Actions architecture](GITHUB_ACTIONS_ARCHITECTURE.md#why-some-things-are-not-in-ci)). |
| G3 | CRA `brain.py` | On a step time-out the CRA sends a new attempt to the same robot without cancelling the old one; the robot is still busy, refuses, and every refusal counts as a failure, so the retry budget is spent within milliseconds. | Send `{"type": "cancel", "subtask_id": …}` for the timed-out attempt (the robot agents support it) and back off before re-dispatching; align the time-out with the agent's own limits (60 s QC wait). |
| G4 | CRA `models.Step.to_payload` | CRA tasks carry no `type`, `attempt`, `dispatched_at` or `expires_at`. Robot agents keep a persistent session, so a task queued while an agent was offline is executed whenever it arrives. | Add the four fields (optional in the contract, so nothing breaks): `attempt` from the `.aN` suffix, `expires_at` a few minutes ahead. |
| G7 | CRA | `conveyor/command` is published but nothing subscribes (the Opta sketches subscribe to nothing). | Decide whether the Opta should accept commands; that is a change of the hardware protocol. |
| G8 | MANIP | `manipulator/*` topics are not under the `sim/` namespace. | They are configurable (`MQTT_READY_TOPIC`, `MQTT_POSE_TOPIC`, `MQTT_STATUS_TOPIC`): set them with the prefix in test set-ups. |
| G9 | Opta | Results go out at QoS 0. | QoS 1 is supported by ArduinoMqttClient; changing it is a firmware change and needs approval. |
| G10 | CONV `python/mqtt_monitor.py` | Fixed client ID `opta-monitor`: two monitors disconnect each other. | Add a random suffix. |
| G11 | CRA | No last will and no heartbeat: nobody can see whether the CRA is alive. | A retained heartbeat with a will, like the robot agents' `…/state`, on a new topic such as `cra/state` (a new topic, so it needs approval). |
| G12 | TSA `reasoning_agent.py` | No SIGTERM handler. It runs as PID 1 in its container (exec-form command, no init), so it ignores `docker stop`'s SIGTERM and Docker kills it after the 10 s grace period, without a clean disconnect (measured with a handler-less Python process in the same image: 10.2 s). Harmless today (no retained state; its persistent session keeps queued prompts). | Handle SIGTERM like the scheduler. |
| G13 | twin broker | `persistence false`: retained heartbeats, final statuses and the scheduler snapshot are lost when the broker restarts. Heartbeats and the snapshot come back within 5 s. | For the site broker, persistence on is recommended so retained final statuses survive a broker restart; its configuration is not in the repositories. |
| G14 | CRA, MANIP, CONV | They create paho clients with callback API version 1, which paho-mqtt 2 reports as deprecated (a warning, it still works). | Move to `CallbackAPIVersion.VERSION2` like TSA and AMR when paho 1 support can be dropped. |
| G15 | Operator app | Sends plain text without `request_id` and does not subscribe to `hmi/feedback`, so the operator never sees what became of a prompt. | Send `{"prompt", "request_id"}` (both reasoning agents accept it now) and show `hmi/feedback`. |

A common message envelope (message ID, source, destination, timestamp, type, schema version) was considered; [message contracts § 7](MQTT_MESSAGE_CONTRACTS.md#7-a-common-envelope-proposal-only) explains why it is proposed as an optional, additive field set and not introduced now.
