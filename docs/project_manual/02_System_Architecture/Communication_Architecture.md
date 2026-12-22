# 2.3 Communication architecture

## Protocols

| Link | Protocol | Port | Used by | Status |
|---|---|---|---|---|
| Agent ↔ agent | MQTT over TCP (paho-mqtt 2.x client; protocol not set, so MQTT 3.1.1; optional TLS via `MQTT_TLS`) | 1883 | every agent, GUI, recorder, Opta, phone app | `IMPLEMENTED` `TESTED-SIM` |
| Twin broker mount point | MQTT listener with `mount_point sim/` | 1884 | Central Reasoning Agent inside the twin | `IMPLEMENTED` |
| Browser ↔ broker | MQTT over WebSocket | 9001 | listener present in `simulation/mosquitto/mosquitto.conf`; the GUI itself uses HTTP + Server-Sent Events | `IMPLEMENTED` |
| Reasoning ↔ LLM | HTTP `POST /api/generate` | 11434 | Reasoning Agent, CRA goal parser | `IMPLEMENTED` |
| Driver ↔ ONIX AMR | HTTP REST + WebSocket | 3000 (HTTP), 4000 and 7000 (WebSocket) | `drivers/onix.py`, amr-agent | `IMPLEMENTED`; emulated by the twin |
| Driver ↔ Dobot Nova 2 | TCP text protocol (dashboard, V4) | 29999 | `drivers/dobot.py`, manipulator, VLA | `IMPLEMENTED`; emulated by the twin |
| Dobot real-time feedback | TCP binary, 1440-byte frames every 8 ms | 30004 | VLA parser (disabled in `cell.yaml`); emulated by the twin | `IMPLEMENTED` (emulation `TESTED-SIM`) |
| Opta ↔ SC3000 camera | TCP | 8000 | Opta sketches (client or server variant) | `PHYSICAL-HW` |
| Opta ↔ broker | MQTT over Wi-Fi, QoS 0, queue of 16 | 1883 | Opta sketches | `PHYSICAL-HW` |
| Gripper | RS-485, 1 000 000 baud (Feetech) | serial | manipulator `gripper.py` | `NEEDS-HW-VALIDATION` |
| GUI ↔ browser | HTTP + Server-Sent Events (`/api/events`) | 8080 | `simulation/gui/server.py` | `TESTED-SIM` |

## Topic namespace and run modes

