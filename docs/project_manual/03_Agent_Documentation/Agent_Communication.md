# 3.2 Agent communication

All agent-to-agent traffic goes through the MQTT broker; direct links exist only between a driver and its device. Topics are base names: in TEST mode every TSA topic gets the `sim/` prefix (see [Communication architecture](../02_System_Architecture/Communication_Architecture.md)).

## Who sends what to whom

Rows send, columns receive. Empty cells: no direct traffic.

| From ↓ / To → | AG01 Reasoning | AG02 Scheduler | AG03–06 subsystem agents | AG07 Opta | AG08 CRA | AG12 Twin | AG13 GUI | AG14 Recorder |
|---|---|---|---|---|---|---|---|---|
| **AG13 GUI** | `hmi/user_prompt`, `hmi/confirm` | `scheduler/instructions`, `scheduler/commands` | | | `hmi/user_prompt` | `twin/control` | — | (all topics) |
| **AG17 App** | `hmi/user_prompt` | | | | `hmi/user_prompt` | | | (all topics) |
| **AG16 fleetctl** | `hmi/user_prompt` (`prompt`), `hmi/confirm` (`confirm`, `reject`) | `scheduler/instructions`, `scheduler/commands` | | | | | | (all topics) |
| **AG01 Reasoning** | — | `scheduler/instructions` | | | | | `hmi/feedback` | (all topics) |
| **AG02 Scheduler** | | — | `robots/<id>/<sub>/task` | | | | `scheduler/events`, `scheduler/status` | (all topics) |
| **AG03–06 agents** | | `robots/<id>/<sub>/status`, `…/state` | `…/state` (sibling interlocks) | | `robots/<id>/<sub>/status` | device protocols in TEST mode | `…/status`, `…/state` | (all topics) |
| **AG06 QC agent** | | | | | | | `qc/qc_01/request` | (all topics) |
| **AG07 Opta** | | | `autonomous/product/Transformation` → AG06 | — | `autonomous/product/Transformation` | | `autonomous/product/Transformation` | (all topics) |
| **AG08 CRA** | | | `robots/<id>/<sub>/task` | `conveyor/command` (**not subscribed** by the firmware) | — | | `cra/reports`, `cra/alerts`, `cra/decisions` | (all topics) |
| **AG12 Twin** | | | emulated ONIX, Dobot and Opta responses | (emulates it) | | — | `twin/state`, `twin/events`, `twin/links`, `twin/info` | (all topics) |

"(all topics)" in the recorder column means TEST mode, where it subscribes to everything under `sim/`; in REAL mode it records only `robots/#`, `scheduler/#`, `hmi/#` and `autonomous/#`. It never publishes (decision D26). The manipulator agent (AG10) and its vision PC use their own `manipulator/*` topics and talk to no other agent; the VLA controller (AG11) uses no MQTT at all.

## Communication by agent

