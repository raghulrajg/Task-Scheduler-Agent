# AG05 — Arm subsystem agent (Dobot Nova 2)

| Item | Value |
|---|---|
| Kind | Subsystem agent: instance of [AG03](AG03_Robot_Agent_Framework.md) with the `dobot` driver |
| Repository · files | Task-Scheduler-Agent · [`drivers/dobot.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/dobot.py) (338 lines) · [`agents/robot_01_arm.json`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/agents/robot_01_arm.json) · [`tools/dobot_console.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/dobot_console.py) |
| Identity | `robot_01` / `arm` |
| Runs on | the robot PC, which needs a link to the controller (`<controller address>` in the config, **unverified**). In the twin it is Docker service `agent-arm`, connected to the twin's dashboard emulator on port 29999. |
| Device | Dobot Nova 2 controller, TCP/IP remote control, dashboard port 29999 (`protocol: "v4"`, DobotStudio Pro 4.x) |
| Status | `IMPLEMENTED` `BLOCKED`. Tested against a fake controller (`tests/fake_dobot.py`) and the twin. On the plant it cannot start: `travel_joints` is a placeholder string, so the driver raises at start-up, and none of the five DobotStudio Pro projects exist. |

## A. Overview

**Purpose.** Executes `pick` and `place` steps by running one **DobotStudio Pro project** per (action, location) and supervising it through `RobotMode()`. The design reason, quoted from the docstring: "the approach, grasp, gripper check and (on a mobile base) visual/marker re-localisation belong in a project that is taught and tested in DobotStudio Pro" ([L8–11](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/dobot.py#L8-L11), decision D10).

**Responsibilities**

1. **Map the step to a project.** For example, `pick` at `manufacturing_1` runs `pick_manufacturing_1`, and `place` at `quality_station` runs `place_conveyor_entry`.
2. **Take control.** Request control (firmware 4.6 and later), check that the arm is enabled (`auto_enable` is false, so the driver never enables it unasked) and check the alarms.
3. **Run the project.** Clear output register 0, start the project with `RunScript`, poll `RobotMode()` every 0.25 s until it leaves RUNNING, and read register 0: 1 means success, 2 means failure (for example, no part in the gripper).
4. **Check the travel pose.** With `travel_joints` set, a project counts as done only if it ends in that pose. The heartbeat reports `travel_pose` true or false, and the base refuses to drive while it is false.
5. **Stop on cancel.** On cancel, send `Stop()` (v4) or `StopScript()` (v3).
6. **Interlock.** Follow `require_base_at_zone: "amr"`: work only when the base reports it is at the task's zone.

```mermaid
flowchart LR
    classDef impl fill:#e6f4ea,stroke:#1e7b34,color:#0b3d1a
    classDef hw fill:#e3eefc,stroke:#1c4fa0,stroke-width:2px,color:#0d2a5c
    classDef proposed fill:#f4f4f4,stroke:#777,stroke-dasharray:5 4,color:#444
    classDef sim fill:#f1e8fb,stroke:#6b3fa0,color:#341a52
    RA["robot_agent.py<br/>robot_01/arm"]:::impl --> DD["DobotDriver<br/>_ensure_control · _preflight · execute · get_state"]:::impl
    DD --> DB["DobotDashboard<br/>cmd() line protocol"]:::impl
    DB -->|"TCP 29999<br/>RunScript · RobotMode · GetOutputInt · Stop · GetAngle"| CTRL["Nova 2 controller<br/>address in the config (unverified)"]:::hw
    CTRL --> PRJ["DobotStudio Pro projects<br/>pick_manufacturing_1 · place_conveyor_entry ·<br/>pick_conveyor_exit · place_package_area · place_waste_area"]:::proposed
    DB -.->|"same protocol"| TW["simulation/twin/dobot.py<br/>DobotEmulator"]:::sim
```

*Figure: Arm agent. The grey dashed box (projects) does not exist yet; it has to be created on the controller.*

## B. Source mapping

| Element | Purpose |
|---|---|
| [`DobotDashboard`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/dobot.py#L88) / [`cmd`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/dobot.py#L118) | Sends `Command(args)\n` and parses the reply `ErrorID,{values},Command(args);` (`ErrorID` 0 = accepted; `-10000` = unknown command, [L79](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/dobot.py#L79)) |
| [`DobotDriver`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/dobot.py#L138) | Config parsing; `travel_joints` must be 6 numbers ([L161–164](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/dobot.py#L161-L164)) |
| [`_ensure_control`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/dobot.py#L195) | `RequestControl()` on v4.6+ (accepted only while the arm is disabled or powered off) |
| [`_preflight`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/dobot.py#L225) | Mode, alarm and enable checks before a project |
| [`execute`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/dobot.py#L247) | Project lookup, result register, `RunScript`, supervision, travel-pose check |
| [`get_state`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/dobot.py#L304) | Heartbeat: ready, estop or collision, mode name, `travel_pose` |
| [`check_result_channel`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/dobot.py#L327) | Used by `--check` to see whether the bus output registers work without a fieldbus (`"result_channel": "ok"`) |

`RobotMode()` codes ([`MODE_NAMES`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/dobot.py#L75)):

| Code | Mode | Code | Mode |
|---|---|---|---|
| 1 | INIT | 7 | RUNNING |
| 2 | BRAKE_OPEN | 8 | SINGLE_MOVE (jog) |
| 3 | POWEROFF | 9 | ERROR |
| 4 | DISABLED | 10 | PAUSE |
| 5 | ENABLE (idle) | 11 | COLLISION |
| 6 | BACKDRIVE (drag) | | |

<!-- BEGIN GENERATED: functions TSA:drivers/dobot.py -->
#### `drivers/dobot.py`

338 lines · 3 classes, 21 methods, 0 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/dobot.py) · agents: [AG05](AG05_Arm_Subsystem_Agent.md) · status: Implemented · blocked by missing on-site data

> Dobot CR / Nova series cobots (tested design target: Nova 2) over Dobot's TCP/IP remote-control protocol, dashboard port 29999. Handles `pick` and `place` by running a DobotStudio Pro *project* per (action, location) and supervising it through RobotMode().


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| **class `DobotError`** | [84–85](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/dobot.py#L84-L85) | bases: ConnectionError |  |  |  |  |
| **class `DobotDashboard`** | [88–135](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/dobot.py#L88-L135) |  |  | Line client for port 29999. |  |  |
| `DobotDashboard.__init__` | [91–94](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/dobot.py#L91-L94) | `(host: str, port: int=29999, timeout: float=5.0)` |  |  |  |  |
| `DobotDashboard.close` | [96–102](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/dobot.py#L96-L102) | `()` |  |  |  |  |
| `DobotDashboard._connect` | [104–107](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/dobot.py#L104-L107) | `()` |  |  | `DobotDashboard.close` |  |
| `DobotDashboard._read_reply` | [109–116](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/dobot.py#L109-L116) | `()` | `str` |  | `DobotError` |  |
| `DobotDashboard.cmd` | [118–135](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/dobot.py#L118-L135) | `(text: str)` | `Tuple[int, str, str]` | Returns (error_id, values_inside_braces, raw_reply). | `DobotDashboard._connect`, `DobotDashboard._read_reply`, `DobotDashboard.close`, `DobotError` |  |
| **class `DobotDriver`** | [138–338](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/dobot.py#L138-L338) | bases: Driver |  |  |  |  |
| `DobotDriver.__init__` | [141–166](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/dobot.py#L141-L166) | `(cfg: Dict[str, Any])` |  |  | `DobotDashboard` |  |
| `DobotDriver._ok` | [169–173](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/dobot.py#L169-L173) | `(text: str)` | `str` |  | `DobotError` |  |
| `DobotDriver._mode` | [175–176](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/dobot.py#L175-L176) | `()` | `int` |  | `DobotDriver._ok` |  |
| `DobotDriver._errors` | [178–182](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/dobot.py#L178-L182) | `()` | `str` |  | `DobotDriver._ok` |  |
| `DobotDriver._stop` | [184–188](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/dobot.py#L184-L188) | `()` |  |  |  |  |
| `DobotDriver._run_cmd` | [190–193](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/dobot.py#L190-L193) | `(project: str)` | `str` |  |  |  |
| `DobotDriver._ensure_control` | [195–208](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/dobot.py#L195-L208) | `()` |  | v4.6+: TCP commands only work after RequestControl(), which the controller accepts only while the arm is disabled. |  |  |
| `DobotDriver._in_travel_pose` | [210–214](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/dobot.py#L210-L214) | `()` | `Optional[bool]` |  | `DobotDriver._ok` |  |
| `DobotDriver._write_result` | [216–218](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/dobot.py#L216-L218) | `(value: int)` |  |  | `DobotDriver._ok` |  |
| `DobotDriver._read_result` | [220–223](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/dobot.py#L220-L223) | `()` | `Optional[int]` |  | `DobotDriver._ok` |  |
| `DobotDriver._preflight` | [225–244](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/dobot.py#L225-L244) | `()` | `Optional[str]` |  | `DobotDriver._ensure_control`, `DobotDriver._mode`, `DobotDriver._ok`, `DobotDriver._errors` |  |
| `DobotDriver.execute` | [247–299](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/dobot.py#L247-L299) | `(subtask: Dict[str, Any], cancel: threading.Event)` | `Dict[str, Any]` |  | `drivers/base.py:failed`, `DobotDriver._preflight`, `DobotDriver._write_result`, `DobotDriver._run_cmd`, `DobotDriver._stop`, `drivers/base.py:cancelled`, `DobotDriver._mode`, `DobotDriver._errors` (+3) |  |
| `DobotDriver.cancel` | [301–302](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/dobot.py#L301-L302) | `()` | `None` |  | `DobotDriver._stop` |  |
| `DobotDriver.get_state` | [304–325](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/dobot.py#L304-L325) | `()` | `Dict[str, Any]` |  | `DobotDriver._ensure_control`, `DobotDriver._mode`, `drivers/base.py:robot_state`, `DobotDriver._errors`, `DobotDriver._in_travel_pose` |  |
| `DobotDriver.check_result_channel` | [327–335](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/dobot.py#L327-L335) | `()` | `str` | Used by robot_agent --check: confirm the result register is usable. | `DobotDriver._write_result`, `DobotDriver._read_result` |  |
| `DobotDriver.close` | [337–338](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/dobot.py#L337-L338) | `()` | `None` |  |  |  |
<!-- END GENERATED -->

## C. Execution workflow

1. **Start-up.**
   - The config is loaded. On the plant, `travel_joints` is the text "REQUIRED: 6 joint angles…", so the driver raises `ValueError` and the agent exits. Under systemd (`Restart=always`) it restarts every 3 s: this is the crash loop recorded as roadmap item A2.
   - With a valid config, the driver requests control when `request_control` is set (v4).
2. **Heartbeat.** Every 5 s the agent reports `RobotMode`, alarms and `travel_pose`.
3. **Task.**
   1. The interlock requires the base idle and `at_location == zone`.
   2. The driver looks up the project; a missing mapping fails the step.
   3. It writes `SetOutputInt(0,0)` and sends `RunScript("<project>")`.
   4. It waits for RUNNING, then for the project to end (back to ENABLE), within `project_timeout_s` (110 s).
   5. It reads `GetOutputInt(0)` and checks the travel pose.
4. **Result.** `done` when the register reads 1 and the arm is in the travel pose; otherwise `failed` with the mode, the register value or the pose error.
5. **Cancel.** `Stop()` (v4) or `StopScript()` (v3).
6. **Shutdown.** The socket closes.

```mermaid
sequenceDiagram
    autonumber
    participant S as Scheduler
    participant A as ARM agent (dobot)
    participant B as AMR agent (sibling)
    participant C as Nova 2 controller :29999
    S->>A: task pick zone=manufacturing_1
    A->>B: (reads retained state) idle? at_location == manufacturing_1?
    A-->>S: accepted
    A->>C: RobotMode() → 5 ENABLE?
    A->>C: SetOutputInt(0,0)
    A->>C: RunScript("pick_manufacturing_1")
    loop every 0.25 s
        A->>C: RobotMode()
    end
    A->>C: GetOutputInt(0) → 1 ok / 2 fail
    A->>C: GetAngle() → travel pose within 2°?
    A-->>S: done / failed (retained)
```

*Figure: Project-based pick.*

## D. Communication

| Interface | Details |
|---|---|
| MQTT | robot-agent contract on `robots/robot_01/arm/*`; heartbeat extra `travel_pose`; subscribes to `robots/robot_01/amr/state` |
| TCP 29999 (dashboard) | line protocol. Commands used: `RobotMode()`, `RunScript(...)`, `Stop()`/`StopScript()`, `SetOutputInt`/`GetOutputInt`, `RequestControl()`, `EnableRobot(...)` (only if `auto_enable`), `GetAngle()`, `GetErrorID()`. `request_timeout_s` 5. |
| TCP 30004 (real-time feedback) | **not used by this driver.** The twin emulates it ([AG12](AG12_Digital_Twin_Engine.md)), and the manipulator-agent and VLA controller read it. |

Project result contract, to be added at the end of every project: `SetOutputInt(0, 1)` on success, `SetOutputInt(0, 2)` on failure. Each project must also end in the travel pose.

## E. Commands

| Purpose | Command | Source / verification |
|---|---|---|
| Talk to the controller by hand | `python3 tools/dobot_console.py --host <controller address> "RobotMode()"` | COMMISSIONING L191 `FROM-DOCS` `NEEDS-HW` |
| Read the travel pose to enter in the config | `python3 tools/dobot_console.py --host <controller-ip> "GetAngle()"` | README / roadmap A2 `FROM-DOCS` `NEEDS-HW` |
| Driver state and result-channel check | `python3 robot_agent.py --config agents/robot_01_arm.json --check` | COMMISSIONING `FROM-DOCS` `NEEDS-HW` |
| One pick, no MQTT (**arm moves**) | `python3 robot_agent.py --config agents/robot_01_arm.json --run pick manufacturing_1` | roadmap A3 `FROM-DOCS` `NEEDS-HW` |
| Start the arm agent alone (REAL) | `python3 launch.py agents agents/robot_01_arm.json` | amr-agent ReadMe L108 `FROM-DOCS` `NEEDS-HW` |
| Help | `python3 tools/dobot_console.py --help` | `tsa-dobot-console-help` `VERIFIED` |
| Offline check against a local fake controller | `python3 offline_demo.py drivers` | scenario `drivers` in `tsa-offline-demo-run` `VERIFIED` |
| Twin | `docker compose logs -f agent-arm` · GUI faults: Alarm, Fail next grasp, Jog to travel pose | Fail next grasp `TESTED-SIM` (scenario `grasp_failure_retry`, 2026-12-18); Alarm and Jog are `IMPLEMENTED` in `TwinEngine.control` but were not exercised in this work; `logs -f` is `FROM-CONFIG` |

## Status, limitations and open points

- **Blockers.**
  - No DobotStudio Pro projects exist (roadmap A3).
  - `travel_joints` is a placeholder (A2).
  - The controller IP and firmware generation are unverified.
  - It is not known whether the bus output registers work without a fieldbus; `--check` reports this.
- **Two arm designs** (conflict C1). This driver runs taught projects. The [Manipulator Agent](AG10_Manipulator_Agent.md) and the [VLA controller](AG11_Nova2_VLA_Controller.md) instead plan their own motions (IK, `MovJ`/`MovL`/`ServoJ`) from a 6D object pose. They are not integrated with the scheduler. Choosing between the designs is an owner decision.
- **Unread feedback port.** The real-time port 30004 could give the agent joint angles and modes at 125 Hz, but no agent reads it yet. That would be WP3, which is waiting for the owner's answers.
