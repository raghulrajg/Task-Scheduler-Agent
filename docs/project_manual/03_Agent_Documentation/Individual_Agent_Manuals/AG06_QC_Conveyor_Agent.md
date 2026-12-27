# AG06 — QC conveyor subsystem agent (`qc_01`)

| Item | Value |
|---|---|
| Kind | Subsystem agent: instance of [AG03](AG03_Robot_Agent_Framework.md) with the `conveyor_inspection` driver (main path) |
| Repository · files | Task-Scheduler-Agent · [`drivers/conveyor.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/conveyor.py) (342 lines) · [`agents/qc_01_conveyor.json`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/agents/qc_01_conveyor.json) · variants [`agents/qc_01_scanner.json`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/agents/qc_01_scanner.json) + [`drivers/mqtt_inspection.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/mqtt_inspection.py) + [`tools/scanner_bridge.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/scanner_bridge.py), and [`agents/qc_01_stand_in.json`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/agents/qc_01_stand_in.json) (`sim`) |
| Identity | `qc_01` / `scanner` |
| Runs on | the central server (it only needs the broker). In the twin it is Docker service `agent-qc`. |
| Device | Indirect: the [Opta firmware (AG07)](AG07_Conveyor_Opta_Firmware.md) publishes one verdict per part on `autonomous/product/Transformation`. The agent never talks to the Opta or the camera directly. |
| Status | `IMPLEMENTED` `NEEDS-HW-VALIDATION`. Tested with a simulated Opta (`tests/test_conveyor.py`, `tools/conveyor_sim.py`) and the twin, including the scenarios `belt_jam_fail_closed`, `camera_offline_fail_closed` and `camera_miss_seen_by_twin`. Never run with the real Opta. |

## A. Overview

**Purpose.** Answers the scheduler's `quality_check` step for a part on the conveyor with an explicit `{"pass": true|false}` verdict, without ever passing a doubtful part (decisions D7 and D8).

**Why correlation by time.** The Opta takes no request and echoes no request id: it publishes a verdict whenever a part passes the camera. The driver therefore takes the **first unused verdict received at or after `not_before`**, the moment the load step was dispatched ([L11–19](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/conveyor.py#L11-L19)). Verdicts are buffered as they arrive (600 s, 200 entries), so an early verdict is not lost.

**Fail-safe rules** ([L25–46](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/conveyor.py#L25-L46)):

| Situation | Result |
|---|---|
| `"valid": false` (the camera sent garbage) | NG (`invalid_is_fail`) |
| A verdict outside `pass_values` / `fail_values` | failed inspection |
| No result within `timeout_s` (60 s) | failed inspection; the scheduler retries, then escalates |
| A retained message | ignored |
| A verdict that may belong to another part: an earlier inspection ended without its verdict, or more than one result arrived for one part | **ambiguous**: the inspection fails. The retry of an ambiguous inspection fails too, so a human checks the part. |
| `age_ms` in the message | matched by inspection time instead of arrival time. The sketch does not send it yet (roadmap). |
| `reset_robot` for the station | forgets missing and buffered verdicts; send it only after a person has cleared the belt |

The verdict is reported only `exit_travel_s` (8 s, a placeholder margin) after it arrived. The Opta publishes while the part is still at S2, and the unload pick that follows must find it at S3.

```mermaid
flowchart LR
    classDef impl fill:#e6f4ea,stroke:#1e7b34,color:#0b3d1a
    classDef hw fill:#e3eefc,stroke:#1c4fa0,stroke-width:2px,color:#0d2a5c
    classDef store fill:#fffbe6,stroke:#8a7a00,color:#3d3600
    OPTA["Arduino Opta (AG07)<br/>+ SC3000 camera"]:::hw -->|"MQTT QoS 0<br/>autonomous/product/Transformation"| BUF[("verdict buffer<br/>600 s / 200")]:::store
    BUF --> DRV["ConveyorInspectionDriver<br/>_take · _ambiguous_result · _verdict"]:::impl
    S["Scheduler"]:::impl -->|"quality_check + not_before"| RA["robot_agent qc_01/scanner"]:::impl --> DRV
    DRV -->|"announce: qc/qc_01/request"| BUS["MQTT (dashboards, conveyor_sim)"]:::impl
    DRV -->|"done {pass: bool} after exit_travel_s"| RA
    EV["scheduler/events robot_reset"]:::impl --> DRV
```

*Figure: Conveyor QC verdict path.*

**Variants of the QC station.** Choose exactly one per station; see known issue 6 about `launch.py robot qc_01`.

| Config | Driver | Use |
|---|---|---|
| `qc_01_conveyor.json` | `conveyor_inspection` | **The deployment path**: verdicts from the Opta |
| `qc_01_scanner.json` | `mqtt_inspection` | A request/response scanner: `qc/<station>/request` → `tools/scanner_bridge.py` runs a program → `qc/<station>/result`. Implemented; not used on site. |
| `qc_01_stand_in.json` | `sim` (passes everything, `allow_sim_in_real_mode`) | Deliberate stand-in for tests. **It must never serve real jobs.** |

## B. Source mapping

| Element | Purpose |
|---|---|
| [`ConveyorInspectionDriver`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/conveyor.py#L90) | Config, constants `BUFFER_S` 600, `BUFFER_MAX` 200, `DUPLICATE_S` 5, `MEMORY` 100 ([L83–89](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/conveyor.py#L83-L89)) |
| [`_on_message`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/conveyor.py#L142) / [`add_result`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/conveyor.py#L164) | Buffers results; drops retained messages and duplicates (same cycle and raw text within 5 s) |
| [`reset`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/conveyor.py#L188) | Forgets missing and buffered verdicts after an operator reset |
| [`_take`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/conveyor.py#L200), [`_settle_debts`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/conveyor.py#L211), [`_ambiguous_result`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/conveyor.py#L232) | Correlation and ambiguity rules |
| [`execute`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/conveyor.py#L249) | Waits for a verdict until `timeout_s`; announces `qc/<station>/request` ([L259](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/conveyor.py#L259)); holds the result for `exit_travel_s` |
| [`_verdict`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/conveyor.py#L306) | Maps `result` to pass or fail |
| [`get_state`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/conveyor.py#L323) | Heartbeat |

<!-- BEGIN GENERATED: functions TSA:drivers/conveyor.py,TSA:drivers/mqtt_inspection.py,TSA:tools/scanner_bridge.py,TSA:tools/conveyor_sim.py -->
#### `drivers/conveyor.py`

342 lines · 1 classes, 16 methods, 0 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/conveyor.py) · agents: [AG06](AG06_QC_Conveyor_Agent.md) · status: Implemented · needs hardware validation

> Quality check on a CONVEYOR with a camera: the conveyor agent (github.com/raghulrajg/conveyor_agent -- Arduino Opta + Hikrobot SC3000) runs the part from the entry sensor S1 to the camera at S2, reads the camera's x;y;theta;result and publishes one MQTT message per part:


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| **class `ConveyorInspectionDriver`** | [90–342](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/conveyor.py#L90-L342) | bases: Driver |  |  |  |  |
| `ConveyorInspectionDriver.__init__` | [93–128](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/conveyor.py#L93-L128) | `(cfg: Dict[str, Any], clock=time.time)` |  |  | `config.py:topic`, `mqtt_common.py:make_client`, `mqtt_common.py:guarded`, `mqtt_common.py:start` |  |
| `ConveyorInspectionDriver._on_connect` | [131–137](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/conveyor.py#L131-L137) | `(client, userdata, flags, reason_code, properties)` |  |  |  | `subscribe [(self.result_topic, 1), (self.event_topic, 1)]` |
| `ConveyorInspectionDriver._on_disconnect` | [139–140](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/conveyor.py#L139-L140) | `(client, userdata, flags, reason_code, properties)` |  |  |  |  |
| `ConveyorInspectionDriver._on_message` | [142–162](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/conveyor.py#L142-L162) | `(client, userdata, msg)` |  |  | `ConveyorInspectionDriver.reset`, `ConveyorInspectionDriver.add_result` |  |
| `ConveyorInspectionDriver.add_result` | [164–186](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/conveyor.py#L164-L186) | `(payload: Dict[str, Any], t: Optional[float]=None)` | `bool` | Store one conveyor result (t = arrival time). |  |  |
| `ConveyorInspectionDriver.reset` | [188–198](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/conveyor.py#L188-L198) | `()` | `None` | The operator cleared the belt and reset the station: forget verdicts still owed or buffered, so the next part starts clean. |  |  |
| `ConveyorInspectionDriver._take` | [200–206](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/conveyor.py#L200-L206) | `(since: float)` | `Optional[Dict[str, Any]]` | First unused result inspected at or after `since` (self._cond held). |  |  |
| `ConveyorInspectionDriver._unused_since` | [208–209](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/conveyor.py#L208-L209) | `(since: float)` | `int` |  |  |  |
| `ConveyorInspectionDriver._settle_debts` | [211–225](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/conveyor.py#L211-L225) | `(since: float)` | `None` | A result from BEFORE this part was loaded, but after an earlier part whose inspection ended without a verdict was loaded, is that earlier part's late verdict: it pays the debt (se… |  |  |
| `ConveyorInspectionDriver._remember` | [227–230](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/conveyor.py#L227-L230) | `(store: 'OrderedDict', key: str, value)` | `None` |  |  |  |
| `ConveyorInspectionDriver._ambiguous_result` | [232–241](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/conveyor.py#L232-L241) | `(sid: str, since: float, why: str)` | `Dict[str, Any]` | Fail closed: discard every candidate verdict (self._cond held). | `ConveyorInspectionDriver._remember`, `drivers/base.py:failed` |  |
| `ConveyorInspectionDriver._startup_wait` | [243–246](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/conveyor.py#L243-L246) | `(window: float=5.0)` | `None` |  |  |  |
| `ConveyorInspectionDriver.execute` | [249–304](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/conveyor.py#L249-L304) | `(subtask: Dict[str, Any], cancel: threading.Event)` | `Dict[str, Any]` |  | `ConveyorInspectionDriver._startup_wait`, `drivers/base.py:failed`, `ConveyorInspectionDriver._settle_debts`, `ConveyorInspectionDriver._take`, `ConveyorInspectionDriver._ambiguous_result`, `ConveyorInspectionDriver._remember`, `drivers/base.py:cancelled`, `ConveyorInspectionDriver._unused_since` (+1) | `publish self.request_topic` |
| `ConveyorInspectionDriver._verdict` | [306–321](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/conveyor.py#L306-L321) | `(entry: Dict[str, Any], start: float)` | `Dict[str, Any]` |  | `drivers/base.py:done`, `drivers/base.py:failed`, `drivers/util.py:dig`, `drivers/util.py:matches` |  |
| `ConveyorInspectionDriver.get_state` | [323–338](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/conveyor.py#L323-L338) | `()` | `Dict[str, Any]` |  | `ConveyorInspectionDriver._startup_wait`, `drivers/base.py:robot_state` |  |
| `ConveyorInspectionDriver.close` | [340–342](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/conveyor.py#L340-L342) | `()` | `None` |  | `mqtt_common.py:stop` |  |

#### `drivers/mqtt_inspection.py`

180 lines · 1 classes, 9 methods, 0 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/mqtt_inspection.py) · agents: [AG06](AG06_QC_Conveyor_Agent.md) · status: Implemented · not used on site

> Quality-check station that talks MQTT only (no TCP/HTTP to the camera). The agent and the scanner exchange messages through the same EMQX broker:


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| **class `MqttInspectionDriver`** | [48–180](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/mqtt_inspection.py#L48-L180) | bases: Driver |  |  |  |  |
| `MqttInspectionDriver.__init__` | [51–77](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/mqtt_inspection.py#L51-L77) | `(cfg: Dict[str, Any])` |  |  | `config.py:topic`, `mqtt_common.py:make_client`, `mqtt_common.py:guarded`, `mqtt_common.py:start` |  |
| `MqttInspectionDriver._on_connect` | [80–88](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/mqtt_inspection.py#L80-L88) | `(client, userdata, flags, reason_code, properties)` |  |  |  | `subscribe subs` |
| `MqttInspectionDriver._on_disconnect` | [90–91](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/mqtt_inspection.py#L90-L91) | `(client, userdata, flags, reason_code, properties)` |  |  |  |  |
| `MqttInspectionDriver._on_message` | [93–113](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/mqtt_inspection.py#L93-L113) | `(client, userdata, msg)` |  |  |  |  |
| `MqttInspectionDriver._startup_wait` | [115–120](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/mqtt_inspection.py#L115-L120) | `(window: float=5.0)` | `None` | Right after start-up (e.g. |  |  |
| `MqttInspectionDriver.execute` | [123–156](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/mqtt_inspection.py#L123-L156) | `(subtask: Dict[str, Any], cancel: threading.Event)` | `Dict[str, Any]` |  | `MqttInspectionDriver._startup_wait`, `drivers/base.py:failed`, `drivers/base.py:cancelled`, `MqttInspectionDriver._health_problem`, `drivers/util.py:dig`, `drivers/util.py:matches`, `drivers/base.py:done` | `publish self.request_topic` |
| `MqttInspectionDriver._health_problem` | [158–171](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/mqtt_inspection.py#L158-L171) | `()` | `Optional[str]` |  |  |  |
| `MqttInspectionDriver.get_state` | [173–176](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/mqtt_inspection.py#L173-L176) | `()` | `Dict[str, Any]` |  | `MqttInspectionDriver._startup_wait`, `MqttInspectionDriver._health_problem`, `drivers/base.py:robot_state` |  |
| `MqttInspectionDriver.close` | [178–180](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/mqtt_inspection.py#L178-L180) | `()` | `None` |  | `mqtt_common.py:stop` |  |

#### `tools/scanner_bridge.py`

147 lines · 0 classes, 0 methods, 3 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/scanner_bridge.py) · agents: [AG16](AG16_Launcher_and_Operator_Tools.md), [AG06](AG06_QC_Conveyor_Agent.md) · status: Implemented · not used on site

> Runs on the vision / scanner PC. Connects the camera to the fleet over MQTT only: it answers inspection requests from the QC agent.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `inspect` | [44–50](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/scanner_bridge.py#L44-L50) | `(request: dict)` | `dict` | Put your camera code here. |  |  |
| `run_command` | [53–71](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/scanner_bridge.py#L53-L71) | `(command: str, request: dict, timeout: float)` | `dict` |  |  |  |
| `main` | [74–143](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/scanner_bridge.py#L74-L143) | `()` |  |  | `config.py:topic`, `config.py:describe_mode`, `mqtt_common.py:make_client`, `run_command`, `inspect`, `mqtt_common.py:connected_ok`, `mqtt_common.py:start`, `mqtt_common.py:guarded` (+1) | `publish hb_t`<br>`publish res_t`<br>`subscribe req_t` |

#### `tools/conveyor_sim.py`

131 lines · 0 classes, 0 methods, 2 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/conveyor_sim.py) · agents: [AG16](AG16_Launcher_and_Operator_Tools.md), [AG06](AG06_QC_Conveyor_Agent.md) · status: Tool · implemented

> Simulated conveyor agent (Arduino Opta + camera) for TEST mode. Publishes results in exactly the Opta's format on the conveyor topic, so the real conveyor_inspection driver (agents/qc_01_conveyor.json) can be tested end to end without the belt:


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `opta_payload` | [44–52](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/conveyor_sim.py#L44-L52) | `(cycle: int, ok: bool, valid: bool=True, raw: str='')` | `dict` | The JSON the Opta publishes (see publishResult() in the conveyor_agent sketch). |  |  |
| `main` | [55–127](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/conveyor_sim.py#L55-L127) | `()` |  |  | `config.py:topic`, `config.py:describe_mode`, `mqtt_common.py:make_client`, `opta_payload`, `mqtt_common.py:connected_ok`, `mqtt_common.py:start`, `mqtt_common.py:guarded`, `mqtt_common.py:stop` | `publish result_topic`<br>`subscribe request_topic` |
<!-- END GENERATED -->

## C. Execution workflow

1. **Start.** The agent subscribes to `autonomous/product/Transformation`; in TEST mode, with `namespaced: true`, the topic is `sim/autonomous/product/Transformation`. Buffering starts immediately.
2. **Load step.** The carrier places the part on the belt at S1. The scheduler dispatches the QC step with `not_before` set to the dispatch time of the load step.
3. **Inspection.** The driver waits for the first unused verdict whose arrival is at or after `not_before − clock_skew_s` (2 s). It fails on a timeout or on ambiguity.
4. **Exit travel.** The driver waits `exit_travel_s`, then returns `done({"pass": true|false, …})`.
5. **Branch.** The scheduler routes on `pass` (only `true` counts as success) and dispatches the unload `pick` at the belt exit.
6. **Errors.** If a job ends with its part possibly on the belt, the scheduler puts `qc_01` in `error`. Nothing is loaded until a person clears the belt and sends `reset_robot qc_01`.

```mermaid
sequenceDiagram
    autonumber
    participant S as Scheduler
    participant C as Carrier (arm)
    participant Q as QC agent (conveyor_inspection)
    participant O as Opta + SC3000
    S->>C: place (handover=load) at quality_station
    C-->>S: done (part on belt at S1)
    S->>Q: quality_check not_before = load dispatch time
    O->>O: S1 → run → S2 settle → camera result
    O-->>Q: autonomous/product/Transformation {result:"OK"|"NG", valid, cycle, raw}
    Q->>Q: first unused verdict ≥ not_before, not ambiguous
    Q->>Q: wait exit_travel_s (part reaches S3)
    Q-->>S: done {pass:true|false}
    S->>C: pick (handover=unload) at belt exit
```

*Figure: Conveyor inspection hand-over.*

## D. Communication

| Topic | Direction | QoS | Payload |
|---|---|---|---|
| `autonomous/product/Transformation` (TEST: `sim/…`) | subscribe | Opta publishes QoS 0 | `{"x","y","theta","result":"OK"\|"NG","valid":bool,"cycle":int,"raw":str}` |
| `qc/qc_01/request` | publish (`announce: true`) | 1 | `{request_id:"<subtask>#<attempt>", subtask_id, product, station, ts}` for dashboards and `conveyor_sim.py` |
| `scheduler/events` (`robot_reset`) | subscribe | 1 | operator reset of the station |
| `robots/qc_01/scanner/*` | task/status/state | 1 | robot-agent contract |

Timing rule from the config comment: keep `timeout_s + exit_travel_s` below `site.json` `timeouts_s.quality_check` (90 s). The values today are 60 + 8 = 68 s.

## E. Commands

| Purpose | Command | Source / verification |
|---|---|---|
| Start the QC agent (REAL, central server) | `python3 launch.py agents agents/qc_01_conveyor.json` | README L311 `FROM-DOCS` |
| Linux service | `sudo systemctl enable --now robot-fleet-agent@qc_01_conveyor` | README L397 `FROM-DOCS` |
| TEST mode with a simulated Opta | `python3 launch.py test --conveyor` | `launch.py test --help` `VERIFIED` |
| Simulated Opta alone | `python3 tools/conveyor_sim.py --test` (flags: `--station`, `--topic`, `--pass-rate`, `--delay`, `--manual`) | `tsa-conveyor-sim-help` `VERIFIED` |
| Scanner variant | `python3 launch.py scanner qc_01 --command "<inspection program>"` · testing only: `python3 launch.py scanner qc_01 --simulate 0.9 --test` | README L365; `--simulate` from the `launch.py` parser L440 `FROM-DOCS` |
| Watch Opta verdicts (twin) | `docker compose exec broker mosquitto_sub -t 'sim/autonomous/product/Transformation' -v` | `FROM-CONFIG`, not run (topic from the conveyor driver; the broker image has `mosquitto_sub`) |
| Watch Opta verdicts (plant) | `python python/mqtt_monitor.py` in the conveyor_agent repo. Note: this script contains hard-coded broker credentials (see [Maintenance Guide](../../11_Developer_Reference/Maintenance_Guide.md)). | conveyor README L194 `FROM-DOCS` `NEEDS-HW` |
| Reset after clearing the belt | `python3 tools/fleetctl.py reset qc_01` | `tools/fleetctl.py` `FROM-DOCS` |
| Unit tests | `python3 -m pytest -q tests/test_conveyor.py` | broker-dependent parts skip without a broker |
| Twin faults | GUI: Jam belt, Camera offline, Next = OK / NG / garbage, Opta RESET, Clear belt | Jam belt and Camera offline `TESTED-SIM` (scenarios `belt_jam_fail_closed`, `camera_offline_fail_closed`, 2026-12-18); Next = OK / NG / garbage, Opta RESET and Clear belt are `IMPLEMENTED` in `TwinEngine.control` but were not exercised in this work |

## Status, limitations and open points

- **Placeholder `exit_travel_s`.** The S2→S3 travel time has not been measured (8 s is a placeholder margin).
- **No `age_ms` yet.** The Opta sketch does not send it, so a verdict flushed late from the Opta's offline queue can only be caught by the ambiguity rules.
- **Multi-product switch only on branches.** On TSA PR #2, `switch_ok: false` still routes on the verdict (known issue 1, major). It must fail closed before merge.
- **Unverified Wi-Fi path.** Whether the Opta's Wi-Fi can reach the site broker (address in `.env`) is unconfirmed (blocker C6).