| Agent | Subscribes | Publishes | Other links |
|---|---|---|---|
| AG01 Reasoning | `hmi/user_prompt`, `hmi/confirm` (if confirmation on) | `hmi/feedback`, `scheduler/instructions` | HTTP to Ollama |
| AG02 Scheduler | `scheduler/instructions`, `scheduler/commands`, `robots/+/+/status`, `robots/+/+/state` | `robots/<id>/<sub>/task`, `scheduler/events`, `scheduler/status` (retained) | — |
| AG03 framework | `robots/<id>/<sub>/task`, sibling `robots/<id>/+/state` | `robots/<id>/<sub>/status`, `robots/<id>/<sub>/state` (retained, last will) | driver-specific |
| AG04 AMR | as AG03 | as AG03 | ONIX HTTP 3000, WebSocket 4000/7000 |
| AG05 Arm | as AG03 + the base's state for the `at_location` interlock | as AG03 | Dobot TCP 29999 |
| AG06 QC | as AG03 + `autonomous/product/Transformation`, `scheduler/events` | as AG03 + `qc/qc_01/request` | — |
| AG07 Opta | — (the sketches do not subscribe) | `autonomous/product/Transformation` (QoS 0) | camera TCP 8000; USB serial commands |
| AG08 CRA | `hmi/user_prompt`, `robots/+/+/status`, `autonomous/product/Transformation` | `robots/<id>/<sub>/task`, `conveyor/command`, `cra/reports`, `cra/alerts`, `cra/decisions` | HTTP to Ollama |
| AG09 scheduler link | `robots/<id>/amr/task`, retained AMR state (to detect another agent) | `robots/<id>/amr/status`, `robots/<id>/amr/state` | ONIX ports 3000, 4000, 7000, 8765, 8900 |
| AG10 Manipulator | `manipulator/object_pose` (arm side); `manipulator/ready` (vision side) | `manipulator/ready`, `manipulator/status`; `manipulator/object_pose` | Dobot 29999; gripper RS-485; RealSense |
| AG11 VLA | — | — | Dobot 29999 (30004 disabled in `cell.yaml`) |
| AG12 Twin | `twin/control` | `twin/*`, emulated Opta verdicts | serves 3000, 4000, 7000, 29999, 30004 |
| AG13 GUI | see [server L94–102](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L94-L102) | `hmi/user_prompt`, `hmi/confirm`, `scheduler/instructions`, `scheduler/commands`, `twin/control` | HTTP/SSE to browsers (8080) |
| AG14 Recorder | TEST: `#` under `sim/`; REAL: `robots/#`, `scheduler/#`, `hmi/#`, `autonomous/#` ([recorder L76](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/recorder/recorder.py#L76), [L294](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/recorder/recorder.py#L294)); `RECORDER_TOPICS` overrides | nothing | SQLite |
| AG17 App | nothing | `hmi/user_prompt` (QoS 1, plain text) | — |

## Message exchange for one step

```mermaid
sequenceDiagram
    autonumber
    participant SCH as AG02 Scheduler
    participant BRK as Broker
    participant AG as Subsystem agent (AG03)
    participant DRV as Driver
    participant DEV as Device or twin
    SCH->>BRK: robots/robot_01/amr/task {type: task, subtask_id, attempt, action: navigate, target, expires_at}
    BRK->>AG: deliver (QoS 1, persistent session)
    AG->>AG: duplicate? stale? busy? interlocks?
    AG->>BRK: robots/robot_01/amr/status {state: accepted}
    BRK->>SCH: accepted (stops the 30 s accept timer)
    AG->>BRK: robots/robot_01/amr/state {busy: true, current: …} (retained)
    AG->>DRV: execute(action, target)
    DRV->>DEV: device commands (HTTP / WS / TCP)
    DEV-->>DRV: progress, pose, errors
    DRV-->>AG: result or error
    AG->>BRK: robots/robot_01/amr/state {busy: false} (heartbeat refreshed first)
    AG->>BRK: robots/robot_01/amr/status {state: done | failed, result | error} (retained)
    BRK->>SCH: terminal status → _on_done or _on_failure
```

*Figure: Message exchange between the scheduler and one subsystem agent (robot_agent.py, scheduler.py).*

## Known communication gaps

| Gap | Effect | Reference |
|---|---|---|
| CRA treats `accepted` as a failure | CRA cannot drive the TSA robot agents unchanged | [AG08](Individual_Agent_Manuals/AG08_Central_Reasoning_Agent.md) |
| GUI sends `{"prompt"}`; CRA reads plain text or `{"text"}` | prompts from the GUI are not understood by the CRA | [Discrepancies](../13_Appendices/Discrepancies.md) |
| CRA does not subscribe to heartbeats | it cannot see e-stop, battery or offline robots | [`service.py` L64–65](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/service.py#L64-L65) |
| `conveyor/command` has no subscriber | CRA conveyor actions have no effect | [AG08](Individual_Agent_Manuals/AG08_Central_Reasoning_Agent.md) |
| Mobile app does not subscribe | it cannot show feedback or confirm jobs when `REQUIRE_CONFIRMATION=1` | [AG17](Individual_Agent_Manuals/AG17_Operator_Mobile_App.md) |
| The Opta sends no request id | the conveyor driver must match verdicts by time (`not_before`, `lookback_s`) | decision D8 |
| Manipulator and VLA programs use no scheduler topics | they cannot be orchestrated | [AG10](Individual_Agent_Manuals/AG10_Manipulator_Agent.md), [AG11](Individual_Agent_Manuals/AG11_Nova2_VLA_Controller.md) |