[`config.topic(name)`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/config.py#L55-L57) prefixes every base topic with `TOPIC_PREFIX`: empty in REAL mode, `sim/` in TEST mode ([L36–51](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/config.py#L36-L51)). TEST mode refuses to start without a prefix, and every client id gets a `-test` suffix. Real and test traffic can therefore share one broker without seeing each other (decision D15). The digital twin runs entirely in TEST mode; the Central Reasoning Agent, which has no prefix setting, reaches the same namespace through the broker's 1884 listener (`mount_point sim/`).

```mermaid
flowchart LR
    classDef impl fill:#e6f4ea,stroke:#1e7b34,color:#0b3d1a
    classDef partial fill:#fff4e0,stroke:#b26a00,color:#4a2c00
    classDef hw fill:#e3eefc,stroke:#1c4fa0,stroke-width:2px,color:#0d2a5c
    classDef sim fill:#f1e8fb,stroke:#6b3fa0,color:#2e1452
    ROOT(("prefix<br/>'' REAL · 'sim/' TEST"))
    ROOT --> HMI["hmi/"]:::impl
    HMI --> H1["user_prompt"]:::impl
    HMI --> H2["feedback"]:::impl
    HMI --> H3["confirm"]:::impl
    ROOT --> SCH["scheduler/"]:::impl
    SCH --> S1["instructions"]:::impl
    SCH --> S2["commands"]:::impl
    SCH --> S3["events"]:::impl
    SCH --> S4["status (retained)"]:::impl
    ROOT --> ROB["robots/&lt;id&gt;/&lt;sub&gt;/"]:::impl
    ROB --> R1["task"]:::impl
    ROB --> R2["status (terminal retained)"]:::impl
    ROB --> R3["state (retained, last will)"]:::impl
    ROOT --> AP["autonomous/product/Transformation<br/>(Opta, QoS 0)"]:::hw
    ROOT --> QC["qc/&lt;station&gt;/request"]:::impl
    ROOT --> TW["twin/ state · events · links · info · control"]:::sim
    ROOT --> CR["cra/ reports · alerts · decisions"]:::partial
    ROOT --> CC["conveyor/command<br/>(no subscriber)"]:::partial
    M(("no prefix")) --> MA["manipulator/ ready · object_pose · status"]:::partial
```

*Figure: MQTT topic tree. `manipulator/*` topics are separate from the TSA namespace and do not take the `sim/` prefix.*

## Topic reference

| Topic (base name) | Publisher(s) | Subscriber(s) | QoS · retain | Payload (summary) |
|---|---|---|---|---|
| `hmi/user_prompt` | GUI ([server L405](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L405)), mobile app, `fleetctl prompt` | Reasoning Agent; CRA | 1 | text, or `{"prompt", "request_id"}`; the CRA reads text or `{"text"}` (see [Discrepancies](../13_Appendices/Discrepancies.md)) |
| `hmi/feedback` | Reasoning Agent | GUI, `fleetctl` (prompt, confirm, reject) | 1 | `{request_id, ts, ok, instruction?, needs_confirmation?, error?, …}` |
| `hmi/confirm` | GUI ([L411](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L411)); `fleetctl confirm` / `reject` | Reasoning Agent (only when confirmation is on) | 1 | `{request_id, confirm: bool}` |
| `scheduler/instructions` | Reasoning Agent; GUI job form ([L418](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L418)); `fleetctl submit`; `manual_runner.py` | Task Scheduler | 1 | `{product, source, quality_check, success_dest, fail_dest, request_id?}` |
| `scheduler/commands` | GUI ([L423](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L423)); `fleetctl` | Task Scheduler | 1 | `cancel_task`, `reset_robot`, `set_maintenance`, `status` |
| `scheduler/events` | Task Scheduler | GUI, conveyor driver (`robot_reset`), recorder, `fleetctl watch` | 1 | task lifecycle and QC events |
| `scheduler/status` | Task Scheduler, every 5 s | GUI, health check, `fleetctl status` | retained | fleet snapshot with `"scheduler": "running"`/`"stopped"` |
| `robots/<id>/<sub>/task` | Task Scheduler or CRA | the subsystem agent | 1, persistent session | `{"type": "task", subtask_id, attempt, action, …}` or `{"type": "cancel", …}` |
| `robots/<id>/<sub>/status` | subsystem agent | orchestrator, GUI, recorder | 1, terminal states retained | `{subtask_id, attempt, state, result?, error?}` |
| `robots/<id>/<sub>/state` | subsystem agent, every `heartbeat_s` (5 s) | Task Scheduler, sibling agents, GUI, health check | 1, retained, last will `online: false` | `{online, ready, estop, battery, busy, current, ts, …}` |
| `autonomous/product/Transformation` | Opta (real) or twin (emulated) | conveyor driver, CRA, GUI | 0 | `{x, y, theta, result: "OK"/"NG", valid, cycle, raw}` |
| `qc/<station>/request` | conveyor driver (`announce: true`) | GUI, `conveyor_sim.py` | 1 | `{request_id, subtask_id, product, station, ts}` |
| `twin/state` · `twin/events` · `twin/links` · `twin/info` | digital twin (5 Hz state, 0.5 Hz links) | GUI, recorder | 0; `info` 1 retained ([engine L140–145](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/engine.py#L140-L145), [L265–271](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/engine.py#L265-L271)) | world snapshot, plant events, interface connections, noise settings |
| `twin/control` | GUI ([L428](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L428)), scenario runner | digital twin | 1 | `{"cmd": …}`: 18 commands, see [AG12](../03_Agent_Documentation/Individual_Agent_Manuals/AG12_Digital_Twin_Engine.md) |
| `cra/reports` · `cra/alerts` · `cra/decisions` | CRA | GUI | 1 | `{t, kind, …}` |
| `conveyor/command` | CRA | **nobody** (no firmware or agent subscribes) | 1 | conveyor actions |
| `manipulator/ready` | Manipulator Agent | vision PC | 1 | `{request_id, joints, stamp}` |
| `manipulator/object_pose` | vision PC | Manipulator Agent | 1 | `{request_id, T_camera_object (4×4), object, …}` |
| `manipulator/status` | Manipulator Agent | anyone | 1 | `{request_id, state, detail, stamp}` |

The GUI's full subscription list is at [`server.py` L94–102](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L94-L102); the CRA's is at [`service.py` L64–65](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/service.py#L64-L65). Note that the CRA does **not** subscribe to `robots/+/+/state`, so it does not see heartbeats, e-stops or battery; it uses the static fleet file (`FLEET_PATH`).

## Reliability mechanisms

| Mechanism | Purpose | Where |
|---|---|---|
| QoS 1 + persistent sessions for task topics | A task is not lost when an agent reconnects | [`make_client`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/mqtt_common.py#L58-L80) |
| De-duplication on `(subtask_id, attempt)`; last 500 results cached | QoS 1 delivers at least once | robot agent `RESULT_CACHE` |
| Retained heartbeat with last will | A crashed agent shows `online: false` at once | `will_set(..., retain=True)`, [`mqtt_common.py` L73–74](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/mqtt_common.py#L73-L74) |
| Heartbeat staleness (15 s) | A silent agent is not allocated | `robot_registry.health_problem` |
| `expires_at` + clock-skew tolerance | A task delivered late is refused | robot agent |
| Retained terminal status | The scheduler learns the result after its own restart | robot agent |
| Opta queue (16 messages, QoS 0) | The belt never waits for the network (D17) | Opta sketches |

## Security of the transport

- The twin's Mosquitto broker is **anonymous** (`allow_anonymous true`) and its ports are bound to `127.0.0.1` by default (`BROKER_BIND`), decision D23.
- The plant broker (EMQX) uses user name and password from `.env`; ACL examples are in `deploy/emqx/acl.conf.example` and `deploy/mosquitto/acl.example` (known issue 7 lists their gaps).
- TLS is optional (`MQTT_TLS`, used by the mirror compose). Whether the plant broker uses TLS is not recorded.
- Several repositories contain hard-coded credentials; see [Maintenance guide](../11_Developer_Reference/Maintenance_Guide.md#credentials-found-in-the-repositories).
