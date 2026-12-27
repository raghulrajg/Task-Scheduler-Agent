# AG09 — AMR Agent desktop app, CLI and scheduler link

| Item | Value |
|---|---|
| Kind | (1) Engineering tool for the ONIX AMR: Tkinter desktop app and command line. (2) Its `scheduler` command is an **alternative AMR subsystem agent** that speaks the same `robots/<id>/amr/*` contract as [AG04](AG04_AMR_Subsystem_Agent.md). |
| Repository · files | amr-agent @ `51665d8` (main): [`amr_agent.py`](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_agent.py) (208 lines, CLI), [`amr_client.py`](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_client.py) (662, robot API client), [`amr_gui.py`](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py) (1,424, desktop app), [`scheduler_link.py`](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py) (1,074), [`test_scheduler_link.py`](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/test_scheduler_link.py) (700) |
| Copy in Task-Scheduler-Agent | [`amr_tools/`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/ReadMe.md): `amr_client.py` and `amr_gui.py` are identical; `amr_agent.py` differs by 24 lines: it has **no `scheduler` command**. Extra files: `onix_client.py` and `live_view.py` (the earlier reverse-engineered client and a matplotlib live view), `maps/live_map.json`. |
| Device | ONIX AMR by Thedush (name from [`amr_tools/onix_client.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/onix_client.py#L1-L5)). Ports in [`amr_client.py` L25–29](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_client.py#L25-L29): HTTP 3000 (maps, params, tasks), 4000 (HTTP mapping/relocation, WS `/tele_op`, `/nav`), WS 7000 `/status`, WS 8765 (mission status), WS 8900 (sound). The vendor web app is on port 2000. |
| Status | Desktop app and CLI: `REPORTED` (supplied by the owner for the real robot according to the knowledge base, file 03 L130; not run here, no robot). Scheduler link: `IMPLEMENTED`, unit-tested with a fake robot (`VERIFIED` here), `NEEDS-HW-VALIDATION`. |

> **Safety.** `python amr_agent.py scheduler` **moves the robot** when a step arrives, and so do the library methods `drive`, `navigate_to_point` and `navigate_to_station` ([ReadMe L145](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/ReadMe.md?plain=1#L145)). Keep the area clear.

> **Credential notice.** `amr_client.py` (both copies) contains a hard-coded vendor web-app API key constant `API_KEY` (L22). Its value is deliberately not reproduced in this manual; see the [Maintenance guide](../../11_Developer_Reference/Maintenance_Guide.md).

## A. Overview

**Purpose.**
1. **Desktop app** ([`amr_gui.py`](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py)): connect to the robot (enter an IP or search the network), live map with lidar points, status page, saved maps. It remembers the last working robot address in `~/.amr_agent.json` (KB 04 L62).
2. **Command line** ([`amr_agent.py`](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_agent.py#L129-L189)): `find`, `overview`, `status`, `watch`, `maps`, `export`, `lidar` — read-only inspection of the robot.
3. **Scheduler link** ([`scheduler_link.py`](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L1-L37)): follows the Task Scheduler's `navigate` steps for one robot's AMR. It reports `done` only when the robot is **verified** at the location (within tolerance, stopped and localized for `settle_s`).

**One program per AMR.** The scheduler link refuses to start while another agent (for example the TSA `launch.py robot robot_01`, i.e. AG04) publishes heartbeats on `robots/<id>/amr/state`, and stops if one appears later ([L30–32](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L30-L32)). Detection: [`_wait_until_alone`](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L663) and [`_check_foreign`](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L633).

```mermaid
flowchart LR
    classDef impl fill:#e6f4ea,stroke:#1e7b34,color:#0b3d1a
    classDef hw fill:#e3eefc,stroke:#1c4fa0,stroke-width:2px,color:#0d2a5c
    classDef ext fill:#e3eefc,stroke:#1c4fa0,color:#0d2a5c
    classDef store fill:#fffbe6,stroke:#8a7a00,color:#3d3600
    CLI["amr_agent.py<br/>argparse CLI"]:::impl --> GUI["amr_gui.py<br/>AMRAgentApp (Tk)"]:::impl
    CLI --> CL["amr_client.AMRClient"]:::impl
    GUI --> CL
    CLI -->|"scheduler"| SL["scheduler_link.SchedulerLink"]:::impl --> NAV["Navigator"]:::impl --> API["RobotAPI(AMRClient)"]:::impl
    CL -->|"HTTP 3000 · WS 4000 · WS 7000"| ROBOT["ONIX AMR"]:::hw
    API --> ROBOT
    NAV --> ST[("stations.json<br/>(Task-Scheduler-Agent)")]:::store
    SL <-->|"robots/&lt;id&gt;/amr/task · status · state<br/>robots/&lt;id&gt;/+/state (arm interlock)"| BR["MQTT broker"]:::ext
    CL --> HOST[("~/.amr_agent.json<br/>last robot address")]:::store
```

*Figure: AMR Agent — modules, robot API and MQTT boundary.*

**Dependencies.** `requests`, `websocket-client`; `paho-mqtt` only for the scheduler link ([`cmd_scheduler`](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_agent.py#L104-L111) explains a missing paho); Tkinter for the desktop app ([`cmd_gui`](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_agent.py#L114-L122)).

## B. Source mapping

| Element | Purpose |
|---|---|
| [`amr_agent.main`](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_agent.py#L129-L189) | Sub-commands `gui` (default), `find`, `overview`, `status`, `watch`, `maps`, `export FILE [--id N]`, `lidar`, `scheduler [--stations FILE] [--config FILE] [--robot-id ID] [--env-file FILE] [--test] [--check]`; `--host` before or after the command |
| [`cmd_find`](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_agent.py#L74-L101) | Scans local subnets for robots and remembers the one found |
| [`AMRClient`](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_client.py#L196-L662) | HTTP/WebSocket client for the robot API; [`ChannelSilentError`](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_client.py#L63-L64) when a channel connects but stays silent |
| [`LiveData`](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L185-L237), [`MapViewPage`](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L418-L850), [`StatusPage`](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L857-L955), [`MapsPage`](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L962-L1041), [`ConnectForm`](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L1048-L1198), [`ConnectWindow`](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L1201-L1219), [`AMRAgentApp`](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L1233-L1404), [`run`](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L1407) | Desktop app: background readers, map view (pan, fit, zoom), status, saved maps, connect window |
| [`DEFAULTS`](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L69-L95) | `robot_id` robot_01, `heartbeat_s` 5, `interlock_with` [arm], `require_travel_pose` [arm], `clock_skew_tolerance_s` 5, driver tolerances and timeouts |
| [`BrokerSettings`](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L120-L167) | Broker, run mode and `sim/` prefix, read like the scheduler reads them; last will on the state topic |
| [`load_stations`](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L191), [`location_pose`](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L215), [`pose_error`](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L236), [`locations_at`](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L241) | Station lookup, re-read for every move |
| [`RobotAPI`](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L256-L276) | `AMRClient` with ports and key taken from the settings |
| [`Navigator`](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L283-L522): [`execute`](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L351), [`_follow`](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L408), [`cancel`](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L476), [`get_state`](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L487) | One `navigate` step; tolerances 0.10 m / 5°, settle 1.5 s, start 15 s, stall 30 s, mission 280 s, comm loss 15 s, localization ≥ 70, arrival drift 0.05 m / 3° ([L289–309](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L289-L309)) |
| [`SchedulerLink`](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L536-L916): [`_handle_task`](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L782), [`_run`](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L822), [`_handle_cancel`](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L841), [`_interlock_problem`](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L766), [`_publish_heartbeat`](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L735), [`run_forever`](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L868), [`shutdown`](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L896) | The MQTT side of the robot-agent contract |
| [`run_from_cli`](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L1015) | Loads `.env`, settings and stations; `--check` prints what the scheduler would see and probes the broker |
| [`test_scheduler_link.py`](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/test_scheduler_link.py) | `unittest` suite with a fake robot and an in-process broker stand-in |

<!-- BEGIN GENERATED: functions AMR:amr_agent.py,AMR:amr_client.py,AMR:amr_gui.py,AMR:scheduler_link.py -->
#### `amr_agent.py`

208 lines · 0 classes, 0 methods, 11 functions · [source at 51665d8](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_agent.py) · agents: [AG09](AG09_AMR_Agent_App.md) · status: Implemented · real-hardware use reported (not verifiable from code)


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `cmd_overview` | [17–38](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_agent.py#L17-L38) | `(c: AMRClient)` | `None` |  | `cmd_maps` |  |
| `cmd_status` | [41–42](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_agent.py#L41-L42) | `(c: AMRClient)` | `None` |  |  |  |
| `cmd_watch` | [45–47](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_agent.py#L45-L47) | `(c: AMRClient)` | `None` |  |  |  |
| `cmd_maps` | [50–56](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_agent.py#L50-L56) | `(c: AMRClient)` | `None` |  |  |  |
| `cmd_export` | [59–60](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_agent.py#L59-L60) | `(c: AMRClient, file: str, map_id=None)` | `None` |  |  |  |
| `cmd_lidar` | [63–71](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_agent.py#L63-L71) | `(c: AMRClient)` | `None` |  |  |  |
| `cmd_find` | [74–101](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_agent.py#L74-L101) | `()` | `None` |  | `amr_client.py:local_subnets`, `amr_client.py:remembered_host`, `amr_client.py:find_robots`, `amr_client.py:remember_host` |  |
| `cmd_scheduler` | [104–111](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_agent.py#L104-L111) | `(args)` | `None` |  | `scheduler_link.py:run_from_cli` |  |
| `cmd_gui` | [114–122](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_agent.py#L114-L122) | `(host)` | `None` |  | `amr_gui.py:run` |  |
| `main` | [129–189](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_agent.py#L129-L189) | `()` | `None` |  | `cmd_gui`, `cmd_find`, `cmd_scheduler`, `amr_client.py:normalize_host`, `amr_client.py:remembered_host`, `amr_client.py:AMRClient`, `run_command`, `amr_client.py:remember_host` |  |
| `run_command` | [192–204](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_agent.py#L192-L204) | `(c: AMRClient, args)` | `None` |  | `cmd_overview`, `cmd_status`, `cmd_watch`, `cmd_maps`, `cmd_export`, `cmd_lidar` |  |

#### `amr_client.py`

662 lines · 2 classes, 47 methods, 10 functions · [source at 51665d8](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_client.py) · agents: [AG09](AG09_AMR_Agent_App.md) · status: Implemented · real-hardware use reported (not verifiable from code)


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| **class `ChannelSilentError`** | [63–64](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_client.py#L63-L64) | bases: TimeoutError |  | The connection works, but the robot sent nothing on a channel in time. |  |  |
| `rotate_point` | [67–70](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_client.py#L67-L70) | `(p: dict, angle: float)` | `dict` | Rotate {x, y} around the origin by `angle` radians. |  |  |
| `robot_to_map` | [73–76](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_client.py#L73-L76) | `(points: list, pose: dict)` | `list` | Move robot-relative (x, y) points into map coordinates using pose {x, y, angle}. |  |  |
| `normalize_host` | [87–93](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_client.py#L87-L93) | `(text: str)` | `str` | Clean up a typed address: '  http://x.x.x.x:2000/map-view ' -&gt; 'x.x.x.x'. |  |  |
| `check_robot` | [96–103](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_client.py#L96-L103) | `(host: str, timeout: float=2.0)` | `Optional[dict]` | The robot's parameters if a robot answers at `host`, otherwise None. |  |  |
| `local_subnets` | [106–126](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_client.py#L106-L126) | `()` | `list` | First three parts of this computer's IPv4 addresses, e.g. |  |  |
| `find_robots` | [129–157](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_client.py#L129-L157) | `(prefixes: Optional[list]=None, on_progress: Optional[Callable[[int, int, Optional[str]...)` | `list` | Search addresses &lt;prefix&gt;.1 to &lt;prefix&gt;.254 for robots. | `local_subnets`, `check_robot` |  |
| `_load_settings` | [160–166](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_client.py#L160-L166) | `()` | `dict` |  |  |  |
| `recent_hosts` | [169–171](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_client.py#L169-L171) | `()` | `list` | Robot addresses used before, most recent first. | `_load_settings` |  |
| `remembered_host` | [174–177](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_client.py#L174-L177) | `()` | `Optional[str]` | The last robot address that was used, or None. | `recent_hosts` |  |
| `remember_host` | [180–189](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_client.py#L180-L189) | `(host: str)` | `None` | Save `host` as the most recent robot address (in ~/.amr_agent.json). | `_load_settings` |  |
| **class `AMRClient`** | [196–662](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_client.py#L196-L662) |  |  |  |  |  |
| `AMRClient.__init__` | [197–201](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_client.py#L197-L201) | `(host: str=DEFAULT_HOST, timeout: float=10.0)` |  |  |  |  |
| `AMRClient.params` `@property` | [204–208](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_client.py#L204-L208) | `()` | `dict` | Robot parameters from /params, fetched once and cached. | `AMRClient.get_params` |  |
| `AMRClient.set_params` | [210–212](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_client.py#L210-L212) | `(params: dict)` | `None` | Use parameters you already fetched instead of downloading them again. |  |  |
| `AMRClient._http` | [218–228](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_client.py#L218-L228) | `(method: str, path: str, port: int=PORT_REST, **kwargs)` | `Any` | HTTP request; returns parsed JSON (or text, or None for an empty body). |  |  |
| `AMRClient._ws_open` | [230–232](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_client.py#L230-L232) | `(port: int, path: str='', timeout: Optional[float]=None)` |  |  |  |  |
| `AMRClient._payload` `@staticmethod` | [235–236](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_client.py#L235-L236) | `(request: dict)` | `str` |  |  |  |
| `AMRClient._ws_send` | [238–244](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_client.py#L238-L244) | `(port: int, path: str, request: dict)` | `None` | Send one command without waiting for a reply. | `AMRClient._ws_open`, `AMRClient._payload` |  |
| `AMRClient._ws_request` | [246–256](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_client.py#L246-L256) | `(port: int, path: str, request: dict, wait: float=5.0)` | `Optional[dict]` | Send one command and return the first reply (None if none within `wait`). | `AMRClient._ws_open`, `AMRClient._payload` |  |
| `AMRClient.stream` | [262–290](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_client.py#L262-L290) | `(channel: str, max_messages: Optional[int]=None, timeout: Optional[float]=None)` | `Iterator[Any]` | Yield the `data` of each message on a channel, e.g. | `AMRClient._ws_open`, `AMRClient._payload`, `ChannelSilentError` |  |
| `AMRClient.read_once` | [292–294](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_client.py#L292-L294) | `(channel: str, timeout: Optional[float]=None)` | `Any` | The next message on a channel. | `AMRClient.stream` |  |
| `AMRClient.get_status` | [300–307](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_client.py#L300-L307) | `()` | `dict` | Raw robot status (always available, about once a second). | `AMRClient.read_once` |  |
| `AMRClient.get_summary` | [309–335](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_client.py#L309-L335) | `(status: Optional[dict]=None)` | `dict` | Status decoded the way the web app's top bar shows it. | `AMRClient.get_status` |  |
| `AMRClient.format_summary` `@staticmethod` | [338–344](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_client.py#L338-L344) | `(d: dict)` | `str` | One-line text for a get_summary() result. |  |  |
| `AMRClient.watch_status` | [346–352](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_client.py#L346-L352) | `()` | `None` | Print a status line about once a second until Ctrl+C. | `AMRClient.stream`, `AMRClient.format_summary`, `AMRClient.get_summary` |  |
| `AMRClient.get_errors` | [354–356](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_client.py#L354-L356) | `()` | `dict` | Current {'errors': [...], 'warnings': [...]}. | `AMRClient.read_once` |  |
| `AMRClient.clear_errors` | [358–360](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_client.py#L358-L360) | `()` | `None` | Clear errors and warnings (the web app's 'clear' button). | `AMRClient._ws_send` |  |
| `AMRClient.get_pose` | [362–377](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_client.py#L362-L377) | `(wait: float=3.0)` | `dict` | Robot pose {x, y, angle, confidence, localized, source}, angle in radians. | `AMRClient.read_once`, `AMRClient.get_status` |  |
| `AMRClient.get_params` | [383–385](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_client.py#L383-L385) | `()` | `dict` | Robot/app parameters: robot_dimensions, lidar_offsets, zoom limits... | `AMRClient._http` |  |
| `AMRClient.get_live_map` | [387–390](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_client.py#L387-L390) | `()` | `dict` | The active map: {status, data: {header, normalPosList, advancedPointList (stations), advancedCurveList (paths), advancedAreaList, reflectorList}}. | `AMRClient._http` |  |
| `AMRClient.list_maps` | [392–395](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_client.py#L392-L395) | `()` | `list` | Every saved map as [{id, is_live, map: {...}}]. | `AMRClient._http` |  |
| `AMRClient.summarize_map` `@staticmethod` | [398–413](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_client.py#L398-L413) | `(m: dict)` | `dict` | Name and counts for a map from list_maps() or get_live_map()['data']. |  |  |
| `AMRClient.map_summaries` | [415–417](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_client.py#L415-L417) | `()` | `list` | One summary per saved map (see summarize_map). | `AMRClient.summarize_map`, `AMRClient.list_maps` |  |
| `AMRClient.get_map` | [419–424](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_client.py#L419-L424) | `(map_id: Any)` | `dict` | One saved map by id, as {id, is_live, map: {...}}. | `AMRClient.list_maps` |  |
| `AMRClient.export_map` | [426–433](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_client.py#L426-L433) | `(path: str, map_id: Any=None)` | `str` | Write the live map (or saved map `map_id`) to a JSON file. | `AMRClient.get_live_map`, `AMRClient.get_map` |  |
| `AMRClient.save_map` | [435–437](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_client.py#L435-L437) | `(map_data: dict, is_live: bool=False)` | `dict` | Upload a map {header, normalPosList, advanced*List, reflectorList}. | `AMRClient._http` |  |
| `AMRClient.set_live_map` | [439–441](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_client.py#L439-L441) | `(map_id: Any)` | `dict` | Make a saved map the active one. | `AMRClient._http` |  |
| `AMRClient.delete_map` | [443–444](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_client.py#L443-L444) | `(map_id: Any)` | `dict` |  | `AMRClient._http` |  |
| `AMRClient.delete_maps` | [446–447](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_client.py#L446-L447) | `(map_ids: list)` | `dict` |  | `AMRClient._http` |  |
| `AMRClient.get_lidar_scan` | [453–456](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_client.py#L453-L456) | `(timeout: float=3.0)` | `dict` | One raw scan: angle_min, angle_increment, ranges, ... | `AMRClient.read_once` |  |
| `AMRClient.lidar_to_points` | [458–488](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_client.py#L458-L488) | `(scan: dict, pose: Optional[dict]=None, use_mount_angle: bool=True)` | `list` | Convert a scan to [(x, y), ...] the same way the web app draws it. |  |  |
| `AMRClient.get_lidar_points` | [490–493](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_client.py#L490-L493) | `(in_map_frame: bool=True, timeout: float=3.0)` | `list` | Latest scan as [(x, y), ...], in map coordinates by default. | `AMRClient.get_lidar_scan`, `AMRClient.lidar_to_points`, `AMRClient.get_pose` |  |
| `AMRClient.auto_relocate` | [499–501](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_client.py#L499-L501) | `()` | `Any` | Let the robot find its own position on the live map. | `AMRClient._http` |  |
| `AMRClient.relocate` | [503–506](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_client.py#L503-L506) | `(x: float, y: float, theta: float)` | `Optional[dict]` | Tell the robot where it is (the web app's Relocation button). | `AMRClient._ws_request` |  |
| `AMRClient.relocate_rest` | [508–511](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_client.py#L508-L511) | `(x: float, y: float, theta: float)` | `Any` | Same as relocate(), over HTTP. | `AMRClient._http` |  |
| `AMRClient.navigate_to_point` | [517–522](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_client.py#L517-L522) | `(x: float, y: float, theta: float)` | `Optional[dict]` | Drive to a map point. | `AMRClient._ws_request` |  |
| `AMRClient.navigate_to_station` | [524–528](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_client.py#L524-L528) | `(station: str, previous_node: str='-1')` | `Optional[dict]` | Drive along the paths to a station such as "LM1". | `AMRClient._ws_request` |  |
| `AMRClient.cancel_navigation` | [530–532](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_client.py#L530-L532) | `()` | `Optional[dict]` | Stop the current navigation goal. | `AMRClient._ws_request` |  |
| `AMRClient.start_mapping` | [538–540](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_client.py#L538-L540) | `()` | `Any` | Start building a new map. | `AMRClient._http` |  |
| `AMRClient.stop_mapping` | [542–543](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_client.py#L542-L543) | `()` | `Any` |  | `AMRClient._http` |  |
| `AMRClient.get_mapping_data` | [545–547](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_client.py#L545-L547) | `(timeout: Optional[float]=None)` | `dict` | The map being built: {map: {header, normalPosList}, path: [...]}. | `AMRClient.read_once` |  |
| `AMRClient.auto_align_angle` | [549–554](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_client.py#L549-L554) | `()` | `float` | Angle (radians) that squares the new map to the axes; 0 on failure. | `AMRClient._http` |  |
| `AMRClient.save_mapping` | [556–601](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_client.py#L556-L601) | `(is_live: bool=False, align: bool=True, name: Optional[str]=None, relocate_after: bool=...)` | `dict` | Save the map being built, exactly like the Mapping page's Save button. | `AMRClient.get_mapping_data`, `AMRClient.read_once`, `AMRClient.get_pose`, `AMRClient.auto_align_angle`, `rotate_point`, `AMRClient._http`, `AMRClient.stop_mapping`, `AMRClient.relocate_rest` |  |
| `AMRClient.drive` | [607–629](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_client.py#L607-L629) | `(linear_x: float, angular_z: float, duration: float, rate_hz: float=10.0)` | `None` | Drive for `duration` seconds (m/s, rad/s), then stop. | `AMRClient._ws_open`, `AMRClient._payload` |  |
| `AMRClient.get_tasks` | [635–637](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_client.py#L635-L637) | `(name: str='default')` | `dict` | Saved task chains. | `AMRClient._http` |  |
| `AMRClient.save_tasks` | [639–640](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_client.py#L639-L640) | `(tasks: list, name: str='default')` | `dict` |  | `AMRClient._http` |  |
| `AMRClient.mission_status` | [642–650](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_client.py#L642-L650) | `(max_messages: int=1)` | `Iterator[Any]` | Task-chain progress: items {Task_name, Task_status} (see TASK_STATUS). | `AMRClient._ws_open`, `AMRClient._payload` |  |
| `AMRClient.get_sounds` | [652–662](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_client.py#L652-L662) | `()` | `Any` | Sound list (this socket expects the api id without a 'request' wrapper). | `AMRClient._ws_open` |  |

#### `amr_gui.py`

1424 lines · 10 classes, 73 methods, 19 functions · [source at 51665d8](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py) · agents: [AG09](AG09_AMR_Agent_App.md) · status: Implemented · real-hardware use reported (not verifiable from code)


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `transform` | [76–79](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L76-L79) | `(points, x: float, y: float, angle: float)` | `list` | Rotate points by `angle` and move them to (x, y). |  |  |
| `rectangle` | [82–84](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L82-L84) | `(length: float, width: float)` | `list` |  |  |  |
| `robot_shapes` | [87–97](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L87-L97) | `(length: float, width: float)` |  | Robot outline in robot coordinates (front = +x): dark body, yellow front, panel. |  |  |
| `station_shapes` | [100–107](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L100-L107) | `(w: float, h: float, border: float=0.03)` |  | Station marker like the web app: framed rectangle, direction arrow, centre dot. | `rectangle` |  |
| `bezier_points` | [110–117](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L110-L117) | `(p0, p1, p2, p3, n=40)` |  |  |  |  |
| `arc_points` | [120–134](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L120-L134) | `(p0, p1, p2, n=40)` |  | Circular arc from p0 through p1 to p2. |  |  |
| `bspline_points` | [137–151](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L137-L151) | `(ctrl, degree, knots, n=60)` |  |  |  |  |
| `path_points` | [154–169](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L154-L169) | `(path: dict, params: dict)` | `list` | Points along a map path (BezierPath, ArcPath, NURBS6 or StraightLine). | `bezier_points`, `arc_points`, `bspline_points` |  |
| `arrow_at_middle` | [172–178](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L172-L178) | `(points: list, size: float=0.18)` | `list` | Small triangle at the middle of a path, pointing along it. | `transform` |  |
| **class `LiveData`** | [185–237](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L185-L237) |  |  | Follows the robot's live channels in background threads. |  |  |
| `LiveData.__init__` | [196–202](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L196-L202) | `(host: str)` |  |  |  |  |
| `LiveData.start` | [204–206](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L204-L206) | `()` | `None` |  |  |  |
| `LiveData.stop` | [208–210](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L208-L210) | `()` | `None` | Ask all threads to finish (they exit within a few seconds). |  |  |
| `LiveData._follow` | [212–227](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L212-L227) | `(key: str, channel: str)` | `None` |  | `amr_client.py:AMRClient` |  |
| `LiveData.snapshot` | [229–237](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L229-L237) | `()` | `dict` | Fresh values only, plus 'online' and 'error'. |  |  |
| `run_in_background` | [240–247](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L240-L247) | `(results: queue.Queue, tag: str, func, *args)` | `None` | Run func(*args) in a thread and put (tag, ok, result) on the queue. |  |  |
| **class `Tooltip`** | [254–275](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L254-L275) |  |  |  |  |  |
| `Tooltip.__init__` | [255–258](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L255-L258) | `(widget, text_func)` |  |  |  |  |
| `Tooltip.show` | [260–270](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L260-L270) | `(_event=None)` |  |  |  |  |
| `Tooltip.hide` | [272–275](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L272-L275) | `(_event=None)` |  |  |  |  |
| `card` | [278–280](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L278-L280) | `(parent, **kw)` | `tk.Frame` | A light panel with a thin border, like the web app's floating boxes. |  |  |
| `plain_button` | [283–287](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L283-L287) | `(parent, text, command)` | `tk.Button` |  |  |  |
| `set_window_icon` | [290–297](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L290-L297) | `(win)` | `None` | Small robot icon instead of Tk's default feather. |  |  |
| `style_ttk` | [300–310](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L300-L310) | `(win)` | `None` |  |  |  |
| `cancel_timers` | [313–319](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L313-L319) | `(win)` | `None` | Cancel every pending after() timer of this Tk interpreter (before closing a window). |  |  |
| `center_window` | [322–332](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L322-L332) | `(win, over=None)` | `None` | Place a window (at its natural size) in the middle of the screen or of another window. |  |  |
| `green_button` | [335–338](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L335-L338) | `(parent, text, command)` | `tk.Button` |  |  |  |
| **class `StatusIcon`** | [341–372](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L341-L372) | bases: tk.Canvas |  | Vector status icons drawn like the web app's top bar. |  |  |
| `StatusIcon.__init__` | [344–346](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L344-L346) | `(parent, kind: str)` |  |  |  |  |
| `StatusIcon.draw` | [348–372](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L348-L372) | `(color: str, level: float=1.0)` | `None` |  |  |  |
| **class `ViewButton`** | [375–411](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L375-L411) | bases: tk.Canvas |  | Round icon button for the map view options (pan, fit, zoom in, zoom out). |  |  |
| `ViewButton.__init__` | [378–383](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L378-L383) | `(parent, kind: str, command, tooltip: str)` |  |  | `Tooltip`, `ViewButton.draw` |  |
| `ViewButton.set_active` | [385–387](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L385-L387) | `(active: bool)` | `None` |  | `ViewButton.draw` |  |
| `ViewButton.draw` | [389–411](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L389-L411) | `()` | `None` |  |  |  |
| **class `MapViewPage`** | [418–850](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L418-L850) | bases: tk.Frame |  |  |  |  |
| `MapViewPage.__init__` | [419–437](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L419-L437) | `(parent, app: 'AMRAgentApp')` |  |  | `MapViewPage._build_canvas`, `MapViewPage._build_dynamic_layers`, `MapViewPage._build_overlays` |  |
| `MapViewPage._build_canvas` | [440–454](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L440-L454) | `()` | `None` |  | `MapViewPage._set_view`, `MapViewPage._get_view` |  |
| `MapViewPage._build_dynamic_layers` | [456–475](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L456-L475) | `()` | `None` |  |  |  |
| `MapViewPage._build_overlays` | [477–530](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L477-L530) | `()` | `None` |  | `Tooltip`, `card`, `StatusIcon`, `ViewButton`, `MapViewPage.zoom`, `MapViewPage.toggle_panel`, `MapViewPage._build_panel`, `green_button` |  |
| `MapViewPage._build_panel` | [532–551](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L532-L551) | `()` | `tk.Frame` |  | `card`, `green_button` |  |
| `MapViewPage.set_map` | [554–631](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L554-L631) | `(params: dict, m: dict)` | `None` | Draw a newly loaded map (the parts that don't move). | `MapViewPage._add_static`, `path_points`, `arrow_at_middle`, `station_shapes`, `transform`, `MapViewPage.apply_layer_visibility`, `MapViewPage.fit_view` |  |
| `MapViewPage._add_static` | [633–635](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L633-L635) | `(layer: str, artist)` | `None` |  |  |  |
| `MapViewPage.map_failed` | [637–644](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L637-L644) | `(error: Exception)` | `None` |  |  |  |
| `MapViewPage.refresh` | [647–701](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L647-L701) | `(snap: dict, blink: bool)` | `None` |  | `MapViewPage._update_badge`, `MapViewPage._update_status_bar`, `robot_shapes`, `MapViewPage._robot_size`, `transform`, `MapViewPage._set_points`, `amr_client.py:robot_to_map`, `rectangle` (+1) |  |
| `MapViewPage._robot_size` | [703–705](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L703-L705) | `()` |  |  |  |  |
| `MapViewPage._set_points` `@staticmethod` | [708–709](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L708-L709) | `(line, points)` | `None` |  |  |  |
| `MapViewPage._update_badge` | [711–726](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L711-L726) | `(snap: dict)` | `None` |  |  |  |
| `MapViewPage._update_status_bar` | [728–757](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L728-L757) | `(s: dict \| None, blink: bool)` | `None` |  |  |  |
| `MapViewPage.mark_dirty` | [760–761](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L760-L761) | `()` | `None` |  |  |  |
| `MapViewPage.apply_layer_visibility` | [763–768](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L763-L768) | `()` | `None` |  |  |  |
| `MapViewPage._get_view` | [770–773](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L770-L773) | `()` |  | Current view as (centre x, centre y, width in metres). |  |  |
| `MapViewPage._set_view` | [775–781](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L775-L781) | `(cx: float, cy: float, width: float)` | `None` | Show `width` metres around (cx, cy), same scale on both axes. |  |  |
| `MapViewPage.fit_view` | [786–797](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L786-L797) | `()` | `None` |  | `MapViewPage._set_view` |  |
| `MapViewPage.zoom` | [799–810](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L799-L810) | `(factor: float, px: float \| None=None, py: float \| None=None)` | `None` | Zoom by `factor` (&lt; 1 zooms in), keeping the point (px, py) still. | `MapViewPage._get_view`, `MapViewPage._set_view` |  |
| `MapViewPage.center_on` | [812–813](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L812-L813) | `(x: float, y: float)` | `None` |  | `MapViewPage._set_view`, `MapViewPage._get_view` |  |
| `MapViewPage.toggle_pan` | [815–817](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L815-L817) | `()` | `None` |  |  |  |
| `MapViewPage.toggle_panel` | [819–827](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L819-L827) | `()` | `None` |  |  |  |
| `MapViewPage._on_scroll` | [830–832](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L830-L832) | `(event)` | `None` |  | `MapViewPage.zoom` |  |
| `MapViewPage._on_press` | [834–838](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L834-L838) | `(event)` | `None` |  | `MapViewPage._get_view` |  |
| `MapViewPage._on_release` | [840–841](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L840-L841) | `(_event)` | `None` |  |  |  |
| `MapViewPage._on_motion` | [843–850](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L843-L850) | `(event)` | `None` |  | `MapViewPage._set_view` |  |
| **class `StatusPage`** | [857–955](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L857-L955) | bases: tk.Frame |  |  |  |  |
| `StatusPage.__init__` | [876–915](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L876-L915) | `(parent, app: 'AMRAgentApp')` |  |  | `card`, `green_button` |  |
| `StatusPage.refresh` | [917–952](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L917-L952) | `(snap: dict, _blink: bool)` | `None` |  |  |  |
| `StatusPage.clear_errors` | [954–955](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L954-L955) | `()` | `None` |  | `run_in_background`, `amr_client.py:AMRClient` |  |
| **class `MapsPage`** | [962–1041](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L962-L1041) | bases: tk.Frame |  |  |  |  |
| `MapsPage.__init__` | [966–992](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L966-L992) | `(parent, app: 'AMRAgentApp')` |  |  | `green_button`, `card` |  |
| `MapsPage.on_show` | [994–996](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L994-L996) | `()` | `None` |  | `MapsPage.load` |  |
| `MapsPage.refresh` | [998–999](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L998-L999) | `(_snap: dict, _blink: bool)` | `None` |  |  |  |
| `MapsPage.load` | [1001–1004](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L1001-L1004) | `()` | `None` |  | `run_in_background`, `amr_client.py:AMRClient` |  |
| `MapsPage.show_maps` | [1006–1014](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L1006-L1014) | `(maps: list)` | `None` |  |  |  |
| `MapsPage.show_error` | [1016–1017](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L1016-L1017) | `(error: Exception)` | `None` |  |  |  |
| `MapsPage.export_selected` | [1019–1026](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L1019-L1026) | `()` | `None` |  | `MapsPage._save` |  |
| `MapsPage.export_live` | [1028–1033](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L1028-L1033) | `()` | `None` |  | `MapsPage._save` |  |
| `MapsPage._save` | [1035–1041](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L1035-L1041) | `(body: dict, default_name: str)` | `None` |  |  |  |
| **class `ConnectForm`** | [1048–1198](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L1048-L1198) | bases: tk.Frame |  | Asks for the robot's IP address, can search the network, and tests the address. |  |  |
| `ConnectForm.__init__` | [1051–1098](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L1051-L1098) | `(parent, on_connected, on_cancel=None)` |  |  | `amr_client.py:recent_hosts`, `ConnectForm.connect`, `ConnectForm._address_edited`, `plain_button`, `green_button` |  |
| `ConnectForm.destroy` | [1100–1102](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L1100-L1102) | `()` | `None` |  |  |  |
| `ConnectForm.connect` | [1105–1115](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L1105-L1115) | `()` | `None` |  | `amr_client.py:normalize_host`, `ConnectForm._say`, `ConnectForm._finish`, `ConnectForm._busy`, `run_in_background`, `amr_client.py:check_robot` |  |
| `ConnectForm.search` | [1117–1137](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L1117-L1137) | `()` | `None` |  | `amr_client.py:local_subnets`, `amr_client.py:normalize_host`, `ConnectForm._say`, `ConnectForm._busy`, `run_in_background`, `amr_client.py:find_robots` |  |
| `ConnectForm._poll` | [1140–1176](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L1140-L1176) | `()` | `None` |  | `ConnectForm._busy`, `ConnectForm._finish`, `amr_client.py:normalize_host`, `ConnectForm._say` |  |
| `ConnectForm._finish` | [1178–1180](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L1178-L1180) | `(host: str)` | `None` |  | `amr_client.py:remember_host` |  |
| `ConnectForm._address_edited` | [1182–1185](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L1182-L1185) | `()` | `None` |  | `amr_client.py:normalize_host` |  |
| `ConnectForm._pick_found` | [1187–1190](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L1187-L1190) | `(_event=None)` | `None` |  |  |  |
| `ConnectForm._busy` | [1192–1195](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L1192-L1195) | `(busy: bool)` | `None` |  |  |  |
| `ConnectForm._say` | [1197–1198](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L1197-L1198) | `(text: str, color: str=MUTED)` | `None` |  |  |  |
| **class `ConnectWindow`** | [1201–1219](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L1201-L1219) | bases: tk.Tk |  | The window shown at start-up. |  |  |
| `ConnectWindow.__init__` | [1204–1214](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L1204-L1214) | `()` |  |  | `set_window_icon`, `style_ttk`, `ConnectForm`, `center_window` |  |
| `ConnectWindow._done` | [1216–1219](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L1216-L1219) | `(host: str)` | `None` |  | `cancel_timers` |  |
| `ask_for_host` | [1222–1226](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L1222-L1226) | `()` |  | Show the Connect window and return the chosen address (None if closed). | `ConnectWindow` |  |
| **class `AMRAgentApp`** | [1233–1404](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L1233-L1404) | bases: tk.Tk |  |  |  |  |
| `AMRAgentApp.__init__` | [1236–1274](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L1236-L1274) | `(host: str)` |  |  | `amr_client.py:AMRClient`, `LiveData`, `set_window_icon`, `style_ttk`, `AMRAgentApp._build_navbar`, `AMRAgentApp._build_sidebar`, `MapViewPage`, `StatusPage` (+3) |  |
| `AMRAgentApp._build_navbar` | [1277–1295](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L1277-L1295) | `()` | `None` |  | `AMRAgentApp.toggle_sidebar`, `AMRAgentApp.change_robot`, `Tooltip` |  |
| `AMRAgentApp._build_sidebar` | [1297–1316](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L1297-L1316) | `(parent)` | `None` |  | `AMRAgentApp.show_page` |  |
| `AMRAgentApp.change_robot` | [1318–1334](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L1318-L1334) | `()` | `None` | Ask for another address; the window reopens connected to it. | `AMRAgentApp.destroy`, `ConnectForm`, `center_window` |  |
| `AMRAgentApp.destroy` | [1336–1340](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L1336-L1340) | `()` | `None` |  | `cancel_timers` |  |
| `AMRAgentApp.toggle_sidebar` | [1342–1347](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L1342-L1347) | `()` | `None` |  |  |  |
| `AMRAgentApp.show_page` | [1349–1361](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L1349-L1361) | `(key: str)` | `None` |  |  |  |
| `AMRAgentApp.load_live_map` | [1364–1368](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L1364-L1368) | `()` | `None` |  | `amr_client.py:AMRClient`, `run_in_background` |  |
| `AMRAgentApp._handle_results` | [1370–1388](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L1370-L1388) | `()` | `None` |  |  |  |
| `AMRAgentApp._tick` | [1390–1404](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L1390-L1404) | `()` | `None` |  | `AMRAgentApp._handle_results` |  |
| `run` | [1407–1419](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_gui.py#L1407-L1419) | `(host=None)` | `None` | Open AMR Agent. | `amr_client.py:normalize_host`, `ask_for_host`, `amr_client.py:remember_host`, `AMRAgentApp` |  |

#### `scheduler_link.py`

1074 lines · 6 classes, 42 methods, 17 functions · [source at 51665d8](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py) · agents: [AG09](AG09_AMR_Agent_App.md), [AG04](AG04_AMR_Subsystem_Agent.md) · status: Implemented · unit-tested

> scheduler_link.py - connects AMR Agent to the Task Scheduler.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `done` | [98–99](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L98-L99) | `(result: Optional[Dict[str, Any]]=None)` | `Dict[str, Any]` |  |  |  |
| `failed` | [102–103](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L102-L103) | `(error: str)` | `Dict[str, Any]` |  |  |  |
| `cancelled` | [106–107](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L106-L107) | `(reason: str='cancelled')` | `Dict[str, Any]` |  |  |  |
| `_flag` | [114–117](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L114-L117) | `(raw: Optional[str], default: bool)` | `bool` |  |  |  |
| **class `BrokerSettings`** | [120–167](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L120-L167) |  |  | MQTT broker, run mode and topic namespace, read like the scheduler reads them, so the scheduler's .env works here unchanged. |  |  |
| `BrokerSettings.__init__` | [124–145](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L124-L145) | `(env: Optional[Dict[str, str]]=None, test_mode: bool=False)` |  |  | `_flag` |  |
| `BrokerSettings.topic` | [147–148](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L147-L148) | `(name: str)` | `str` |  |  |  |
| `BrokerSettings.describe` | [150–153](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L150-L153) | `()` | `str` |  |  |  |
| `BrokerSettings.make_client` | [155–167](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L155-L167) | `(client_id: str, clean_session: bool=False, will: Optional[Tuple[str, dict]]=None)` |  |  |  | `will_set will[0]` |
| `load_env_file` | [170–180](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L170-L180) | `(path: str)` | `bool` | Load KEY=VALUE settings from a .env file. |  |  |
| **class `LocationError`** | [187–188](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L187-L188) | bases: ValueError |  | The location is unknown or has no usable coordinates. |  |  |
| `load_stations` | [191–199](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L191-L199) | `(path: str)` | `Dict[str, Any]` |  |  |  |
| `_num` | [202–203](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L202-L203) | `(v: Any)` | `bool` |  |  |  |
| `has_pose` | [206–207](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L206-L207) | `(entry: Any)` | `bool` |  | `_num` |  |
| `assigned_locations` | [210–212](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L210-L212) | `(data: Dict[str, Any])` | `List[str]` | Location names that have a complete x, y, theta. | `has_pose` |  |
| `location_pose` | [215–228](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L215-L228) | `(data: Dict[str, Any], name: Any, xy_tol: float, yaw_tol_deg: float)` | `Tuple[float, float, float, float, float]` | (x, y, theta, xy tolerance m, yaw tolerance rad). | `LocationError`, `has_pose` |  |
| `wrap_angle` | [231–233](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L231-L233) | `(a: float)` | `float` | Angle in (-pi, pi]. |  |  |
| `pose_error` | [236–238](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L236-L238) | `(x: float, y: float, theta: float, gx: float, gy: float, gtheta: float)` | `Tuple[float, float]` | (distance in m, absolute heading error in rad). | `wrap_angle` |  |
| `locations_at` | [241–249](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L241-L249) | `(data: Dict[str, Any], x: float, y: float, theta: float, xy_tol: float, yaw_tol_deg: fl...)` | `List[str]` | Every location the robot is within tolerance of, nearest first. | `assigned_locations`, `location_pose`, `pose_error` |  |
| **class `RobotAPI`** | [256–276](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L256-L276) | bases: AMRClient |  | AMRClient that uses the ports and API key from the settings. |  |  |
| `RobotAPI.__init__` | [260–267](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L260-L267) | `(host: str, ports: Optional[Dict[str, int]]=None, api_key: Optional[str]=…, timeout: fl...)` |  |  |  |  |
| `RobotAPI._ws_open` | [269–270](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L269-L270) | `(port: int, path: str='', timeout: Optional[float]=None)` |  |  |  |  |
| `RobotAPI._http` | [272–273](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L272-L273) | `(method: str, path: str, port: int=PORT_REST, **kwargs)` | `Any` |  |  |  |
| `RobotAPI._payload` | [275–276](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L275-L276) | `(request: dict)` | `str` |  |  |  |
| **class `Navigator`** | [283–522](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L283-L522) |  |  | Turns one "navigate" step into robot commands and blocks until the robot is verified at the place, has failed, or the step was cancelled. |  |  |
| `Navigator.__init__` | [289–311](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L289-L311) | `(robot: Any, stations_file: str, cfg: Dict[str, Any])` |  |  |  |  |
| `Navigator._stations` | [314–315](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L314-L315) | `()` | `Dict[str, Any]` |  | `load_stations` |  |
| `Navigator._status` | [317–321](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L317-L321) | `(timeout: float)` | `Dict[str, Any]` |  |  |  |
| `Navigator._errors_text` | [323–329](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L323-L329) | `()` | `str` |  |  |  |
| `Navigator._moving` | [331–333](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L331-L333) | `(st: Dict[str, Any])` | `bool` |  |  |  |
| `Navigator._abort` | [335–340](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L335-L340) | `(why: str)` | `Dict[str, Any]` |  | `failed`, `Navigator._errors_text` |  |
| `Navigator._close` `@staticmethod` | [343–348](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L343-L348) | `(feed)` | `None` |  |  |  |
| `Navigator.execute` | [351–406](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L351-L406) | `(task: Dict[str, Any], cancel: threading.Event)` | `Dict[str, Any]` |  | `Navigator._stations`, `location_pose`, `failed`, `Navigator._status`, `Navigator._errors_text`, `Navigator._moving`, `Navigator._follow` |  |
| `Navigator._follow` | [408–474](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L408-L474) | `(gx, gy, gt, xy_tol, yaw_tol, target, cancel)` | `Dict[str, Any]` |  | `Navigator._abort`, `cancelled`, `Navigator._close`, `pose_error`, `Navigator._moving`, `done` |  |
| `Navigator.cancel` | [476–484](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L476-L484) | `()` | `None` | Stop the robot now (called from the MQTT thread when a cancel arrives). |  |  |
| `Navigator.get_state` | [487–522](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L487-L522) | `()` | `Dict[str, Any]` | What the heartbeat reports: ready, e-stop, battery, pose, where the robot is (at_location) and which locations have coordinates. | `Navigator._status`, `Navigator._stations`, `assigned_locations`, `locations_at`, `pose_error`, `Navigator._moving`, `_num` |  |
| **class `AnotherAgentRunning`** | [532–533](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L532-L533) | bases: RuntimeError |  | Another program already serves this robot's AMR topics. |  |  |
| **class `SchedulerLink`** | [536–916](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L536-L916) |  |  | Takes the scheduler's steps for one robot's AMR, runs them with a Navigator and reports results and heartbeats. |  |  |
| `SchedulerLink.__init__` | [540–576](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L540-L576) | `(navigator: Navigator, broker: BrokerSettings, robot_id: str='robot_01', subsystem: str...)` |  |  | `SchedulerLink._guarded` |  |
| `SchedulerLink._guarded` `@staticmethod` | [579–585](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L579-L585) | `(fn)` |  |  |  |  |
| `SchedulerLink._on_connect` | [588–596](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L588-L596) | `(client, userdata, flags, reason_code, properties=None)` |  |  | `SchedulerLink._publish_heartbeat` | `subscribe [(self.task_topic, 1), (self.state_filter, 1)]` |
| `SchedulerLink._on_disconnect` | [598–601](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L598-L601) | `(client, userdata, flags, reason_code, properties=None)` |  |  |  |  |
| `SchedulerLink._on_message` | [603–623](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L603-L623) | `(client, userdata, msg)` |  |  | `SchedulerLink._dispatch`, `SchedulerLink._check_foreign` |  |
| `SchedulerLink._alive_foreign` | [626–631](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L626-L631) | `(payload: Any)` | `bool` | A recent "online" heartbeat on our state topic from someone else. | `_num` |  |
| `SchedulerLink._check_foreign` | [633–649](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L633-L649) | `(payload: Dict[str, Any], retained: bool)` | `None` | While serving: another agent started publishing on our state topic. | `SchedulerLink._alive_foreign`, `SchedulerLink._who`, `SchedulerLink._advice` |  |
| `SchedulerLink._note_probe` | [651–661](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L651-L661) | `(msg)` | `None` |  | `SchedulerLink._alive_foreign` |  |
| `SchedulerLink._wait_until_alone` | [663–710](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L663-L710) | `(probe: Any=None)` | `None` | Before connecting: make sure no other agent is already driving this AMR. | `SchedulerLink._guarded`, `SchedulerLink._note_probe`, `AnotherAgentRunning`, `SchedulerLink._refusal` | `subscribe self.state_topic` |
| `SchedulerLink._who` | [712–715](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L712-L715) | `(payload: Dict[str, Any])` | `str` |  |  |  |
| `SchedulerLink._advice` | [717–722](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L717-L722) | `(payload: Dict[str, Any])` | `str` |  |  |  |
| `SchedulerLink._refusal` | [724–726](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L724-L726) | `(payload: Dict[str, Any])` | `str` |  | `SchedulerLink._who`, `SchedulerLink._advice` |  |
| `SchedulerLink._publish_status` | [729–733](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L729-L733) | `(payload: Dict[str, Any], retain: bool=False)` | `None` |  |  | `publish self.status_topic` |
| `SchedulerLink._publish_heartbeat` | [735–755](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L735-L755) | `(refresh: bool=True)` | `None` | refresh=False re-sends the last robot state with the current busy flag (used from the MQTT thread, where a slow robot call would stall it). |  | `publish self.state_topic` |
| `SchedulerLink._dispatch` | [758–764](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L758-L764) | `(payload: Dict[str, Any])` | `None` |  | `SchedulerLink._handle_cancel`, `SchedulerLink._handle_task` |  |
| `SchedulerLink._interlock_problem` | [766–780](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L766-L780) | `()` | `Optional[str]` |  |  |  |
| `SchedulerLink._handle_task` | [782–820](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L782-L820) | `(task: Dict[str, Any])` | `None` |  | `SchedulerLink._publish_status`, `_num`, `SchedulerLink._interlock_problem`, `failed`, `SchedulerLink._remember`, `SchedulerLink._publish_heartbeat` |  |
| `SchedulerLink._run` | [822–839](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L822-L839) | `(task: Dict[str, Any], key, cancel: threading.Event)` | `None` |  | `failed`, `SchedulerLink._remember`, `SchedulerLink._publish_heartbeat`, `SchedulerLink._publish_status` |  |
| `SchedulerLink._handle_cancel` | [841–854](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L841-L854) | `(msg: Dict[str, Any])` | `None` |  | `SchedulerLink._remember` |  |
| `SchedulerLink._remember` | [856–859](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L856-L859) | `(key, result)` | `None` |  |  |  |
| `SchedulerLink.start_serving` | [862–866](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L862-L866) | `()` | `None` | Read the robot once and announce ourselves (again on every reconnect). | `SchedulerLink._publish_heartbeat` |  |
| `SchedulerLink.run_forever` | [868–894](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L868-L894) | `()` | `int` | Check no other agent serves this AMR, connect, then serve until Ctrl+C. | `SchedulerLink._wait_until_alone`, `SchedulerLink.shutdown`, `SchedulerLink._publish_heartbeat` |  |
| `SchedulerLink.shutdown` | [896–916](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L896-L916) | `(connected: bool=True)` | `int` |  |  | `publish self.state_topic` |
| `_resolve` | [923–933](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L923-L933) | `(path: str, config_path: Optional[str])` | `str` | A relative path from a --config file: try the current folder, the config's folder, then its parent (the scheduler's layout: agents/x.json next to stations.json). |  |  |
| `load_settings` | [936–964](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L936-L964) | `(config_path: Optional[str]=None, robot_id: Optional[str]=None, host: Optional[str]=Non...)` | `Dict[str, Any]` | DEFAULTS, then a scheduler-style agent config (--config), then the command line. | `_resolve`, `amr_client.py:remembered_host` |  |
| `_probe_broker` | [967–1012](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L967-L1012) | `(broker: BrokerSettings, state_topic: str, timeout: float=5.0)` | `Dict[str, Any]` | Log in, read the AMR's current heartbeat, log out. | `_num` | `subscribe state_topic` |
| `run_from_cli` | [1015–1074](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L1015-L1074) | `(args)` | `int` | Entry point for `python amr_agent.py scheduler`. | `load_env_file`, `BrokerSettings`, `load_settings`, `load_stations`, `RobotAPI`, `Navigator`, `assigned_locations`, `_probe_broker` (+1) |  |
<!-- END GENERATED -->

## C. Execution workflow (scheduler link)

1. **Configuration.** `DEFAULTS` → optional scheduler-style agent file (`--config`, must be an `onix` driver) → command line ([`load_settings`](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L936-L966)). Broker settings come from `--env-file` or `.env` in the program folder.
2. **Pre-checks.** No robot address → exit 2. Stations file missing or invalid → exit 2. `--check` prints a JSON report (topics, locations with and without a pose, heartbeat preview, broker probe) and exits 0.
3. **Alone check.** A separate read-only MQTT connection reads the state topic. A live foreign heartbeat → refuse (`AnotherAgentRunning`). A retained one younger than 15 s → watch 16 s; if it keeps beating, refuse; otherwise take over ([L663–711](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L663-L711)).
4. **Serve.** Connect with a last will (`online: false`), publish a retained heartbeat every 5 s with `agent: "amr_agent"` and an `instance` id ([L735–755](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L735-L755)).
5. **Task admission** (same rules as the robot agent): duplicates re-send the stored result; busy, unsupported action, stale (`expires_at` + skew), and interlock (arm offline, busy or not in travel pose) are rejected with a retained `failed` status.
6. **Execute.** Read the station pose → refuse if e-stopped, not localized, in error or moving → send the goal → follow live status → `done` only after verified arrival; otherwise stop the robot and report `failed`.
7. **Shutdown.** Ctrl+C or SIGTERM: cancel the current step, publish `{"online": false, "detail": "agent stopped"}` and disconnect cleanly ([L896–916](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L896-L916)).

```mermaid
stateDiagram-v2
    [*] --> Probe: run_forever
    Probe --> Refuse: live foreign heartbeat
    Probe --> Watch: retained heartbeat younger than 15 s
    Watch --> Refuse: a live heartbeat arrives within 16 s
    Watch --> Serving: none arrives
    Probe --> Serving: no heartbeat
    Serving --> Running: task admitted (accepted)
    Running --> Serving: done / failed / cancelled (retained)
    Serving --> Stopping: another agent starts publishing
    Running --> Stopping: another agent starts publishing (cancel + stop robot)
    Serving --> Stopping: Ctrl+C / SIGTERM
    Refuse --> [*]
    Stopping --> [*]: "agent stopped" heartbeat, clean disconnect
```

*Figure: Scheduler-link life cycle, from `run_forever` and `_check_foreign`.*

## D. Communication

| Interface | Direction | Details | Source |
|---|---|---|---|
| `robots/<id>/amr/task` | subscribe | `{"type":"task", subtask_id, attempt, action:"navigate", zone, expires_at, …}` or `{"type":"cancel", …}` | [docstring L9–11](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L9-L11) |
| `robots/<id>/amr/status` | publish | `accepted`, then a retained terminal `done`/`failed`/`cancelled` | [L12–13](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L12-L13) |
| `robots/<id>/amr/state` | publish, retained, QoS 1 | heartbeat every 5 s; last will `online: false` | [L735–755](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L735-L755) |
| `robots/<id>/+/state` | subscribe | the arm's heartbeat, for the interlock | [L15](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L15) |
| TEST mode | — | `--test` prefixes every topic with `sim/` | [L17](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L17) |
| ONIX robot | HTTP + WebSocket | ports 3000, 4000, 7000 (see header) | [`amr_client.py`](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_client.py) |

The robot protocol was reverse-engineered from the vendor web app; there is no vendor specification in the project (KB 04 §4.1). Treat any field not used by the code as unknown.

## E. Commands

Run in the `amr-agent` folder (Windows: the same `python` commands in PowerShell; not tested here). Tags: [Command conventions](../../07_Command_Reference/Command_Conventions.md).

| Purpose | Command | Tag | Source |
|---|---|---|---|
| Install | `pip install -r requirements.txt` | `FROM-DOCS` | [ReadMe L20](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/ReadMe.md?plain=1#L20) |
| Help | `python amr_agent.py --help` | `VERIFIED` | run here |
| Help (TSA copy) | `python amr_tools/amr_agent.py --help` (in Task-Scheduler-Agent) | `VERIFIED` | run here |
| Desktop app | `python amr_agent.py` or `python amr_agent.py gui --host <robot-ip>` | `FROM-DOCS` `NEEDS-HW` | [ReadMe L29, L39](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/ReadMe.md?plain=1#L29-L39) |
| Find robots | `python amr_agent.py find` | `FROM-DOCS` `NEEDS-HW` | [ReadMe L59](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/ReadMe.md?plain=1#L59) |
| Status / live status | `python amr_agent.py status` · `python amr_agent.py watch` (Ctrl+C stops) | `FROM-DOCS` `NEEDS-HW` | [ReadMe L61–62](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/ReadMe.md?plain=1#L61-L62) |
| Maps / export / lidar | `python amr_agent.py maps` · `python amr_agent.py export live.json` · `python amr_agent.py lidar` | `FROM-DOCS` `NEEDS-HW` | [ReadMe L63–65](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/ReadMe.md?plain=1#L63-L65) |
| Check the link (nothing moves) | `python amr_agent.py scheduler --stations FILE --check` | `FROM-DOCS` `NEEDS-HW` (robot address and broker) | [ReadMe L95](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/ReadMe.md?plain=1#L95) |
| Serve the scheduler (**moves the robot**) | `python amr_agent.py scheduler --stations ../Task-Scheduler-Agent/stations.json` | `FROM-DOCS` `NEEDS-HW` | [ReadMe L89](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/ReadMe.md?plain=1#L89) |
| TEST-mode topics | `python amr_agent.py scheduler --stations FILE --test` | `FROM-DOCS` `NEEDS-HW` | [ReadMe L96](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/ReadMe.md?plain=1#L96) |
| Use the TSA agent file | `python amr_agent.py scheduler --config ../Task-Scheduler-Agent/agents/robot_01_amr.json` | `FROM-DOCS` `NEEDS-HW` | [ReadMe L97](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/ReadMe.md?plain=1#L97) |
| Unit tests (no robot, no broker) | `python -m unittest test_scheduler_link -v` | `VERIFIED` (run here as `-m unittest -q test_scheduler_link`: OK, about 15 s) | [ReadMe L122](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/ReadMe.md?plain=1#L122) |
| Debug logging | set `LOG_LEVEL=DEBUG` before `scheduler` | `FROM-DOCS` (read in [`run_from_cli`](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/scheduler_link.py#L1017)) | code |

## Status, limitations and open points

- **Two implementations of the AMR subsystem agent** exist: AG04 (`robot_agent` + `drivers/onix.py`) and this scheduler link. They share the contract and the defaults, but they are separate code. Decide which one is deployed (unresolved question U-AMR-1 in [Unresolved questions](../../13_Appendices/Unresolved_Questions.md)).
- The TSA copy in `amr_tools/` is behind the amr-agent repository (no `scheduler` command).
- Three locations in `stations.json` have no pose (`package_area`, `waste_area`, `rest_position`), so `navigate` to them fails until they are measured on site ([AG04](AG04_AMR_Subsystem_Agent.md)).
- No screenshot of the desktop app is included: it needs the robot, and no capture exists in the repositories.
