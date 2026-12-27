# AG04 — AMR subsystem agent (ONIX mobile base)

| Item | Value |
|---|---|
| Kind | Subsystem agent: instance of [AG03](AG03_Robot_Agent_Framework.md) with the `onix` driver |
| Repository · files | Task-Scheduler-Agent · [`drivers/onix.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/onix.py) (370 lines) · [`stations.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/stations.py) · [`agents/robot_01_amr.json`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/agents/robot_01_amr.json) · [`stations.json`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/stations.json) · [`tools/amr_stations.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/amr_stations.py) |
| Identity | `robot_01` / `amr` (topics `robots/robot_01/amr/*`) |
| Runs on | the robot PC, which needs a link to the ONIX network (`<ONIX address>` in the config) and to the broker. In the twin it is Docker service `agent-amr`, pointed at the twin's ONIX emulator through `${TWIN_HOST}`. |
| Device | ONIX AMR, a "Thedush" robot per `amr_tools/onix_client.py`. Reverse-engineered API: HTTP 3000, WebSocket 4000 (`/nav`), WebSocket 7000 (`/status`) |
| Status | `IMPLEMENTED` `NEEDS-HW-VALIDATION`. Tested against `tools/onix_simulator.py` and the twin. The reports describe use on the real robot, but no run log exists in the repositories. Only 2 of 5 locations have poses. |

## A. Overview

**Purpose.** Executes `navigate` steps on the ONIX base and reports where the robot is. A move counts as done only when the arrival is **verified** (decision D9).

**Responsibilities.** Taken from the driver docstring ([L1–55](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/onix.py#L1-L55)):

1. **Read the target.** At the start of every move, read the target x, y and θ for the zone from `stations.json`, so edits apply at once.
2. **Refuse an unsafe start.** Refuse to start when the robot is e-stopped, not localized (below `min_localization` 70 %), in error, or already moving.
3. **Send the goal.** In `nav_mode: "point"` the goal is `free_nav` to x, y, θ. In `"station"` mode it is `path_nav` to the linked map station.
4. **Verify arrival.** Report `done` only when the robot has been within 0.10 m and 5° of the target, stopped and localized, continuously for `settle_s` (1.5 s).
5. **Fail and cancel the goal.** The move fails on any of these:
   - e-stop;
   - localization lost;
   - a lasting robot error;
   - no movement after `start_timeout_s` (15 s);
   - stopped short for `stall_timeout_s` (30 s);
   - `mission_timeout_s` (280 s) exceeded;
   - status channel silent for longer than `max_comm_loss_s` (15 s).
6. **Report the location.** The heartbeat carries `at_location`, `at_locations` and `locations` (the locations that have coordinates) and `pose`. The arm agent uses them for `require_base_at_zone`, and the scheduler uses them to reject jobs with unreachable locations.

**Software interlock** (from the agent config): `interlock_with: ["arm"]` and `require_travel_pose: ["arm"]`. The base refuses to drive while the arm is busy, offline, or does not report its travel pose.

```mermaid
flowchart LR
    classDef impl fill:#e6f4ea,stroke:#1e7b34,color:#0b3d1a
    classDef hw fill:#e3eefc,stroke:#1c4fa0,stroke-width:2px,color:#0d2a5c
    classDef store fill:#fffbe6,stroke:#8a7a00,color:#3d3600
    classDef sim fill:#f1e8fb,stroke:#6b3fa0,color:#341a52
    RA["robot_agent.py<br/>robot_01/amr"]:::impl --> OD["OnixDriver<br/>execute · _follow · cancel · get_state"]:::impl
    OD --> API["OnixAPI"]:::impl
    ST[("stations.json<br/>LM1, LM2 + location poses")]:::store --> OD
    API -->|"ws :4000/nav<br/>free_nav 4002 · path_nav 4003 · cancel 4004"| AMR["ONIX AMR<br/>(address in the config)"]:::hw
    AMR -->|"ws :7000/status<br/>7004 status ~1 Hz · 7010 errors"| API
    API -->|"http :3000/map/live"| AMR
    API -.->|"same protocol in TEST / twin"| SIM["tools/onix_simulator.py<br/>simulation/twin/onix.py"]:::sim
```

*Figure: AMR agent, driver and device interfaces (blue = physical device, purple = simulator).*

## B. Source mapping

| Element | Purpose |
|---|---|
| [`OnixAPI`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/onix.py#L77) | WebSocket and HTTP client. Every WebSocket message is `{"key": <api key>, "request": {...}}`. The key defaults to the vendor web app's key, the constant `WEB_APP_API_KEY` ([L71](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/onix.py#L71); the value is not reproduced here), and `api_key` in the config overrides it. |
| [`OnixDriver.execute`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/onix.py#L195) | Pre-checks, reads the target from `stations.json` and sends the goal |
| [`OnixDriver._follow`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/onix.py#L250) | Follows the live status until the arrival is verified or a failure rule fires |
| [`OnixDriver.cancel`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/onix.py#L326) | Sends cancel (API 4004) |
| [`OnixDriver.get_state`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/onix.py#L335) | Heartbeat data: ready, estop, battery, pose, `at_location(s)`, `locations` |
| [`stations.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/stations.py) | Load and save `stations.json`, [`location_pose`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/stations.py#L75), [`pose_error`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/stations.py#L96), [`location_at`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/stations.py#L113) and [`refresh_from_map`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/stations.py#L139) |
| [`tools/amr_stations.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/amr_stations.py) | Operator tool with the verbs `pull`, `list`, `assign`, `teach`, `set`, `unassign`, `where` and `check` |

<!-- BEGIN GENERATED: functions TSA:drivers/onix.py,TSA:stations.py -->
#### `drivers/onix.py`

370 lines · 2 classes, 19 methods, 0 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/onix.py) · agents: [AG04](AG04_AMR_Subsystem_Agent.md) · status: Implemented · needs hardware validation

> The ONIX mobile robot (the AMR under the Dobot), driven through the same API its web app uses (protocol from amr_tools/amr_client.py):


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| **class `OnixAPI`** | [77–134](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/onix.py#L77-L134) |  |  | Minimal client for the robot's WebSocket/HTTP API (ports configurable). |  |  |
| `OnixAPI.__init__` | [80–85](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/onix.py#L80-L85) | `(host: str, api_key: str=…, rest_port: int=3000, control_port: int=4000, status_port: i...)` |  |  |  |  |
| `OnixAPI._payload` | [87–88](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/onix.py#L87-L88) | `(request: Dict[str, Any])` | `str` |  |  |  |
| `OnixAPI.request` | [90–99](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/onix.py#L90-L99) | `(port: int, path: str, request: Dict[str, Any], wait: float=5.0)` | `Optional[dict]` |  | `OnixAPI._payload` |  |
| `OnixAPI.navigate_to_point` | [101–103](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/onix.py#L101-L103) | `(x: float, y: float, theta: float)` | `Optional[dict]` |  | `OnixAPI.request` |  |
| `OnixAPI.navigate_to_station` | [105–107](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/onix.py#L105-L107) | `(station: str)` | `Optional[dict]` |  | `OnixAPI.request` |  |
| `OnixAPI.cancel` | [109–110](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/onix.py#L109-L110) | `()` | `Optional[dict]` |  | `OnixAPI.request` |  |
| `OnixAPI.open_channel` | [112–115](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/onix.py#L112-L115) | `(api_id: str, timeout: float)` |  |  | `OnixAPI._payload` |  |
| `OnixAPI.next_data` | [117–122](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/onix.py#L117-L122) | `(ws)` | `Any` | Next {status: true} message's data on an open channel (raises on timeout/close). |  |  |
| `OnixAPI.read` | [124–129](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/onix.py#L124-L129) | `(api_id: str, timeout: float=3.0)` | `Any` |  | `OnixAPI.open_channel`, `OnixAPI.next_data` |  |
| `OnixAPI.live_map` | [131–134](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/onix.py#L131-L134) | `()` | `Dict[str, Any]` |  |  |  |
| **class `OnixDriver`** | [137–370](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/onix.py#L137-L370) | bases: Driver |  |  |  |  |
| `OnixDriver.__init__` | [140–165](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/onix.py#L140-L165) | `(cfg: Dict[str, Any])` |  |  | `OnixAPI` |  |
| `OnixDriver._stations` | [168–173](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/onix.py#L168-L173) | `()` | `Dict[str, Any]` |  | `stations.py:load` |  |
| `OnixDriver._errors_text` | [175–181](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/onix.py#L175-L181) | `()` | `str` |  |  |  |
| `OnixDriver._moving` | [183–185](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/onix.py#L183-L185) | `(st: Dict[str, Any])` | `bool` |  |  |  |
| `OnixDriver._abort` | [187–192](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/onix.py#L187-L192) | `(why: str)` | `Dict[str, Any]` |  | `drivers/base.py:failed`, `OnixDriver._errors_text` |  |
| `OnixDriver.execute` | [195–248](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/onix.py#L195-L248) | `(subtask: Dict[str, Any], cancel: threading.Event)` | `Dict[str, Any]` |  | `OnixDriver._stations`, `stations.py:location_pose`, `drivers/base.py:failed`, `OnixDriver._errors_text`, `OnixDriver._moving`, `OnixDriver._follow` |  |
| `OnixDriver._follow` | [250–324](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/onix.py#L250-L324) | `(gx, gy, gt, xy_tol, yaw_tol, target, cancel)` | `Dict[str, Any]` |  | `OnixDriver._abort`, `drivers/base.py:cancelled`, `stations.py:pose_error`, `OnixDriver._moving`, `drivers/base.py:done` |  |
| `OnixDriver.cancel` | [326–333](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/onix.py#L326-L333) | `()` | `None` |  |  |  |
| `OnixDriver.get_state` | [335–370](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/onix.py#L335-L370) | `()` | `Dict[str, Any]` |  | `drivers/base.py:robot_state`, `OnixDriver._stations`, `stations.py:assigned_locations`, `stations.py:locations_at`, `stations.py:pose_error`, `OnixDriver._moving` |  |

#### `stations.py`

169 lines · 1 classes, 0 methods, 14 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/stations.py) · agents: [AG04](AG04_AMR_Subsystem_Agent.md), [AG16](AG16_Launcher_and_Operator_Tools.md) · status: Implemented · needs hardware validation

> The station / location metadata file (stations.json): where every place the mobile robot drives to is, in the AMR's map frame.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| **class `LocationError`** | [29–30](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/stations.py#L29-L30) | bases: ValueError |  | The location is unknown or has no usable coordinates. |  |  |
| `empty` | [33–41](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/stations.py#L33-L41) | `()` | `Dict[str, Any]` |  |  |  |
| `load` | [44–51](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/stations.py#L44-L51) | `(path: str)` | `Dict[str, Any]` |  | `empty` |  |
| `save` | [54–59](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/stations.py#L54-L59) | `(path: str, data: Dict[str, Any])` | `None` |  |  |  |
| `_num` | [62–63](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/stations.py#L62-L63) | `(v)` | `bool` |  |  |  |
| `has_pose` | [66–67](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/stations.py#L66-L67) | `(entry: Optional[Dict[str, Any]])` | `bool` |  | `_num` |  |
| `assigned_locations` | [70–72](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/stations.py#L70-L72) | `(data: Dict[str, Any])` | `List[str]` | Location names that have a complete x, y, theta. | `has_pose` |  |
| `location_pose` | [75–88](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/stations.py#L75-L88) | `(data: Dict[str, Any], name: str)` | `Tuple[float, float, float, float, float]` | (x, y, theta, xy_tolerance_m, yaw_tolerance_rad) for a location. | `LocationError`, `has_pose` |  |
| `wrap_angle` | [91–93](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/stations.py#L91-L93) | `(a: float)` | `float` | Angle in (-pi, pi]. |  |  |
| `pose_error` | [96–98](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/stations.py#L96-L98) | `(x: float, y: float, theta: float, gx: float, gy: float, gtheta: float)` | `Tuple[float, float]` | (distance in m, absolute heading error in rad). | `wrap_angle` |  |
| `locations_at` | [101–110](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/stations.py#L101-L110) | `(data: Dict[str, Any], x: float, y: float, theta: float)` | `List[str]` | Every location whose pose the robot is within tolerance of, nearest first (two names can share one spot, e.g. | `assigned_locations`, `location_pose`, `pose_error` |  |
| `location_at` | [113–116](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/stations.py#L113-L116) | `(data: Dict[str, Any], x: float, y: float, theta: float)` | `Optional[str]` | The location the robot is currently at (within that location's tolerances), if any. | `locations_at` |  |
| `stations_from_map` | [119–129](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/stations.py#L119-L129) | `(map_body: Dict[str, Any])` | `Dict[str, Dict[str, Any]]` | Stations (advancedPointList) of an AMR map as {name: {class, x, y, theta}}. | `_num` |  |
| `map_info` | [132–136](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/stations.py#L132-L136) | `(map_body: Dict[str, Any], source: str)` | `Dict[str, Any]` |  |  |  |
| `refresh_from_map` | [139–169](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/stations.py#L139-L169) | `(data: Dict[str, Any], map_body: Dict[str, Any], source: str)` | `List[str]` | Replace the station list from a map and update locations linked to a station. | `stations_from_map`, `pose_error`, `map_info` |  |
<!-- END GENERATED -->

## C. Execution workflow

1. **Start.** `robot_agent.py --config agents/robot_01_amr.json` loads the driver with the ports `rest` 3000, `control` 4000 and `status` 7000.
2. **Heartbeat.** Every 5 s `get_state()` returns the pose, battery (`percentage`), e-stop (`emergency`), localization (`confidence`) and the location the robot is at, if any.
3. **Navigate task.** The agent first checks the interlock. Then `execute` checks the robot state, takes the goal from `stations.json`, sends `free_nav` and enters `_follow`.
4. **Verification loop.** The target is reached only after `settle_s` of continuous in-tolerance, stopped and localized samples. Angle errors are compared wrapped, so the twin's unwrapped heading (for example 450°) is handled.
5. **Result.** `done` with arrival details, or `failed` with the reason; on failure the goal is cancelled. The heartbeat is refreshed before the terminal status, so the arm sees `at_location` first.
6. **Cancel.** A scheduler cancel or SIGTERM sends API 4004.

```mermaid
sequenceDiagram
    autonumber
    participant S as Scheduler
    participant A as AMR agent (onix)
    participant W as ARM agent (sibling)
    participant R as ONIX AMR
    S->>A: task navigate zone=quality_station
    A->>A: interlock: arm idle + travel_pose true?
    A-->>S: accepted (busy heartbeat first)
    A->>R: ws:4000 free_nav {linear_x, linear_y, angular_z}
    loop ~1 Hz status (ws:7000, api 7004)
        R-->>A: x, y, angle, confidence, emergency, error_id, speeds
        A->>A: in tolerance & stopped & localized for 1.5 s?
    end
    A-->>W: heartbeat at_location=quality_station (retained)
    A-->>S: done (retained)
```

*Figure: Verified navigation.*

## D. Communication

| Interface | Direction | Details |
|---|---|---|
| MQTT `robots/robot_01/amr/task` / `status` / `state` | sub / pub / pub | robot-agent contract ([AG03](AG03_Robot_Agent_Framework.md)); heartbeat extras `pose`, `at_location`, `at_locations`, `locations` |
| MQTT `robots/robot_01/arm/state` | subscribe | sibling heartbeat for the interlock |
| WebSocket `ws://<host>:4000/nav` | request | `free_nav` api 4002 `{linear_x, linear_y, angular_z}` · `path_nav` 4003 `{target_node, previous_node:"-1"}` · cancel 4004 |
| WebSocket `ws://<host>:7000/status` | subscription | channel 7004 robot status (~1 Hz), 7010 errors/warnings |
| HTTP `http://<host>:3000/map/live` | GET | live map; stations in `advancedPointList` (used by `amr_stations.py pull`) |

Timing settings from `agents/robot_01_amr.json`: tolerance 0.10 m / 5°, settle 1.5 s, stationary below 0.02 m/s and 0.02 rad/s, start timeout 15 s, stall 30 s, mission 280 s, communication loss 15 s, localization ≥ 70 %.

The protocol was reverse-engineered from the vendor web app ([`docs/AMR_API_CAPTURE.md`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/docs/AMR_API_CAPTURE.md)). No vendor documentation is in the project, so treat the field meanings as observed, not specified.

## E. Commands

Run in the Task-Scheduler-Agent root.

| Purpose | Command | Source / verification |
|---|---|---|
| List stations and locations | `python3 tools/amr_stations.py list` | `tsa-stations-list` `VERIFIED` (shows 3 locations "not set") |
| Check that every `site.json` location has a pose | `python3 tools/amr_stations.py check` | `tsa-stations-check` `VERIFIED` (exits 1 today) |
| Pull the map stations from the robot | `python3 tools/amr_stations.py pull` | README L188 `FROM-DOCS` `NEEDS-HW` |
| Link a location to a map station | `python3 tools/amr_stations.py assign package_area LM3` (station names come from the pulled map; `LM3` is an example) | README L191 `FROM-DOCS` |
| Teach the robot's current pose | `python3 tools/amr_stations.py teach waste_area` | README L192 `FROM-DOCS` `NEEDS-HW` |
| Set a pose by numbers | `python3 tools/amr_stations.py set rest_position <x> <y> <theta_deg>` | `amr_stations.py` parser `FROM-DOCS` |
| Driver state, no motion | `python3 robot_agent.py --config agents/robot_01_amr.json --check` | COMMISSIONING L123 `FROM-DOCS` `NEEDS-HW` |
| One move, no MQTT (**robot moves**) | `python3 robot_agent.py --config agents/robot_01_amr.json --run navigate manufacturing_1` | COMMISSIONING L127 `FROM-DOCS` `NEEDS-HW` |
| Start with the arm agent (REAL) | `python3 launch.py robot robot_01` | README L288 `FROM-DOCS` `NEEDS-HW` |
| Local ONIX simulator | `python3 tools/onix_simulator.py` (see `--help` for `--map`, `--stations`, `--ports`, `--speed`, `--host`) | `tsa-onix-sim-help` `VERIFIED` |
| TEST mode against real hardware | `python3 launch.py test --hardware agents/robot_01_amr.json` | README L260 `FROM-DOCS` `NEEDS-HW` |
| Twin | `docker compose logs -f agent-amr` · GUI "Fault injection": E-stop, Block path, Lose localization, Battery | E-stop `TESTED-SIM` (scenario `amr_estop_recovery`, 2026-12-18); Block path, Lose localization and Battery are `IMPLEMENTED` in `TwinEngine.control` but were not exercised in this work; `logs -f` is `FROM-CONFIG` |

## Status, limitations and open points

- **Missing poses.** `package_area`, `waste_area` and `rest_position` have none, so every real job is rejected. The owner must teach or set them (roadmap A1).
- **Assumed mapping.** LM1 = `manufacturing_1` and LM2 = `quality_station` is an assumption that nobody has confirmed.
- **No measured accuracy.** There is no recorded real-robot arrival log. The tolerance values are configuration, not measurements.
- **Unwrapped heading.** The ONIX simulator never wraps the heading (known issue 14, cosmetic). The real robot's angle range is unknown.
- **Alternative agent.** A second implementation of the same AMR contract exists in the `amr-agent` repository: [`scheduler_link.py`](AG09_AMR_Agent_App.md). Never run both against the same robot. `scheduler_link.py` detects a foreign agent and refuses to start.
