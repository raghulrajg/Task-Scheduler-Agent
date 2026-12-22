# Function reference: Task-Scheduler-Agent

> **Generated** by `tools/gen_reference.py`. Do not edit by hand; run the generator again instead.  
> Source: [`raghulrajg/Task-Scheduler-Agent`](https://github.com/raghulrajg/Task-Scheduler-Agent) branch `claude/sim-hw-integration` at commit [`367b762`](https://github.com/raghulrajg/Task-Scheduler-Agent/tree/367b7622cb903918a2052c739a37d2c150dc50e0) (2026-12-19).  
> 93 source files · 20,108 lines · 79 classes · 578 methods · 611 functions. Line links open the exact lines on GitHub at that commit.

How to read the tables: **Inputs** is the call signature without `self` (default values that look like secrets are shown as `…`). **Output** is the return annotation, empty when the code has none. **Calls in this repository** lists functions of the same repository that the body calls (static analysis; dynamic calls are not seen). **MQTT** lists `publish`/`subscribe` calls in the body with their topic expression. Test files are listed compactly.

## Files

- [`allocator.py`](#allocatorpy) (42 lines)
- [`amr_tools/amr_agent.py`](#amr_toolsamr_agentpy) (184 lines)
- [`amr_tools/amr_client.py`](#amr_toolsamr_clientpy) (662 lines)
- [`amr_tools/amr_gui.py`](#amr_toolsamr_guipy) (1424 lines)
- [`amr_tools/live_view.py`](#amr_toolslive_viewpy) (304 lines)
- [`amr_tools/onix_client.py`](#amr_toolsonix_clientpy) (656 lines)
- [`config.py`](#configpy) (110 lines)
- [`drivers/__init__.py`](#drivers__init__py) (61 lines)
- [`drivers/base.py`](#driversbasepy) (68 lines)
- [`drivers/conveyor.py`](#driversconveyorpy) (342 lines)
- [`drivers/dobot.py`](#driversdobotpy) (338 lines)
- [`drivers/http_amr.py`](#drivershttp_amrpy) (296 lines)
- [`drivers/inspection.py`](#driversinspectionpy) (155 lines)
- [`drivers/mir.py`](#driversmirpy) (233 lines)
- [`drivers/mqtt_inspection.py`](#driversmqtt_inspectionpy) (180 lines)
- [`drivers/onix.py`](#driversonixpy) (370 lines)
- [`drivers/sim.py`](#driverssimpy) (68 lines)
- [`drivers/ur.py`](#driversurpy) (282 lines)
- [`drivers/util.py`](#driversutilpy) (50 lines)
- [`launch.py`](#launchpy) (454 lines)
- [`manual_runner.py`](#manual_runnerpy) (79 lines)
- [`modes.py`](#modespy) (22 lines)
- [`mqtt_client.py`](#mqtt_clientpy) (111 lines)
- [`mqtt_common.py`](#mqtt_commonpy) (117 lines)
- [`offline_demo.py`](#offline_demopy) (454 lines)
- [`reasoning_agent.py`](#reasoning_agentpy) (234 lines)
- [`robot_agent.py`](#robot_agentpy) (387 lines)
- [`robot_registry.py`](#robot_registrypy) (314 lines)
- [`scheduler.py`](#schedulerpy) (688 lines)
- [`scheduler_service.py`](#scheduler_servicepy) (140 lines)
- [`simulation/__init__.py`](#simulation__init__py) (1 lines)
- [`simulation/gui/__init__.py`](#simulationgui__init__py) (1 lines)
- [`simulation/gui/server.py`](#simulationguiserverpy) (454 lines)
- [`simulation/gui/static/app.js`](#simulationguistaticappjs) (525 lines)
- [`simulation/recorder/__init__.py`](#simulationrecorder__init__py) (1 lines)
- [`simulation/recorder/recorder.py`](#simulationrecorderrecorderpy) (309 lines)
- [`simulation/tools/__init__.py`](#simulationtools__init__py) (1 lines)
- [`simulation/tools/healthcheck.py`](#simulationtoolshealthcheckpy) (213 lines)
- [`simulation/tools/mock_ollama.py`](#simulationtoolsmock_ollamapy) (95 lines)
- [`simulation/tools/report.py`](#simulationtoolsreportpy) (415 lines)
- [`simulation/tools/scenarios.py`](#simulationtoolsscenariospy) (480 lines)
- [`simulation/tools/smoke_test.py`](#simulationtoolssmoke_testpy) (135 lines)
- [`simulation/twin/__init__.py`](#simulationtwin__init__py) (1 lines)
- [`simulation/twin/dobot.py`](#simulationtwindobotpy) (214 lines)
- [`simulation/twin/engine.py`](#simulationtwinenginepy) (312 lines)
- [`simulation/twin/feedback.py`](#simulationtwinfeedbackpy) (178 lines)
- [`simulation/twin/noise.py`](#simulationtwinnoisepy) (107 lines)
- [`simulation/twin/onix.py`](#simulationtwinonixpy) (78 lines)
- [`simulation/twin/persist.py`](#simulationtwinpersistpy) (233 lines)
- [`simulation/twin/world.py`](#simulationtwinworldpy) (406 lines)
- [`stations.py`](#stationspy) (169 lines)
- [`task_decomposer.py`](#task_decomposerpy) (143 lines)
- [`tests/conftest.py`](#testsconftestpy) (102 lines)
- [`tests/fake_amr.py`](#testsfake_amrpy) (113 lines)
- [`tests/fake_dobot.py`](#testsfake_dobotpy) (106 lines)
- [`tests/fake_ur.py`](#testsfake_urpy) (126 lines)
- [`tests/mqtt_fixtures.py`](#testsmqtt_fixturespy) (118 lines)
- [`tests/test_conveyor.py`](#teststest_conveyorpy) (659 lines)
- [`tests/test_dobot.py`](#teststest_dobotpy) (158 lines)
- [`tests/test_drivers.py`](#teststest_driverspy) (292 lines)
- [`tests/test_gui_links.py`](#teststest_gui_linkspy) (156 lines)
- [`tests/test_healthcheck.py`](#teststest_healthcheckpy) (124 lines)
- [`tests/test_http_amr.py`](#teststest_http_amrpy) (140 lines)
- [`tests/test_integration_mqtt.py`](#teststest_integration_mqttpy) (444 lines)
- [`tests/test_locations.py`](#teststest_locationspy) (182 lines)
- [`tests/test_mir_emulator.py`](#teststest_mir_emulatorpy) (103 lines)
- [`tests/test_modes.py`](#teststest_modespy) (53 lines)
- [`tests/test_mqtt_scanner.py`](#teststest_mqtt_scannerpy) (131 lines)
- [`tests/test_onix.py`](#teststest_onixpy) (188 lines)
- [`tests/test_recorder.py`](#teststest_recorderpy) (148 lines)
- [`tests/test_report.py`](#teststest_reportpy) (162 lines)
- [`tests/test_robot_agent.py`](#teststest_robot_agentpy) (195 lines)
- [`tests/test_scenarios.py`](#teststest_scenariospy) (115 lines)
- [`tests/test_scheduler.py`](#teststest_schedulerpy) (407 lines)
- [`tests/test_stations.py`](#teststest_stationspy) (94 lines)
- [`tests/test_tools.py`](#teststest_toolspy) (88 lines)
- [`tests/test_twin.py`](#teststest_twinpy) (116 lines)
- [`tests/test_twin_feedback.py`](#teststest_twin_feedbackpy) (140 lines)
- [`tests/test_twin_noise.py`](#teststest_twin_noisepy) (159 lines)
- [`tests/test_twin_persist.py`](#teststest_twin_persistpy) (288 lines)
- [`tests/test_validation.py`](#teststest_validationpy) (48 lines)
- [`tools/__init__.py`](#tools__init__py) (1 lines)
- [`tools/amr_stations.py`](#toolsamr_stationspy) (238 lines)
- [`tools/api_watch.py`](#toolsapi_watchpy) (95 lines)
- [`tools/conveyor_sim.py`](#toolsconveyor_simpy) (131 lines)
- [`tools/dobot_console.py`](#toolsdobot_consolepy) (64 lines)
- [`tools/fleetctl.py`](#toolsfleetctlpy) (176 lines)
- [`tools/har_summary.py`](#toolshar_summarypy) (204 lines)
- [`tools/mir_missions.py`](#toolsmir_missionspy) (64 lines)
- [`tools/onix_simulator.py`](#toolsonix_simulatorpy) (275 lines)
- [`tools/run_sim_fleet.py`](#toolsrun_sim_fleetpy) (104 lines)
- [`tools/scanner_bridge.py`](#toolsscanner_bridgepy) (147 lines)
- [`validation.py`](#validationpy) (158 lines)

## `allocator.py`

42 lines · 2 classes, 2 methods, 0 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/allocator.py) · agents: [AG02](../../03_Agent_Documentation/Individual_Agent_Manuals/AG02_Task_Scheduler.md) · status: Implemented · tested in simulation

> Thin wrapper around RobotRegistry.try_claim for a single subtask. Atomicity lives in the registry (one lock, search + claim together).


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| **class `AllocationError`** | [15–16](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/allocator.py#L15-L16) | bases: Exception |  | Nothing allocatable right now. |  |  |
| **class `TaskAllocator`** | [19–42](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/allocator.py#L19-L42) |  |  |  |  |  |
| `TaskAllocator.__init__` | [20–21](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/allocator.py#L20-L21) | `(registry: RobotRegistry)` |  |  |  |  |
| `TaskAllocator.allocate` | [23–42](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/allocator.py#L23-L42) | `(subtask: Dict[str, Any], locations: Optional[List[str]]=None)` | `Robot` | locations: every place the claimed robot will drive to for this job (carrier claims); robots whose base lacks coordinates for one are skipped. | `AllocationError` |  |

## `amr_tools/amr_agent.py`

184 lines · 0 classes, 0 methods, 10 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_agent.py) · agents: [AG09](../../03_Agent_Documentation/Individual_Agent_Manuals/AG09_AMR_Agent_App.md) · status: Implemented · real-hardware use reported (not verifiable from code)


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `cmd_overview` | [17–38](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_agent.py#L17-L38) | `(c: AMRClient)` | `None` |  | `cmd_maps` |  |
| `cmd_status` | [41–42](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_agent.py#L41-L42) | `(c: AMRClient)` | `None` |  |  |  |
| `cmd_watch` | [45–47](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_agent.py#L45-L47) | `(c: AMRClient)` | `None` |  |  |  |
| `cmd_maps` | [50–56](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_agent.py#L50-L56) | `(c: AMRClient)` | `None` |  |  |  |
| `cmd_export` | [59–60](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_agent.py#L59-L60) | `(c: AMRClient, file: str, map_id=None)` | `None` |  |  |  |
| `cmd_lidar` | [63–71](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_agent.py#L63-L71) | `(c: AMRClient)` | `None` |  |  |  |
| `cmd_find` | [74–101](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_agent.py#L74-L101) | `()` | `None` |  |  |  |
| `cmd_gui` | [104–112](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_agent.py#L104-L112) | `(host)` | `None` |  |  |  |
| `main` | [119–165](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_agent.py#L119-L165) | `()` | `None` |  | `cmd_gui`, `cmd_find`, `run_command` |  |
| `run_command` | [168–180](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_agent.py#L168-L180) | `(c: AMRClient, args)` | `None` |  | `cmd_overview`, `cmd_status`, `cmd_watch`, `cmd_maps`, `cmd_export`, `cmd_lidar` |  |

## `amr_tools/amr_client.py`

662 lines · 2 classes, 47 methods, 10 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_client.py) · agents: [AG09](../../03_Agent_Documentation/Individual_Agent_Manuals/AG09_AMR_Agent_App.md) · status: Implemented · real-hardware use reported (not verifiable from code)


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| **class `ChannelSilentError`** | [63–64](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_client.py#L63-L64) | bases: TimeoutError |  | The connection works, but the robot sent nothing on a channel in time. |  |  |
| `rotate_point` | [67–70](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_client.py#L67-L70) | `(p: dict, angle: float)` | `dict` | Rotate {x, y} around the origin by `angle` radians. |  |  |
| `robot_to_map` | [73–76](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_client.py#L73-L76) | `(points: list, pose: dict)` | `list` | Move robot-relative (x, y) points into map coordinates using pose {x, y, angle}. |  |  |
| `normalize_host` | [87–93](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_client.py#L87-L93) | `(text: str)` | `str` | Clean up a typed address: '  http://x.x.x.x:2000/map-view ' -&gt; 'x.x.x.x'. |  |  |
| `check_robot` | [96–103](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_client.py#L96-L103) | `(host: str, timeout: float=2.0)` | `Optional[dict]` | The robot's parameters if a robot answers at `host`, otherwise None. |  |  |
| `local_subnets` | [106–126](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_client.py#L106-L126) | `()` | `list` | First three parts of this computer's IPv4 addresses, e.g. |  |  |
| `find_robots` | [129–157](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_client.py#L129-L157) | `(prefixes: Optional[list]=None, on_progress: Optional[Callable[[int, int, Optional[str]...)` | `list` | Search addresses &lt;prefix&gt;.1 to &lt;prefix&gt;.254 for robots. | `local_subnets`, `check_robot` |  |
| `_load_settings` | [160–166](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_client.py#L160-L166) | `()` | `dict` |  |  |  |
| `recent_hosts` | [169–171](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_client.py#L169-L171) | `()` | `list` | Robot addresses used before, most recent first. | `_load_settings` |  |
| `remembered_host` | [174–177](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_client.py#L174-L177) | `()` | `Optional[str]` | The last robot address that was used, or None. | `recent_hosts` |  |
| `remember_host` | [180–189](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_client.py#L180-L189) | `(host: str)` | `None` | Save `host` as the most recent robot address (in ~/.amr_agent.json). | `_load_settings` |  |
| **class `AMRClient`** | [196–662](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_client.py#L196-L662) |  |  |  |  |  |
| `AMRClient.__init__` | [197–201](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_client.py#L197-L201) | `(host: str=DEFAULT_HOST, timeout: float=10.0)` |  |  |  |  |
| `AMRClient.params` `@property` | [204–208](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_client.py#L204-L208) | `()` | `dict` | Robot parameters from /params, fetched once and cached. | `AMRClient.get_params` |  |
| `AMRClient.set_params` | [210–212](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_client.py#L210-L212) | `(params: dict)` | `None` | Use parameters you already fetched instead of downloading them again. |  |  |
| `AMRClient._http` | [218–228](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_client.py#L218-L228) | `(method: str, path: str, port: int=PORT_REST, **kwargs)` | `Any` | HTTP request; returns parsed JSON (or text, or None for an empty body). |  |  |
| `AMRClient._ws_open` | [230–232](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_client.py#L230-L232) | `(port: int, path: str='', timeout: Optional[float]=None)` |  |  |  |  |
| `AMRClient._payload` `@staticmethod` | [235–236](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_client.py#L235-L236) | `(request: dict)` | `str` |  |  |  |
| `AMRClient._ws_send` | [238–244](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_client.py#L238-L244) | `(port: int, path: str, request: dict)` | `None` | Send one command without waiting for a reply. | `AMRClient._ws_open`, `AMRClient._payload` |  |
| `AMRClient._ws_request` | [246–256](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_client.py#L246-L256) | `(port: int, path: str, request: dict, wait: float=5.0)` | `Optional[dict]` | Send one command and return the first reply (None if none within `wait`). | `AMRClient._ws_open`, `AMRClient._payload` |  |
| `AMRClient.stream` | [262–290](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_client.py#L262-L290) | `(channel: str, max_messages: Optional[int]=None, timeout: Optional[float]=None)` | `Iterator[Any]` | Yield the `data` of each message on a channel, e.g. | `AMRClient._ws_open`, `AMRClient._payload`, `ChannelSilentError` |  |
| `AMRClient.read_once` | [292–294](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_client.py#L292-L294) | `(channel: str, timeout: Optional[float]=None)` | `Any` | The next message on a channel. | `AMRClient.stream` |  |
| `AMRClient.get_status` | [300–307](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_client.py#L300-L307) | `()` | `dict` | Raw robot status (always available, about once a second). | `AMRClient.read_once` |  |
| `AMRClient.get_summary` | [309–335](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_client.py#L309-L335) | `(status: Optional[dict]=None)` | `dict` | Status decoded the way the web app's top bar shows it. | `AMRClient.get_status` |  |
| `AMRClient.format_summary` `@staticmethod` | [338–344](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_client.py#L338-L344) | `(d: dict)` | `str` | One-line text for a get_summary() result. |  |  |
| `AMRClient.watch_status` | [346–352](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_client.py#L346-L352) | `()` | `None` | Print a status line about once a second until Ctrl+C. | `AMRClient.stream`, `AMRClient.format_summary`, `AMRClient.get_summary` |  |
| `AMRClient.get_errors` | [354–356](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_client.py#L354-L356) | `()` | `dict` | Current {'errors': [...], 'warnings': [...]}. | `AMRClient.read_once` |  |
| `AMRClient.clear_errors` | [358–360](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_client.py#L358-L360) | `()` | `None` | Clear errors and warnings (the web app's 'clear' button). | `AMRClient._ws_send` |  |
| `AMRClient.get_pose` | [362–377](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_client.py#L362-L377) | `(wait: float=3.0)` | `dict` | Robot pose {x, y, angle, confidence, localized, source}, angle in radians. | `AMRClient.read_once`, `AMRClient.get_status` |  |
| `AMRClient.get_params` | [383–385](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_client.py#L383-L385) | `()` | `dict` | Robot/app parameters: robot_dimensions, lidar_offsets, zoom limits... | `AMRClient._http` |  |
| `AMRClient.get_live_map` | [387–390](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_client.py#L387-L390) | `()` | `dict` | The active map: {status, data: {header, normalPosList, advancedPointList (stations), advancedCurveList (paths), advancedAreaList, reflectorList}}. | `AMRClient._http` |  |
| `AMRClient.list_maps` | [392–395](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_client.py#L392-L395) | `()` | `list` | Every saved map as [{id, is_live, map: {...}}]. | `AMRClient._http` |  |
| `AMRClient.summarize_map` `@staticmethod` | [398–413](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_client.py#L398-L413) | `(m: dict)` | `dict` | Name and counts for a map from list_maps() or get_live_map()['data']. |  |  |
| `AMRClient.map_summaries` | [415–417](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_client.py#L415-L417) | `()` | `list` | One summary per saved map (see summarize_map). | `AMRClient.summarize_map`, `AMRClient.list_maps` |  |
| `AMRClient.get_map` | [419–424](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_client.py#L419-L424) | `(map_id: Any)` | `dict` | One saved map by id, as {id, is_live, map: {...}}. | `AMRClient.list_maps` |  |
| `AMRClient.export_map` | [426–433](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_client.py#L426-L433) | `(path: str, map_id: Any=None)` | `str` | Write the live map (or saved map `map_id`) to a JSON file. | `AMRClient.get_live_map`, `AMRClient.get_map` |  |
| `AMRClient.save_map` | [435–437](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_client.py#L435-L437) | `(map_data: dict, is_live: bool=False)` | `dict` | Upload a map {header, normalPosList, advanced*List, reflectorList}. | `AMRClient._http` |  |
| `AMRClient.set_live_map` | [439–441](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_client.py#L439-L441) | `(map_id: Any)` | `dict` | Make a saved map the active one. | `AMRClient._http` |  |
| `AMRClient.delete_map` | [443–444](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_client.py#L443-L444) | `(map_id: Any)` | `dict` |  | `AMRClient._http` |  |
| `AMRClient.delete_maps` | [446–447](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_client.py#L446-L447) | `(map_ids: list)` | `dict` |  | `AMRClient._http` |  |
| `AMRClient.get_lidar_scan` | [453–456](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_client.py#L453-L456) | `(timeout: float=3.0)` | `dict` | One raw scan: angle_min, angle_increment, ranges, ... | `AMRClient.read_once` |  |
| `AMRClient.lidar_to_points` | [458–488](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_client.py#L458-L488) | `(scan: dict, pose: Optional[dict]=None, use_mount_angle: bool=True)` | `list` | Convert a scan to [(x, y), ...] the same way the web app draws it. |  |  |
| `AMRClient.get_lidar_points` | [490–493](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_client.py#L490-L493) | `(in_map_frame: bool=True, timeout: float=3.0)` | `list` | Latest scan as [(x, y), ...], in map coordinates by default. | `AMRClient.get_lidar_scan`, `AMRClient.lidar_to_points`, `AMRClient.get_pose` |  |
| `AMRClient.auto_relocate` | [499–501](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_client.py#L499-L501) | `()` | `Any` | Let the robot find its own position on the live map. | `AMRClient._http` |  |
| `AMRClient.relocate` | [503–506](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_client.py#L503-L506) | `(x: float, y: float, theta: float)` | `Optional[dict]` | Tell the robot where it is (the web app's Relocation button). | `AMRClient._ws_request` |  |
| `AMRClient.relocate_rest` | [508–511](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_client.py#L508-L511) | `(x: float, y: float, theta: float)` | `Any` | Same as relocate(), over HTTP. | `AMRClient._http` |  |
| `AMRClient.navigate_to_point` | [517–522](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_client.py#L517-L522) | `(x: float, y: float, theta: float)` | `Optional[dict]` | Drive to a map point. | `AMRClient._ws_request` |  |
| `AMRClient.navigate_to_station` | [524–528](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_client.py#L524-L528) | `(station: str, previous_node: str='-1')` | `Optional[dict]` | Drive along the paths to a station such as "LM1". | `AMRClient._ws_request` |  |
| `AMRClient.cancel_navigation` | [530–532](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_client.py#L530-L532) | `()` | `Optional[dict]` | Stop the current navigation goal. | `AMRClient._ws_request` |  |
| `AMRClient.start_mapping` | [538–540](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_client.py#L538-L540) | `()` | `Any` | Start building a new map. | `AMRClient._http` |  |
| `AMRClient.stop_mapping` | [542–543](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_client.py#L542-L543) | `()` | `Any` |  | `AMRClient._http` |  |
| `AMRClient.get_mapping_data` | [545–547](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_client.py#L545-L547) | `(timeout: Optional[float]=None)` | `dict` | The map being built: {map: {header, normalPosList}, path: [...]}. | `AMRClient.read_once` |  |
| `AMRClient.auto_align_angle` | [549–554](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_client.py#L549-L554) | `()` | `float` | Angle (radians) that squares the new map to the axes; 0 on failure. | `AMRClient._http` |  |
| `AMRClient.save_mapping` | [556–601](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_client.py#L556-L601) | `(is_live: bool=False, align: bool=True, name: Optional[str]=None, relocate_after: bool=...)` | `dict` | Save the map being built, exactly like the Mapping page's Save button. | `AMRClient.get_mapping_data`, `AMRClient.read_once`, `AMRClient.get_pose`, `AMRClient.auto_align_angle`, `rotate_point`, `AMRClient._http`, `AMRClient.stop_mapping`, `AMRClient.relocate_rest` |  |
| `AMRClient.drive` | [607–629](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_client.py#L607-L629) | `(linear_x: float, angular_z: float, duration: float, rate_hz: float=10.0)` | `None` | Drive for `duration` seconds (m/s, rad/s), then stop. | `AMRClient._ws_open`, `AMRClient._payload` |  |
| `AMRClient.get_tasks` | [635–637](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_client.py#L635-L637) | `(name: str='default')` | `dict` | Saved task chains. | `AMRClient._http` |  |
| `AMRClient.save_tasks` | [639–640](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_client.py#L639-L640) | `(tasks: list, name: str='default')` | `dict` |  | `AMRClient._http` |  |
| `AMRClient.mission_status` | [642–650](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_client.py#L642-L650) | `(max_messages: int=1)` | `Iterator[Any]` | Task-chain progress: items {Task_name, Task_status} (see TASK_STATUS). | `AMRClient._ws_open`, `AMRClient._payload` |  |
| `AMRClient.get_sounds` | [652–662](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_client.py#L652-L662) | `()` | `Any` | Sound list (this socket expects the api id without a 'request' wrapper). | `AMRClient._ws_open` |  |

## `amr_tools/amr_gui.py`

1424 lines · 10 classes, 73 methods, 19 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py) · agents: [AG09](../../03_Agent_Documentation/Individual_Agent_Manuals/AG09_AMR_Agent_App.md) · status: Implemented · real-hardware use reported (not verifiable from code)


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `transform` | [76–79](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L76-L79) | `(points, x: float, y: float, angle: float)` | `list` | Rotate points by `angle` and move them to (x, y). |  |  |
| `rectangle` | [82–84](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L82-L84) | `(length: float, width: float)` | `list` |  |  |  |
| `robot_shapes` | [87–97](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L87-L97) | `(length: float, width: float)` |  | Robot outline in robot coordinates (front = +x): dark body, yellow front, panel. |  |  |
| `station_shapes` | [100–107](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L100-L107) | `(w: float, h: float, border: float=0.03)` |  | Station marker like the web app: framed rectangle, direction arrow, centre dot. | `rectangle` |  |
| `bezier_points` | [110–117](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L110-L117) | `(p0, p1, p2, p3, n=40)` |  |  |  |  |
| `arc_points` | [120–134](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L120-L134) | `(p0, p1, p2, n=40)` |  | Circular arc from p0 through p1 to p2. |  |  |
| `bspline_points` | [137–151](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L137-L151) | `(ctrl, degree, knots, n=60)` |  |  |  |  |
| `path_points` | [154–169](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L154-L169) | `(path: dict, params: dict)` | `list` | Points along a map path (BezierPath, ArcPath, NURBS6 or StraightLine). | `bezier_points`, `arc_points`, `bspline_points` |  |
| `arrow_at_middle` | [172–178](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L172-L178) | `(points: list, size: float=0.18)` | `list` | Small triangle at the middle of a path, pointing along it. | `transform` |  |
| **class `LiveData`** | [185–237](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L185-L237) |  |  | Follows the robot's live channels in background threads. |  |  |
| `LiveData.__init__` | [196–202](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L196-L202) | `(host: str)` |  |  |  |  |
| `LiveData.start` | [204–206](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L204-L206) | `()` | `None` |  |  |  |
| `LiveData.stop` | [208–210](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L208-L210) | `()` | `None` | Ask all threads to finish (they exit within a few seconds). |  |  |
| `LiveData._follow` | [212–227](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L212-L227) | `(key: str, channel: str)` | `None` |  |  |  |
| `LiveData.snapshot` | [229–237](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L229-L237) | `()` | `dict` | Fresh values only, plus 'online' and 'error'. |  |  |
| `run_in_background` | [240–247](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L240-L247) | `(results: queue.Queue, tag: str, func, *args)` | `None` | Run func(*args) in a thread and put (tag, ok, result) on the queue. |  |  |
| **class `Tooltip`** | [254–275](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L254-L275) |  |  |  |  |  |
| `Tooltip.__init__` | [255–258](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L255-L258) | `(widget, text_func)` |  |  |  |  |
| `Tooltip.show` | [260–270](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L260-L270) | `(_event=None)` |  |  |  |  |
| `Tooltip.hide` | [272–275](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L272-L275) | `(_event=None)` |  |  |  |  |
| `card` | [278–280](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L278-L280) | `(parent, **kw)` | `tk.Frame` | A light panel with a thin border, like the web app's floating boxes. |  |  |
| `plain_button` | [283–287](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L283-L287) | `(parent, text, command)` | `tk.Button` |  |  |  |
| `set_window_icon` | [290–297](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L290-L297) | `(win)` | `None` | Small robot icon instead of Tk's default feather. |  |  |
| `style_ttk` | [300–310](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L300-L310) | `(win)` | `None` |  |  |  |
| `cancel_timers` | [313–319](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L313-L319) | `(win)` | `None` | Cancel every pending after() timer of this Tk interpreter (before closing a window). |  |  |
| `center_window` | [322–332](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L322-L332) | `(win, over=None)` | `None` | Place a window (at its natural size) in the middle of the screen or of another window. |  |  |
| `green_button` | [335–338](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L335-L338) | `(parent, text, command)` | `tk.Button` |  |  |  |
| **class `StatusIcon`** | [341–372](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L341-L372) | bases: tk.Canvas |  | Vector status icons drawn like the web app's top bar. |  |  |
| `StatusIcon.__init__` | [344–346](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L344-L346) | `(parent, kind: str)` |  |  |  |  |
| `StatusIcon.draw` | [348–372](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L348-L372) | `(color: str, level: float=1.0)` | `None` |  |  |  |
| **class `ViewButton`** | [375–411](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L375-L411) | bases: tk.Canvas |  | Round icon button for the map view options (pan, fit, zoom in, zoom out). |  |  |
| `ViewButton.__init__` | [378–383](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L378-L383) | `(parent, kind: str, command, tooltip: str)` |  |  | `Tooltip`, `ViewButton.draw` |  |
| `ViewButton.set_active` | [385–387](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L385-L387) | `(active: bool)` | `None` |  | `ViewButton.draw` |  |
| `ViewButton.draw` | [389–411](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L389-L411) | `()` | `None` |  |  |  |
| **class `MapViewPage`** | [418–850](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L418-L850) | bases: tk.Frame |  |  |  |  |
| `MapViewPage.__init__` | [419–437](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L419-L437) | `(parent, app: 'AMRAgentApp')` |  |  | `MapViewPage._build_canvas`, `MapViewPage._build_dynamic_layers`, `MapViewPage._build_overlays` |  |
| `MapViewPage._build_canvas` | [440–454](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L440-L454) | `()` | `None` |  | `MapViewPage._set_view`, `MapViewPage._get_view` |  |
| `MapViewPage._build_dynamic_layers` | [456–475](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L456-L475) | `()` | `None` |  |  |  |
| `MapViewPage._build_overlays` | [477–530](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L477-L530) | `()` | `None` |  | `Tooltip`, `card`, `StatusIcon`, `ViewButton`, `MapViewPage.zoom`, `MapViewPage.toggle_panel`, `MapViewPage._build_panel`, `green_button` |  |
| `MapViewPage._build_panel` | [532–551](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L532-L551) | `()` | `tk.Frame` |  | `card`, `green_button` |  |
| `MapViewPage.set_map` | [554–631](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L554-L631) | `(params: dict, m: dict)` | `None` | Draw a newly loaded map (the parts that don't move). | `MapViewPage._add_static`, `path_points`, `arrow_at_middle`, `station_shapes`, `transform`, `MapViewPage.apply_layer_visibility`, `MapViewPage.fit_view` |  |
| `MapViewPage._add_static` | [633–635](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L633-L635) | `(layer: str, artist)` | `None` |  |  |  |
| `MapViewPage.map_failed` | [637–644](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L637-L644) | `(error: Exception)` | `None` |  |  |  |
| `MapViewPage.refresh` | [647–701](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L647-L701) | `(snap: dict, blink: bool)` | `None` |  | `MapViewPage._update_badge`, `MapViewPage._update_status_bar`, `robot_shapes`, `MapViewPage._robot_size`, `transform`, `MapViewPage._set_points`, `rectangle`, `MapViewPage.center_on` |  |
| `MapViewPage._robot_size` | [703–705](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L703-L705) | `()` |  |  |  |  |
| `MapViewPage._set_points` `@staticmethod` | [708–709](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L708-L709) | `(line, points)` | `None` |  |  |  |
| `MapViewPage._update_badge` | [711–726](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L711-L726) | `(snap: dict)` | `None` |  |  |  |
| `MapViewPage._update_status_bar` | [728–757](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L728-L757) | `(s: dict \| None, blink: bool)` | `None` |  |  |  |
| `MapViewPage.mark_dirty` | [760–761](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L760-L761) | `()` | `None` |  |  |  |
| `MapViewPage.apply_layer_visibility` | [763–768](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L763-L768) | `()` | `None` |  |  |  |
| `MapViewPage._get_view` | [770–773](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L770-L773) | `()` |  | Current view as (centre x, centre y, width in metres). |  |  |
| `MapViewPage._set_view` | [775–781](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L775-L781) | `(cx: float, cy: float, width: float)` | `None` | Show `width` metres around (cx, cy), same scale on both axes. |  |  |
| `MapViewPage.fit_view` | [786–797](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L786-L797) | `()` | `None` |  | `MapViewPage._set_view` |  |
| `MapViewPage.zoom` | [799–810](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L799-L810) | `(factor: float, px: float \| None=None, py: float \| None=None)` | `None` | Zoom by `factor` (&lt; 1 zooms in), keeping the point (px, py) still. | `MapViewPage._get_view`, `MapViewPage._set_view` |  |
| `MapViewPage.center_on` | [812–813](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L812-L813) | `(x: float, y: float)` | `None` |  | `MapViewPage._set_view`, `MapViewPage._get_view` |  |
| `MapViewPage.toggle_pan` | [815–817](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L815-L817) | `()` | `None` |  |  |  |
| `MapViewPage.toggle_panel` | [819–827](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L819-L827) | `()` | `None` |  |  |  |
| `MapViewPage._on_scroll` | [830–832](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L830-L832) | `(event)` | `None` |  | `MapViewPage.zoom` |  |
| `MapViewPage._on_press` | [834–838](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L834-L838) | `(event)` | `None` |  | `MapViewPage._get_view` |  |
| `MapViewPage._on_release` | [840–841](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L840-L841) | `(_event)` | `None` |  |  |  |
| `MapViewPage._on_motion` | [843–850](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L843-L850) | `(event)` | `None` |  | `MapViewPage._set_view` |  |
| **class `StatusPage`** | [857–955](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L857-L955) | bases: tk.Frame |  |  |  |  |
| `StatusPage.__init__` | [876–915](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L876-L915) | `(parent, app: 'AMRAgentApp')` |  |  | `card`, `green_button` |  |
| `StatusPage.refresh` | [917–952](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L917-L952) | `(snap: dict, _blink: bool)` | `None` |  |  |  |
| `StatusPage.clear_errors` | [954–955](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L954-L955) | `()` | `None` |  | `run_in_background` |  |
| **class `MapsPage`** | [962–1041](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L962-L1041) | bases: tk.Frame |  |  |  |  |
| `MapsPage.__init__` | [966–992](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L966-L992) | `(parent, app: 'AMRAgentApp')` |  |  | `green_button`, `card` |  |
| `MapsPage.on_show` | [994–996](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L994-L996) | `()` | `None` |  | `MapsPage.load` |  |
| `MapsPage.refresh` | [998–999](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L998-L999) | `(_snap: dict, _blink: bool)` | `None` |  |  |  |
| `MapsPage.load` | [1001–1004](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L1001-L1004) | `()` | `None` |  | `run_in_background` |  |
| `MapsPage.show_maps` | [1006–1014](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L1006-L1014) | `(maps: list)` | `None` |  |  |  |
| `MapsPage.show_error` | [1016–1017](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L1016-L1017) | `(error: Exception)` | `None` |  |  |  |
| `MapsPage.export_selected` | [1019–1026](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L1019-L1026) | `()` | `None` |  | `MapsPage._save` |  |
| `MapsPage.export_live` | [1028–1033](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L1028-L1033) | `()` | `None` |  | `MapsPage._save` |  |
| `MapsPage._save` | [1035–1041](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L1035-L1041) | `(body: dict, default_name: str)` | `None` |  |  |  |
| **class `ConnectForm`** | [1048–1198](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L1048-L1198) | bases: tk.Frame |  | Asks for the robot's IP address, can search the network, and tests the address. |  |  |
| `ConnectForm.__init__` | [1051–1098](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L1051-L1098) | `(parent, on_connected, on_cancel=None)` |  |  | `ConnectForm.connect`, `ConnectForm._address_edited`, `plain_button`, `green_button` |  |
| `ConnectForm.destroy` | [1100–1102](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L1100-L1102) | `()` | `None` |  |  |  |
| `ConnectForm.connect` | [1105–1115](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L1105-L1115) | `()` | `None` |  | `ConnectForm._say`, `ConnectForm._finish`, `ConnectForm._busy`, `run_in_background` |  |
| `ConnectForm.search` | [1117–1137](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L1117-L1137) | `()` | `None` |  | `ConnectForm._say`, `ConnectForm._busy`, `run_in_background` |  |
| `ConnectForm._poll` | [1140–1176](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L1140-L1176) | `()` | `None` |  | `ConnectForm._busy`, `ConnectForm._finish`, `ConnectForm._say` |  |
| `ConnectForm._finish` | [1178–1180](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L1178-L1180) | `(host: str)` | `None` |  |  |  |
| `ConnectForm._address_edited` | [1182–1185](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L1182-L1185) | `()` | `None` |  |  |  |
| `ConnectForm._pick_found` | [1187–1190](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L1187-L1190) | `(_event=None)` | `None` |  |  |  |
| `ConnectForm._busy` | [1192–1195](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L1192-L1195) | `(busy: bool)` | `None` |  |  |  |
| `ConnectForm._say` | [1197–1198](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L1197-L1198) | `(text: str, color: str=MUTED)` | `None` |  |  |  |
| **class `ConnectWindow`** | [1201–1219](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L1201-L1219) | bases: tk.Tk |  | The window shown at start-up. |  |  |
| `ConnectWindow.__init__` | [1204–1214](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L1204-L1214) | `()` |  |  | `set_window_icon`, `style_ttk`, `ConnectForm`, `center_window` |  |
| `ConnectWindow._done` | [1216–1219](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L1216-L1219) | `(host: str)` | `None` |  | `cancel_timers` |  |
| `ask_for_host` | [1222–1226](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L1222-L1226) | `()` |  | Show the Connect window and return the chosen address (None if closed). | `ConnectWindow` |  |
| **class `AMRAgentApp`** | [1233–1404](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L1233-L1404) | bases: tk.Tk |  |  |  |  |
| `AMRAgentApp.__init__` | [1236–1274](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L1236-L1274) | `(host: str)` |  |  | `LiveData`, `set_window_icon`, `style_ttk`, `AMRAgentApp._build_navbar`, `AMRAgentApp._build_sidebar`, `MapViewPage`, `StatusPage`, `MapsPage` (+2) |  |
| `AMRAgentApp._build_navbar` | [1277–1295](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L1277-L1295) | `()` | `None` |  | `AMRAgentApp.toggle_sidebar`, `AMRAgentApp.change_robot`, `Tooltip` |  |
| `AMRAgentApp._build_sidebar` | [1297–1316](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L1297-L1316) | `(parent)` | `None` |  | `AMRAgentApp.show_page` |  |
| `AMRAgentApp.change_robot` | [1318–1334](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L1318-L1334) | `()` | `None` | Ask for another address; the window reopens connected to it. | `AMRAgentApp.destroy`, `ConnectForm`, `center_window` |  |
| `AMRAgentApp.destroy` | [1336–1340](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L1336-L1340) | `()` | `None` |  | `cancel_timers` |  |
| `AMRAgentApp.toggle_sidebar` | [1342–1347](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L1342-L1347) | `()` | `None` |  |  |  |
| `AMRAgentApp.show_page` | [1349–1361](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L1349-L1361) | `(key: str)` | `None` |  |  |  |
| `AMRAgentApp.load_live_map` | [1364–1368](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L1364-L1368) | `()` | `None` |  | `run_in_background` |  |
| `AMRAgentApp._handle_results` | [1370–1388](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L1370-L1388) | `()` | `None` |  |  |  |
| `AMRAgentApp._tick` | [1390–1404](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L1390-L1404) | `()` | `None` |  | `AMRAgentApp._handle_results` |  |
| `run` | [1407–1419](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/amr_gui.py#L1407-L1419) | `(host=None)` | `None` | Open AMR Agent. | `ask_for_host`, `AMRAgentApp` |  |

## `amr_tools/live_view.py`

304 lines · 2 classes, 10 methods, 6 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/live_view.py) · agents: [AG09](../../03_Agent_Documentation/Individual_Agent_Manuals/AG09_AMR_Agent_App.md) · status: Implemented · real-hardware use reported (not verifiable from code)

> live_view.py - live picture of the ONIX robot.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `bezier_points` | [41–49](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/live_view.py#L41-L49) | `(p0: dict, p1: dict, p2: dict, p3: dict, n: int=40)` | `list` | Cubic Bezier curve (BezierPath). |  |  |
| `arc_points` | [52–66](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/live_view.py#L52-L66) | `(p0: dict, p1: dict, p2: dict, n: int=40)` | `list` | Circular arc from p0 through p1 to p2 (ArcPath). |  |  |
| `bspline_points` | [69–87](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/live_view.py#L69-L87) | `(ctrl: list, degree: int, knots: list, n: int=60)` | `list` | B-spline curve (NURBS6; the app uses weights of 1). |  |  |
| `path_points` | [90–105](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/live_view.py#L90-L105) | `(path: dict, params: dict)` | `list` | Points along any path from the map's advancedCurveList. | `bezier_points`, `arc_points`, `bspline_points` |  |
| **class `LiveData`** | [112–163](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/live_view.py#L112-L163) |  |  | Latest status, pose and lidar scan, kept up to date by background threads. |  |  |
| `LiveData.__init__` | [115–121](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/live_view.py#L115-L121) | `(client: OnixClient)` |  |  |  |  |
| `LiveData.start` | [123–127](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/live_view.py#L123-L127) | `()` | `None` |  |  |  |
| `LiveData._follow` | [129–140](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/live_view.py#L129-L140) | `(channel: str, store)` | `None` |  |  |  |
| `LiveData._store_status` | [142–143](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/live_view.py#L142-L143) | `(data)` | `None` |  |  |  |
| `LiveData._store_pose` | [145–146](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/live_view.py#L145-L146) | `(data)` | `None` |  |  |  |
| `LiveData._store_scan` | [148–149](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/live_view.py#L148-L149) | `(data)` | `None` |  |  |  |
| `LiveData.snapshot` | [151–163](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/live_view.py#L151-L163) | `()` |  | (status, pose, pose_is_live, scan, error) using only fresh data. |  |  |
| `draw_map` | [170–205](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/live_view.py#L170-L205) | `(ax, m: dict, params: dict)` | `None` | Draw the parts of the map that don't change. | `path_points` |  |
| **class `RobotLayer`** | [208–251](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/live_view.py#L208-L251) |  |  | The parts that change: robot outline, lidar points and status text. |  |  |
| `RobotLayer.__init__` | [211–218](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/live_view.py#L211-L218) | `(ax, client: OnixClient)` |  |  |  |  |
| `RobotLayer.update` | [220–242](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/live_view.py#L220-L242) | `(live: LiveData)` | `None` |  | `RobotLayer._draw_robot` |  |
| `RobotLayer._draw_robot` | [244–251](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/live_view.py#L244-L251) | `(pose: dict)` | `None` |  |  |  |
| `main` | [258–300](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/live_view.py#L258-L300) | `()` | `None` |  | `LiveData`, `draw_map`, `RobotLayer` |  |

## `amr_tools/onix_client.py`

656 lines · 2 classes, 46 methods, 4 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/onix_client.py) · agents: [AG09](../../03_Agent_Documentation/Individual_Agent_Manuals/AG09_AMR_Agent_App.md) · status: Implemented · real-hardware use reported (not verifiable from code)

> onix_client.py - Python client for the Thedush "ONIX" robot.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| **class `ChannelSilentError`** | [108–109](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/onix_client.py#L108-L109) | bases: TimeoutError |  | The connection works, but the robot sent nothing on a channel in time. |  |  |
| `rotate_point` | [112–115](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/onix_client.py#L112-L115) | `(p: dict, angle: float)` | `dict` | Rotate {x, y} around the origin by `angle` radians. |  |  |
| **class `OnixClient`** | [122–581](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/onix_client.py#L122-L581) |  |  |  |  |  |
| `OnixClient.__init__` | [123–127](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/onix_client.py#L123-L127) | `(host: str=DEFAULT_HOST, timeout: float=10.0)` |  |  |  |  |
| `OnixClient.params` `@property` | [130–134](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/onix_client.py#L130-L134) | `()` | `dict` | Robot parameters from /params, fetched once and cached. | `OnixClient.get_params` |  |
| `OnixClient._http` | [140–150](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/onix_client.py#L140-L150) | `(method: str, path: str, port: int=PORT_REST, **kwargs)` | `Any` | HTTP request; returns parsed JSON (or text, or None for an empty body). |  |  |
| `OnixClient._ws_open` | [152–154](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/onix_client.py#L152-L154) | `(port: int, path: str='', timeout: Optional[float]=None)` |  |  |  |  |
| `OnixClient._payload` `@staticmethod` | [157–158](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/onix_client.py#L157-L158) | `(request: dict)` | `str` |  |  |  |
| `OnixClient._ws_send` | [160–166](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/onix_client.py#L160-L166) | `(port: int, path: str, request: dict)` | `None` | Send one command without waiting for a reply. | `OnixClient._ws_open`, `OnixClient._payload` |  |
| `OnixClient._ws_request` | [168–178](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/onix_client.py#L168-L178) | `(port: int, path: str, request: dict, wait: float=5.0)` | `Optional[dict]` | Send one command and return the first reply (None if none within `wait`). | `OnixClient._ws_open`, `OnixClient._payload` |  |
| `OnixClient.stream` | [184–212](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/onix_client.py#L184-L212) | `(channel: str, max_messages: Optional[int]=None, timeout: Optional[float]=None)` | `Iterator[Any]` | Yield the `data` of each message on a channel, e.g. | `OnixClient._ws_open`, `OnixClient._payload`, `ChannelSilentError` |  |
| `OnixClient.read_once` | [214–216](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/onix_client.py#L214-L216) | `(channel: str, timeout: Optional[float]=None)` | `Any` | The next message on a channel. | `OnixClient.stream` |  |
| `OnixClient.get_status` | [222–229](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/onix_client.py#L222-L229) | `()` | `dict` | Raw robot status (always available, about once a second). | `OnixClient.read_once` |  |
| `OnixClient.get_summary` | [231–257](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/onix_client.py#L231-L257) | `(status: Optional[dict]=None)` | `dict` | Status decoded the way the web app's top bar shows it. | `OnixClient.get_status` |  |
| `OnixClient.format_summary` `@staticmethod` | [260–266](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/onix_client.py#L260-L266) | `(d: dict)` | `str` | One-line text for a get_summary() result. |  |  |
| `OnixClient.watch_status` | [268–274](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/onix_client.py#L268-L274) | `()` | `None` | Print a status line about once a second until Ctrl+C. | `OnixClient.stream`, `OnixClient.format_summary`, `OnixClient.get_summary` |  |
| `OnixClient.get_errors` | [276–278](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/onix_client.py#L276-L278) | `()` | `dict` | Current {'errors': [...], 'warnings': [...]}. | `OnixClient.read_once` |  |
| `OnixClient.clear_errors` | [280–282](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/onix_client.py#L280-L282) | `()` | `None` | Clear errors and warnings (the web app's 'clear' button). | `OnixClient._ws_send` |  |
| `OnixClient.get_pose` | [284–299](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/onix_client.py#L284-L299) | `(wait: float=3.0)` | `dict` | Robot pose {x, y, angle, confidence, localized, source}, angle in radians. | `OnixClient.read_once`, `OnixClient.get_status` |  |
| `OnixClient.get_params` | [305–307](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/onix_client.py#L305-L307) | `()` | `dict` | Robot/app parameters: robot_dimensions, lidar_offsets, zoom limits... | `OnixClient._http` |  |
| `OnixClient.get_live_map` | [309–312](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/onix_client.py#L309-L312) | `()` | `dict` | The active map: {status, data: {header, normalPosList, advancedPointList (stations), advancedCurveList (paths), advancedAreaList, reflectorList}}. | `OnixClient._http` |  |
| `OnixClient.list_maps` | [314–317](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/onix_client.py#L314-L317) | `()` | `list` | Every saved map as [{id, is_live, map: {...}}]. | `OnixClient._http` |  |
| `OnixClient.summarize_map` `@staticmethod` | [320–335](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/onix_client.py#L320-L335) | `(m: dict)` | `dict` | Name and counts for a map from list_maps() or get_live_map()['data']. |  |  |
| `OnixClient.map_summaries` | [337–339](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/onix_client.py#L337-L339) | `()` | `list` | One summary per saved map (see summarize_map). | `OnixClient.summarize_map`, `OnixClient.list_maps` |  |
| `OnixClient.get_map` | [341–346](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/onix_client.py#L341-L346) | `(map_id: Any)` | `dict` | One saved map by id, as {id, is_live, map: {...}}. | `OnixClient.list_maps` |  |
| `OnixClient.export_map` | [348–355](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/onix_client.py#L348-L355) | `(path: str, map_id: Any=None)` | `str` | Write the live map (or saved map `map_id`) to a JSON file. | `OnixClient.get_live_map`, `OnixClient.get_map` |  |
| `OnixClient.save_map` | [357–359](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/onix_client.py#L357-L359) | `(map_data: dict, is_live: bool=False)` | `dict` | Upload a map {header, normalPosList, advanced*List, reflectorList}. | `OnixClient._http` |  |
| `OnixClient.set_live_map` | [361–363](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/onix_client.py#L361-L363) | `(map_id: Any)` | `dict` | Make a saved map the active one. | `OnixClient._http` |  |
| `OnixClient.delete_map` | [365–366](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/onix_client.py#L365-L366) | `(map_id: Any)` | `dict` |  | `OnixClient._http` |  |
| `OnixClient.delete_maps` | [368–369](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/onix_client.py#L368-L369) | `(map_ids: list)` | `dict` |  | `OnixClient._http` |  |
| `OnixClient.get_lidar_scan` | [375–378](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/onix_client.py#L375-L378) | `(timeout: float=3.0)` | `dict` | One raw scan: angle_min, angle_increment, ranges, ... | `OnixClient.read_once` |  |
| `OnixClient.lidar_to_points` | [380–407](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/onix_client.py#L380-L407) | `(scan: dict, pose: Optional[dict]=None)` | `list` | Convert a scan to [(x, y), ...] the same way the web app draws it. |  |  |
| `OnixClient.get_lidar_points` | [409–412](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/onix_client.py#L409-L412) | `(in_map_frame: bool=True, timeout: float=3.0)` | `list` | Latest scan as [(x, y), ...], in map coordinates by default. | `OnixClient.get_lidar_scan`, `OnixClient.lidar_to_points`, `OnixClient.get_pose` |  |
| `OnixClient.auto_relocate` | [418–420](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/onix_client.py#L418-L420) | `()` | `Any` | Let the robot find its own position on the live map. | `OnixClient._http` |  |
| `OnixClient.relocate` | [422–425](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/onix_client.py#L422-L425) | `(x: float, y: float, theta: float)` | `Optional[dict]` | Tell the robot where it is (the web app's Relocation button). | `OnixClient._ws_request` |  |
| `OnixClient.relocate_rest` | [427–430](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/onix_client.py#L427-L430) | `(x: float, y: float, theta: float)` | `Any` | Same as relocate(), over HTTP. | `OnixClient._http` |  |
| `OnixClient.navigate_to_point` | [436–441](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/onix_client.py#L436-L441) | `(x: float, y: float, theta: float)` | `Optional[dict]` | Drive to a map point. | `OnixClient._ws_request` |  |
| `OnixClient.navigate_to_station` | [443–447](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/onix_client.py#L443-L447) | `(station: str, previous_node: str='-1')` | `Optional[dict]` | Drive along the paths to a station such as "LM1". | `OnixClient._ws_request` |  |
| `OnixClient.cancel_navigation` | [449–451](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/onix_client.py#L449-L451) | `()` | `Optional[dict]` | Stop the current navigation goal. | `OnixClient._ws_request` |  |
| `OnixClient.start_mapping` | [457–459](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/onix_client.py#L457-L459) | `()` | `Any` | Start building a new map. | `OnixClient._http` |  |
| `OnixClient.stop_mapping` | [461–462](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/onix_client.py#L461-L462) | `()` | `Any` |  | `OnixClient._http` |  |
| `OnixClient.get_mapping_data` | [464–466](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/onix_client.py#L464-L466) | `(timeout: Optional[float]=None)` | `dict` | The map being built: {map: {header, normalPosList}, path: [...]}. | `OnixClient.read_once` |  |
| `OnixClient.auto_align_angle` | [468–473](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/onix_client.py#L468-L473) | `()` | `float` | Angle (radians) that squares the new map to the axes; 0 on failure. | `OnixClient._http` |  |
| `OnixClient.save_mapping` | [475–520](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/onix_client.py#L475-L520) | `(is_live: bool=False, align: bool=True, name: Optional[str]=None, relocate_after: bool=...)` | `dict` | Save the map being built, exactly like the Mapping page's Save button. | `OnixClient.get_mapping_data`, `OnixClient.read_once`, `OnixClient.get_pose`, `OnixClient.auto_align_angle`, `rotate_point`, `OnixClient._http`, `OnixClient.stop_mapping`, `OnixClient.relocate_rest` |  |
| `OnixClient.drive` | [526–548](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/onix_client.py#L526-L548) | `(linear_x: float, angular_z: float, duration: float, rate_hz: float=10.0)` | `None` | Drive for `duration` seconds (m/s, rad/s), then stop. | `OnixClient._ws_open`, `OnixClient._payload` |  |
| `OnixClient.get_tasks` | [554–556](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/onix_client.py#L554-L556) | `(name: str='default')` | `dict` | Saved task chains. | `OnixClient._http` |  |
| `OnixClient.save_tasks` | [558–559](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/onix_client.py#L558-L559) | `(tasks: list, name: str='default')` | `dict` |  | `OnixClient._http` |  |
| `OnixClient.mission_status` | [561–569](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/onix_client.py#L561-L569) | `(max_messages: int=1)` | `Iterator[Any]` | Task-chain progress: items {Task_name, Task_status} (see TASK_STATUS). | `OnixClient._ws_open`, `OnixClient._payload` |  |
| `OnixClient.get_sounds` | [571–581](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/onix_client.py#L571-L581) | `()` | `Any` | Sound list (this socket expects the api id without a 'request' wrapper). | `OnixClient._ws_open` |  |
| `_print_maps` | [588–594](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/onix_client.py#L588-L594) | `(c: OnixClient)` | `None` |  |  |  |
| `_print_overview` | [597–618](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/onix_client.py#L597-L618) | `(c: OnixClient)` | `None` |  | `_print_maps` |  |
| `main` | [621–652](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/amr_tools/onix_client.py#L621-L652) | `()` | `None` |  | `OnixClient`, `_print_maps`, `_print_overview` |  |

## `config.py`

110 lines · 0 classes, 0 methods, 3 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/config.py) · agents: [AG01](../../03_Agent_Documentation/Individual_Agent_Manuals/AG01_Reasoning_Agent.md), [AG02](../../03_Agent_Documentation/Individual_Agent_Manuals/AG02_Task_Scheduler.md), [AG03](../../03_Agent_Documentation/Individual_Agent_Manuals/AG03_Robot_Agent_Framework.md) · status: Implemented · tested in simulation

> Deployment settings, read from environment variables (or a local .env file).


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `_bool` | [28–32](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/config.py#L28-L32) | `(name: str, default: bool)` | `bool` |  |  |  |
| `topic` | [55–57](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/config.py#L55-L57) | `(name: str)` | `str` | Full MQTT topic for a base name, inside this run mode's namespace. |  |  |
| `describe_mode` | [60–64](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/config.py#L60-L64) | `()` | `str` |  |  |  |

## `drivers/__init__.py`

61 lines · 0 classes, 0 methods, 2 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/__init__.py) · agents: [AG03](../../03_Agent_Documentation/Individual_Agent_Manuals/AG03_Robot_Agent_Framework.md) · status: Implemented · tested in simulation

> Hardware drivers for robot_agent.py. Pick one per subsystem in the agent's config file with "type". Add a new vendor by subclassing drivers.base.Driver and registering it in DRIVERS below.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `_resolve_env` | [18–31](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/__init__.py#L18-L31) | `(value: Any)` | `Any` | Replace "${VAR}" strings with environment values, recursively, so secrets stay in .env / systemd EnvironmentFile instead of JSON configs. |  |  |
| `create_driver` | [34–61](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/__init__.py#L34-L61) | `(cfg: Dict[str, Any])` | `Driver` |  | `_resolve_env`, `drivers/sim.py:SimDriver`, `drivers/mir.py:MiRDriver`, `drivers/ur.py:URDriver`, `drivers/dobot.py:DobotDriver`, `drivers/onix.py:OnixDriver`, `drivers/http_amr.py:HttpAmrDriver`, `drivers/mqtt_inspection.py:MqttInspectionDriver` (+1) |  |

## `drivers/base.py`

68 lines · 1 classes, 5 methods, 4 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/base.py) · agents: [AG03](../../03_Agent_Documentation/Individual_Agent_Manuals/AG03_Robot_Agent_Framework.md) · status: Implemented · tested in simulation

> The contract between robot_agent.py and a piece of hardware.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `done` | [24–28](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/base.py#L24-L28) | `(result: Optional[Dict[str, Any]]=None)` | `Dict[str, Any]` |  |  |  |
| `failed` | [31–35](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/base.py#L31-L35) | `(error: str, result: Optional[Dict[str, Any]]=None)` | `Dict[str, Any]` |  |  |  |
| `cancelled` | [38–39](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/base.py#L38-L39) | `(reason: str='cancelled')` | `Dict[str, Any]` |  |  |  |
| `robot_state` | [42–45](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/base.py#L42-L45) | `(ready: bool, detail: str='', estop: bool=False, battery: Optional[float]=None, **extra)` | `Dict[str, Any]` | extra keys (e.g. |  |  |
| **class `Driver`** | [48–68](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/base.py#L48-L68) | bases: ABC |  |  |  |  |
| `Driver.__init__` | [52–53](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/base.py#L52-L53) | `(cfg: Dict[str, Any])` |  |  |  |  |
| `Driver.execute` `@abstractmethod` | [56–57](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/base.py#L56-L57) | `(subtask: Dict[str, Any], cancel: threading.Event)` | `Dict[str, Any]` | Run one subtask to completion. |  |  |
| `Driver.cancel` | [59–61](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/base.py#L59-L61) | `()` | `None` | Called from another thread right after `cancel` is set. |  |  |
| `Driver.get_state` `@abstractmethod` | [64–65](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/base.py#L64-L65) | `()` | `Dict[str, Any]` | Return robot_state(...) for the heartbeat. |  |  |
| `Driver.close` | [67–68](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/base.py#L67-L68) | `()` | `None` |  |  |  |

## `drivers/conveyor.py`

342 lines · 1 classes, 16 methods, 0 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/conveyor.py) · agents: [AG06](../../03_Agent_Documentation/Individual_Agent_Manuals/AG06_QC_Conveyor_Agent.md) · status: Implemented · needs hardware validation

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

## `drivers/dobot.py`

338 lines · 3 classes, 21 methods, 0 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/dobot.py) · agents: [AG05](../../03_Agent_Documentation/Individual_Agent_Manuals/AG05_Arm_Subsystem_Agent.md) · status: Implemented · blocked by missing on-site data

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

## `drivers/http_amr.py`

296 lines · 1 classes, 12 methods, 0 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/http_amr.py) · agents: [AG03](../../03_Agent_Documentation/Individual_Agent_Manuals/AG03_Robot_Agent_Framework.md) · status: Implemented · not used on site

> Mobile robots that are driven from a web dashboard. Nothing here is vendor-specific: the endpoints, request bodies and status fields come from the agent config, so once you have captured what the robot's own web UI sends (see docs/AMR_API_CAPTURE.md and tools/har_summary.py), you only fill in JSON -- no code changes.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| **class `HttpAmrDriver`** | [82–296](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/http_amr.py#L82-L296) | bases: Driver |  |  |  |  |
| `HttpAmrDriver.__init__` | [85–119](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/http_amr.py#L85-L119) | `(cfg: Dict[str, Any])` |  |  |  |  |
| `HttpAmrDriver._raw` | [122–146](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/http_amr.py#L122-L146) | `(spec: Dict[str, Any], ctx: Optional[Dict[str, Any]])` | `Tuple[int, Any]` |  | `drivers/util.py:render` |  |
| `HttpAmrDriver._login` | [148–159](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/http_amr.py#L148-L159) | `()` |  |  | `HttpAmrDriver._raw`, `drivers/util.py:dig` |  |
| `HttpAmrDriver._request` | [161–169](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/http_amr.py#L161-L169) | `(spec: Dict[str, Any], ctx: Optional[Dict[str, Any]]=None)` | `Tuple[int, Any]` |  | `HttpAmrDriver._login`, `HttpAmrDriver._raw` |  |
| `HttpAmrDriver._status` | [171–175](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/http_amr.py#L171-L175) | `()` | `Dict[str, Any]` |  | `HttpAmrDriver._request` |  |
| `HttpAmrDriver._estop` | [178–179](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/http_amr.py#L178-L179) | `(st)` | `bool` |  | `drivers/util.py:matches`, `drivers/util.py:dig` |  |
| `HttpAmrDriver._error_text` | [181–185](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/http_amr.py#L181-L185) | `(st)` | `str` |  | `drivers/util.py:dig` |  |
| `HttpAmrDriver._target_ok` | [187–191](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/http_amr.py#L187-L191) | `(st, loc)` | `bool` |  | `drivers/util.py:dig` |  |
| `HttpAmrDriver.execute` | [194–263](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/http_amr.py#L194-L263) | `(subtask: Dict[str, Any], cancel: threading.Event)` | `Dict[str, Any]` |  | `drivers/base.py:failed`, `HttpAmrDriver._status`, `HttpAmrDriver._estop`, `HttpAmrDriver._error_text`, `drivers/util.py:matches`, `drivers/util.py:dig`, `HttpAmrDriver._request`, `HttpAmrDriver._send_cancel` (+3) |  |
| `HttpAmrDriver._send_cancel` | [265–273](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/http_amr.py#L265-L273) | `()` |  |  | `HttpAmrDriver._request` |  |
| `HttpAmrDriver.cancel` | [275–279](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/http_amr.py#L275-L279) | `()` | `None` |  | `HttpAmrDriver._send_cancel` |  |
| `HttpAmrDriver.get_state` | [281–296](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/http_amr.py#L281-L296) | `()` | `Dict[str, Any]` |  | `HttpAmrDriver._status`, `drivers/base.py:robot_state`, `HttpAmrDriver._estop`, `drivers/util.py:dig`, `drivers/util.py:matches`, `HttpAmrDriver._error_text` |  |

## `drivers/inspection.py`

155 lines · 2 classes, 6 methods, 3 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/inspection.py) · agents: [AG06](../../03_Agent_Documentation/Individual_Agent_Manuals/AG06_QC_Conveyor_Agent.md) · status: Implemented · not used on site

> Quality-check stations. Handles the `quality_check` action and always returns result {"pass": true\|false} on success. Anything ambiguous is a FAILURE of the inspection (escalated by the scheduler), never a pass.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `_dig` | [45–50](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/inspection.py#L45-L50) | `(obj: Any, path: str)` | `Any` |  |  |  |
| `_classify` | [53–62](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/inspection.py#L53-L62) | `(value: Any, pass_values: List[Any], fail_values: List[Any])` |  | True/False for a recognised verdict, None otherwise. |  |  |
| **class `HttpInspectionDriver`** | [65–109](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/inspection.py#L65-L109) | bases: Driver |  |  |  |  |
| `HttpInspectionDriver.__init__` | [68–77](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/inspection.py#L68-L77) | `(cfg: Dict[str, Any])` |  |  |  |  |
| `HttpInspectionDriver.execute` | [79–100](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/inspection.py#L79-L100) | `(subtask: Dict[str, Any], cancel: threading.Event)` | `Dict[str, Any]` |  | `drivers/base.py:failed`, `drivers/base.py:cancelled`, `_classify`, `_dig`, `drivers/base.py:done` |  |
| `HttpInspectionDriver.get_state` | [102–109](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/inspection.py#L102-L109) | `()` | `Dict[str, Any]` |  | `drivers/base.py:robot_state` |  |
| `_unescape` | [112–113](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/inspection.py#L112-L113) | `(s: str)` | `str` |  |  |  |
| **class `TcpInspectionDriver`** | [116–155](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/inspection.py#L116-L155) | bases: Driver |  |  |  |  |
| `TcpInspectionDriver.__init__` | [119–126](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/inspection.py#L119-L126) | `(cfg: Dict[str, Any])` |  |  | `_unescape` |  |
| `TcpInspectionDriver.execute` | [128–148](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/inspection.py#L128-L148) | `(subtask: Dict[str, Any], cancel: threading.Event)` | `Dict[str, Any]` |  | `drivers/base.py:failed`, `drivers/base.py:cancelled`, `drivers/base.py:done` |  |
| `TcpInspectionDriver.get_state` | [150–155](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/inspection.py#L150-L155) | `()` | `Dict[str, Any]` |  | `drivers/base.py:robot_state` |  |

## `drivers/mir.py`

233 lines · 1 classes, 8 methods, 0 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/mir.py) · agents: [AG03](../../03_Agent_Documentation/Individual_Agent_Manuals/AG03_Robot_Agent_Framework.md) · status: Implemented · not used on site

> Mobile Industrial Robots (MiR100/200/250/600/1350) over the robot's REST API v2.0.0. Handles the `navigate` action.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| **class `MiRDriver`** | [64–233](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/mir.py#L64-L233) | bases: Driver |  |  |  |  |
| `MiRDriver.__init__` | [67–85](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/mir.py#L67-L85) | `(cfg: Dict[str, Any])` |  |  |  |  |
| `MiRDriver._request` | [88–105](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/mir.py#L88-L105) | `(method: str, path: str, body: Any=None)` | `Tuple[int, Any]` |  |  |  |
| `MiRDriver._status` | [107–111](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/mir.py#L107-L111) | `()` | `Dict[str, Any]` |  | `MiRDriver._request` |  |
| `MiRDriver._describe` `@staticmethod` | [114–120](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/mir.py#L114-L120) | `(status: Dict[str, Any])` | `str` |  |  |  |
| `MiRDriver.execute` | [123–207](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/mir.py#L123-L207) | `(subtask: Dict[str, Any], cancel: threading.Event)` | `Dict[str, Any]` |  | `drivers/base.py:failed`, `MiRDriver._status`, `MiRDriver._describe`, `drivers/base.py:cancelled`, `MiRDriver._request`, `MiRDriver._abort`, `drivers/base.py:done` |  |
| `MiRDriver._abort` | [209–214](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/mir.py#L209-L214) | `(queue_id: int)` |  |  | `MiRDriver._request` |  |
| `MiRDriver.cancel` | [216–220](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/mir.py#L216-L220) | `()` | `None` |  | `MiRDriver._abort` |  |
| `MiRDriver.get_state` | [222–233](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/mir.py#L222-L233) | `()` | `Dict[str, Any]` |  | `MiRDriver._status`, `drivers/base.py:robot_state`, `MiRDriver._describe` |  |

## `drivers/mqtt_inspection.py`

180 lines · 1 classes, 9 methods, 0 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/mqtt_inspection.py) · agents: [AG06](../../03_Agent_Documentation/Individual_Agent_Manuals/AG06_QC_Conveyor_Agent.md) · status: Implemented · not used on site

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

## `drivers/onix.py`

370 lines · 2 classes, 19 methods, 0 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/onix.py) · agents: [AG04](../../03_Agent_Documentation/Individual_Agent_Manuals/AG04_AMR_Subsystem_Agent.md) · status: Implemented · needs hardware validation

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

## `drivers/sim.py`

68 lines · 1 classes, 3 methods, 0 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/sim.py) · agents: [AG03](../../03_Agent_Documentation/Individual_Agent_Manuals/AG03_Robot_Agent_Framework.md) · status: Implemented · tested in simulation

> Simulated hardware. Use it to validate the whole MQTT loop (scheduler, agents, HMI) before touching a real robot, and in automated tests.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| **class `SimDriver`** | [28–68](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/sim.py#L28-L68) | bases: Driver |  |  |  |  |
| `SimDriver.__init__` | [29–41](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/sim.py#L29-L41) | `(cfg: Dict[str, Any])` |  |  |  |  |
| `SimDriver.execute` | [43–59](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/sim.py#L43-L59) | `(subtask: Dict[str, Any], cancel: threading.Event)` | `Dict[str, Any]` |  | `drivers/base.py:failed`, `drivers/base.py:cancelled`, `drivers/base.py:done` |  |
| `SimDriver.get_state` | [61–68](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/sim.py#L61-L68) | `()` | `Dict[str, Any]` |  | `drivers/base.py:robot_state` |  |

## `drivers/ur.py`

282 lines · 3 classes, 20 methods, 0 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/ur.py) · agents: [AG03](../../03_Agent_Documentation/Individual_Agent_Manuals/AG03_Robot_Agent_Framework.md) · status: Implemented · not used on site

> Universal Robots e-Series / CB3 (PolyScope 5.x) arms. Handles `pick` and `place` by running a PolyScope program per (action, location) through the Dashboard Server (TCP 29999), and reads the program's outcome from a Modbus general-purpose register (TCP 502, registers 128-255).


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| **class `DashboardClient`** | [56–99](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/ur.py#L56-L99) |  |  | Minimal line-based client for the UR Dashboard Server. |  |  |
| `DashboardClient.__init__` | [59–63](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/ur.py#L59-L63) | `(host: str, port: int=29999, timeout: float=5.0)` |  |  |  |  |
| `DashboardClient._connect` | [65–73](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/ur.py#L65-L73) | `()` |  |  | `DashboardClient.close` |  |
| `DashboardClient.close` | [75–82](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/ur.py#L75-L82) | `()` |  |  |  |  |
| `DashboardClient.cmd` | [84–99](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/ur.py#L84-L99) | `(text: str)` | `str` |  | `DashboardClient._connect`, `DashboardClient.close` |  |
| **class `ModbusTCP`** | [102–145](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/ur.py#L102-L145) |  |  | Just enough Modbus TCP for UR general-purpose registers (FC3 / FC6). |  |  |
| `ModbusTCP.__init__` | [105–108](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/ur.py#L105-L108) | `(host: str, port: int=502, timeout: float=3.0)` |  |  |  |  |
| `ModbusTCP._transact` | [110–124](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/ur.py#L110-L124) | `(pdu: bytes)` | `bytes` |  | `ModbusTCP._recv_exact` |  |
| `ModbusTCP._recv_exact` `@staticmethod` | [127–134](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/ur.py#L127-L134) | `(s: socket.socket, n: int)` | `bytes` |  |  |  |
| `ModbusTCP.read_register` | [136–140](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/ur.py#L136-L140) | `(address: int)` | `int` |  | `ModbusTCP._transact` |  |
| `ModbusTCP.write_register` | [142–145](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/ur.py#L142-L145) | `(address: int, value: int)` |  |  | `ModbusTCP._transact` |  |
| **class `URDriver`** | [148–282](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/ur.py#L148-L282) | bases: Driver |  |  |  |  |
| `URDriver.__init__` | [151–163](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/ur.py#L151-L163) | `(cfg: Dict[str, Any])` |  |  | `DashboardClient`, `ModbusTCP` |  |
| `URDriver._value` | [166–169](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/ur.py#L166-L169) | `(command: str, prefix: str)` | `str` | e.g. _value('robotmode', 'Robotmode:') -&gt; 'RUNNING' |  |  |
| `URDriver._safety` | [171–175](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/ur.py#L171-L175) | `()` | `str` |  | `URDriver._value` |  |
| `URDriver._program_state` | [177–178](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/ur.py#L177-L178) | `()` | `str` |  |  |  |
| `URDriver._remote_control` | [180–184](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/ur.py#L180-L184) | `()` | `Optional[bool]` |  |  |  |
| `URDriver._preflight` | [186–198](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/ur.py#L186-L198) | `()` | `Optional[str]` |  | `URDriver._value`, `URDriver._safety`, `URDriver._remote_control`, `URDriver._program_state` |  |
| `URDriver._stop` | [200–204](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/ur.py#L200-L204) | `()` |  |  |  |  |
| `URDriver.execute` | [207–265](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/ur.py#L207-L265) | `(subtask: Dict[str, Any], cancel: threading.Event)` | `Dict[str, Any]` |  | `drivers/base.py:failed`, `URDriver._preflight`, `URDriver._stop`, `drivers/base.py:cancelled`, `URDriver._program_state`, `URDriver._safety`, `drivers/base.py:done` |  |
| `URDriver.cancel` | [267–268](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/ur.py#L267-L268) | `()` | `None` |  | `URDriver._stop` |  |
| `URDriver.get_state` | [270–279](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/ur.py#L270-L279) | `()` | `Dict[str, Any]` |  | `URDriver._value`, `URDriver._safety`, `URDriver._remote_control`, `drivers/base.py:robot_state` |  |
| `URDriver.close` | [281–282](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/ur.py#L281-L282) | `()` | `None` |  |  |  |

## `drivers/util.py`

50 lines · 0 classes, 0 methods, 3 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/util.py) · agents: [AG03](../../03_Agent_Documentation/Individual_Agent_Manuals/AG03_Robot_Agent_Framework.md) · status: Implemented · unit-tested

> Small helpers shared by the config-driven drivers.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `dig` | [10–25](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/util.py#L10-L25) | `(obj: Any, path: str, default: Any=None)` | `Any` | Read a value at a dotted path. |  |  |
| `matches` | [28–30](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/util.py#L28-L30) | `(value: Any, values: Iterable[Any])` | `bool` | Type-strict membership: 1 never matches True, "1" never matches 1. |  |  |
| `render` | [33–50](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/util.py#L33-L50) | `(template: Any, ctx: Dict[str, Any])` | `Any` | Fill {placeholders} in a JSON-like template. |  |  |

## `launch.py`

454 lines · 1 classes, 4 methods, 12 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/launch.py) · agents: [AG16](../../03_Agent_Documentation/Individual_Agent_Manuals/AG16_Launcher_and_Operator_Tools.md) · status: Implemented · tested in simulation

> One command per machine role. Starts the right programs, prefixes their output, restarts any that crash, and stops them all cleanly on Ctrl+C. Broker settings (your EMQX) come from .env.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `out` | [56–58](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/launch.py#L56-L58) | `(line: str)` |  |  |  |  |
| **class `Child`** | [62–87](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/launch.py#L62-L87) |  |  |  |  |  |
| `Child.__init__` | [63–67](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/launch.py#L63-L67) | `(name: str, argv: List[str], env: Dict[str, str], color: str, restart: bool=True)` |  |  |  |  |
| `Child.start` | [69–78](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/launch.py#L69-L78) | `()` |  |  |  |  |
| `Child._pump` | [80–83](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/launch.py#L80-L83) | `(proc)` |  |  | `out` |  |
| `Child.stop` | [85–87](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/launch.py#L85-L87) | `()` |  |  |  |  |
| `supervise` | [90–128](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/launch.py#L90-L128) | `(children: List[Child], after_start=None)` |  |  | `out` |  |
| `env_for` | [131–135](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/launch.py#L131-L135) | `(mode: str)` | `Dict[str, str]` |  |  |  |
| `role_test` | [139–173](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/launch.py#L139-L173) | `(args)` |  |  | `env_for`, `Child`, `out`, `supervise` |  |
| `role_server` | [179–185](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/launch.py#L179-L185) | `(args)` |  |  | `env_for`, `Child`, `out`, `supervise` |  |
| `agent_children` | [188–193](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/launch.py#L188-L193) | `(config_paths: List[str], env)` | `List[Child]` |  | `Child` |  |
| `role_robot` | [196–204](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/launch.py#L196-L204) | `(args)` |  |  | `out`, `supervise`, `agent_children`, `env_for` |  |
| `_dotenv_value` | [207–212](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/launch.py#L207-L212) | `(key: str)` | `Optional[str]` |  |  |  |
| `role_scanner` | [215–227](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/launch.py#L215-L227) | `(args)` |  |  | `_dotenv_value`, `out`, `supervise`, `Child`, `env_for` |  |
| `role_agents` | [230–235](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/launch.py#L230-L235) | `(args)` |  |  | `out`, `supervise`, `agent_children`, `env_for` |  |
| `role_check` | [239–404](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/launch.py#L239-L404) | `(args)` |  |  | `out`, `config.py:describe_mode`, `config.py:topic`, `mqtt_common.py:make_client`, `mqtt_common.py:state_topic`, `mqtt_common.py:parse_json`, `mqtt_common.py:parse_robot_topic`, `robot_registry.py:RobotRegistry` (+3) | `publish probe`<br>`subscribe [(probe, 1), (status_topic, 0), (state_topic('+', '+'), 1...` |
| `main` | [408–450](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/launch.py#L408-L450) | `()` |  |  |  |  |

## `manual_runner.py`

79 lines · 0 classes, 0 methods, 1 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/manual_runner.py) · agents: [AG16](../../03_Agent_Documentation/Individual_Agent_Manuals/AG16_Launcher_and_Operator_Tools.md) · status: Tool · implemented

> Submit ONE instruction to the running scheduler_service.py and follow it until it completes or fails. (Earlier versions started a second, private scheduler instance -- two schedulers dispatching to the same robots is unsafe, so this now only talks to the real one over MQTT.)


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `main` | [37–75](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/manual_runner.py#L37-L75) | `()` |  |  | `mqtt_common.py:make_client`, `config.py:topic`, `mqtt_common.py:parse_json`, `mqtt_common.py:start`, `mqtt_common.py:stop` | `publish config.topic(config.INSTRUCTION_TOPIC)`<br>`subscribe config.topic(config.EVENT_TOPIC)` |

## `modes.py`

22 lines · 0 classes, 0 methods, 1 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/modes.py) · agents: [AG01](../../03_Agent_Documentation/Individual_Agent_Manuals/AG01_Reasoning_Agent.md), [AG02](../../03_Agent_Documentation/Individual_Agent_Manuals/AG02_Task_Scheduler.md), [AG03](../../03_Agent_Documentation/Individual_Agent_Manuals/AG03_Robot_Agent_Framework.md) · status: Implemented · unit-tested

> Lets every program take --test / --real on its command line. Import and call apply_cli_mode() BEFORE importing config, because config reads RUN_MODE when it is first imported.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `apply_cli_mode` | [17–22](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/modes.py#L17-L22) | `(argv: Optional[List[str]]=None)` | `None` |  |  |  |

## `mqtt_client.py`

111 lines · 1 classes, 10 methods, 0 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/mqtt_client.py) · agents: [AG02](../../03_Agent_Documentation/Individual_Agent_Manuals/AG02_Task_Scheduler.md) · status: Implemented · tested in simulation

> Scheduler-side MQTT transport.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| **class `SchedulerMQTTClient`** | [31–111](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/mqtt_client.py#L31-L111) |  |  |  |  |  |
| `SchedulerMQTTClient.__init__` | [32–47](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/mqtt_client.py#L32-L47) | `(client_id: str='task_scheduler', on_status: Optional[Callable[[str, str, dict], None]]...)` |  |  | `mqtt_common.py:make_client`, `mqtt_common.py:guarded` |  |
| `SchedulerMQTTClient.connect` | [49–50](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/mqtt_client.py#L49-L50) | `()` |  |  | `mqtt_common.py:start` |  |
| `SchedulerMQTTClient.disconnect` | [52–53](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/mqtt_client.py#L52-L53) | `()` |  |  | `mqtt_common.py:stop` |  |
| `SchedulerMQTTClient._on_connect` | [56–67](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/mqtt_client.py#L56-L67) | `(client, userdata, flags, reason_code, properties)` |  |  | `mqtt_common.py:connected_ok`, `mqtt_common.py:status_topic`, `mqtt_common.py:state_topic`, `config.py:topic` | `subscribe subs` |
| `SchedulerMQTTClient._on_disconnect` | [69–71](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/mqtt_client.py#L69-L71) | `(client, userdata, flags, reason_code, properties)` |  |  |  |  |
| `SchedulerMQTTClient._on_message` | [73–91](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/mqtt_client.py#L73-L91) | `(client, userdata, msg)` |  |  | `mqtt_common.py:parse_json`, `config.py:topic`, `mqtt_common.py:parse_robot_topic` |  |
| `SchedulerMQTTClient.publish_task` | [94–98](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/mqtt_client.py#L94-L98) | `(robot_id: str, subsystem: str, subtask: dict)` |  |  | `mqtt_common.py:task_topic` | `publish topic` |
| `SchedulerMQTTClient.publish_cancel` | [100–104](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/mqtt_client.py#L100-L104) | `(robot_id: str, subsystem: str, subtask_id: str, attempt: int, reason: str)` |  |  | `mqtt_common.py:task_topic` | `publish topic` |
| `SchedulerMQTTClient.publish_event` | [106–107](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/mqtt_client.py#L106-L107) | `(event: dict)` |  |  | `config.py:topic` | `publish config.topic(config.EVENT_TOPIC)` |
| `SchedulerMQTTClient.publish_fleet_status` | [109–111](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/mqtt_client.py#L109-L111) | `(snapshot: dict)` |  |  | `config.py:topic` | `publish config.topic(config.FLEET_STATUS_TOPIC)` |

## `mqtt_common.py`

117 lines · 0 classes, 0 methods, 10 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/mqtt_common.py) · agents: [AG01](../../03_Agent_Documentation/Individual_Agent_Manuals/AG01_Reasoning_Agent.md), [AG02](../../03_Agent_Documentation/Individual_Agent_Manuals/AG02_Task_Scheduler.md), [AG03](../../03_Agent_Documentation/Individual_Agent_Manuals/AG03_Robot_Agent_Framework.md) · status: Implemented · tested in simulation

> One place to build a correctly configured paho-mqtt client, used by the scheduler, the robot agents and the reasoning agent.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `task_topic` | [34–35](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/mqtt_common.py#L34-L35) | `(robot_id: str, subsystem: str)` | `str` | Robot topics, inside the current run mode's namespace (config.TOPIC_PREFIX): robots/&lt;id&gt;/&lt;sub&gt;/task    scheduler -&gt; agent  (task + cancel) robots/&lt;id&gt;/&lt;sub&gt;/st… | `config.py:topic` |  |
| `status_topic` | [38–39](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/mqtt_common.py#L38-L39) | `(robot_id: str, subsystem: str)` | `str` |  | `config.py:topic` |  |
| `state_topic` | [42–43](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/mqtt_common.py#L42-L43) | `(robot_id: str, subsystem: str)` | `str` |  | `config.py:topic` |  |
| `parse_robot_topic` | [46–55](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/mqtt_common.py#L46-L55) | `(topic: str)` | `Optional[Tuple[str, str, str]]` | '&lt;prefix&gt;robots/&lt;id&gt;/&lt;sub&gt;/&lt;kind&gt;' -&gt; (id, sub, kind); None for anything else, including topics from the other run mode's namespace. |  |  |
| `make_client` | [58–76](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/mqtt_common.py#L58-L76) | `(client_id: str, clean_session: bool=False, will_topic: Optional[str]=None, will_payloa...)` | `mqtt.Client` |  |  | `will_set will_topic` |
| `start` | [79–86](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/mqtt_common.py#L79-L86) | `(client: mqtt.Client, host: Optional[str]=None, port: Optional[int]=None)` |  | Non-blocking connect that keeps retrying in the background. | `config.py:describe_mode` |  |
| `stop` | [89–93](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/mqtt_common.py#L89-L93) | `(client: mqtt.Client)` |  |  |  |  |
| `parse_json` | [96–102](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/mqtt_common.py#L96-L102) | `(msg)` | `Any` | Decode a message payload as JSON; returns None (and logs) on garbage. |  |  |
| `guarded` | [105–113](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/mqtt_common.py#L105-L113) | `(fn: Callable)` | `Callable` | Wrap a callback so an exception is logged instead of propagating into paho. |  |  |
| `connected_ok` | [116–117](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/mqtt_common.py#L116-L117) | `(reason_code)` | `bool` |  |  |  |

## `offline_demo.py`

454 lines · 2 classes, 11 methods, 15 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/offline_demo.py) · agents: [AG16](../../03_Agent_Documentation/Individual_Agent_Manuals/AG16_Launcher_and_Operator_Tools.md) · status: Implemented · unit-tested

> Run the real scheduler against simulated robots, entirely in memory: no MQTT broker, no robots, no network, no .env needed. Each scenario prints what the scheduler does step by step and ends with PASS/FAIL, so this also works as a quick self-test after you change something.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `say` | [39–41](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/offline_demo.py#L39-L41) | `(text: str='')` |  |  |  |  |
| **class `Clock`** | [44–52](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/offline_demo.py#L44-L52) |  |  |  |  |  |
| `Clock.__init__` | [45–46](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/offline_demo.py#L45-L46) | `()` |  |  |  |  |
| `Clock.__call__` | [48–49](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/offline_demo.py#L48-L49) | `()` |  |  |  |  |
| `Clock.advance` | [51–52](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/offline_demo.py#L51-L52) | `(dt: float)` |  |  |  |  |
| `normal` | [60–65](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/offline_demo.py#L60-L65) | `(qc_pass: bool=…)` | `Policy` |  |  |  |
| **class `Sim`** | [71–163](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/offline_demo.py#L71-L163) |  |  | Scheduler + in-memory 'MQTT' + simulated robots answering per policy. |  |  |
| `Sim.__init__` | [74–88](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/offline_demo.py#L74-L88) | `(policy: Policy, state_path: Optional[str]=None, clock: Optional[Clock]=None, durations...)` |  |  | `Clock`, `robot_registry.py:RobotRegistry`, `Sim.beat`, `scheduler.py:TaskScheduler` |  |
| `Sim.publish_task` | [91–94](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/offline_demo.py#L91-L94) | `(robot_id, subsystem, msg)` |  |  | `say` |  |
| `Sim.publish_cancel` | [96–98](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/offline_demo.py#L96-L98) | `(robot_id, subsystem, subtask_id, attempt, reason)` |  |  | `say` |  |
| `Sim.publish_event` | [100–118](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/offline_demo.py#L100-L118) | `(event)` |  |  | `say` |  |
| `Sim.beat` | [121–126](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/offline_demo.py#L121-L126) | `()` |  |  |  |  |
| `Sim.run` | [128–157](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/offline_demo.py#L128-L157) | `(max_sim_seconds: float=3600)` |  | Answer dispatched subtasks until nothing is left in flight. | `Sim.beat`, `say` |  |
| `Sim.status` | [159–160](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/offline_demo.py#L159-L160) | `(robot_id)` |  |  |  |  |
| `Sim.names` | [162–163](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/offline_demo.py#L162-L163) | `()` |  |  |  |  |
| `sc_happy` | [167–173](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/offline_demo.py#L167-L173) | `()` |  | One job, QC passes, part goes to package_area. | `Sim`, `normal` |  |
| `sc_qc_fail` | [176–182](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/offline_demo.py#L176-L182) | `()` |  | QC rejects the part, the same robot carries it to waste_area. | `Sim`, `normal` |  |
| `sc_pick_fail` | [185–198](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/offline_demo.py#L185-L198) | `()` |  | Gripper misses twice -&gt; job fails, robot flagged 'error' until an operator resets it. | `normal`, `Sim`, `say` |  |
| `sc_qc_no_result` | [201–214](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/offline_demo.py#L201-L214) | `()` |  | QC station answers 'done' but with no pass/fail -&gt; NOT treated as a pass. | `Sim`, `say` |  |
| `sc_robot_silent` | [217–227](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/offline_demo.py#L217-L227) | `()` |  | robot_01's base never answers (Wi-Fi dead) -&gt; timeouts, then the job moves to robot_02. | `normal`, `Sim` |  |
| `sc_offline_robot_skipped` | [230–238](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/offline_demo.py#L230-L238) | `()` |  | robot_01's agent is offline (no heartbeat) -&gt; it is never given work. | `Sim`, `normal` |  |
| `sc_busy_fleet` | [241–262](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/offline_demo.py#L241-L262) | `()` |  | 6 jobs at once, 4 robots, 2 QC stations -&gt; 2 jobs wait, all 6 finish, no robot double-booked. | `Sim`, `normal`, `say` |  |
| `sc_invalid` | [265–281](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/offline_demo.py#L265-L281) | `()` |  | Bad instructions (e.g. | `Sim`, `normal`, `say` |  |
| `sc_cancel` | [284–294](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/offline_demo.py#L284-L294) | `()` |  | Operator cancels a job before the pick -&gt; robot is released when it confirms. | `Sim`, `normal`, `say` |  |
| `sc_restart` | [297–315](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/offline_demo.py#L297-L315) | `()` |  | Scheduler process restarts mid-job (part on board) and finishes the job from saved state. | `Clock`, `Sim`, `normal`, `say` |  |
| `sc_drivers` | [318–363](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/offline_demo.py#L318-L363) | `()` |  | Real Dobot and web-AMR drivers against local fake controllers (localhost only). | `drivers/__init__.py:create_driver`, `say` |  |
| `fleet_run` | [366–393](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/offline_demo.py#L366-L393) | `(jobs: int, speed: float, qc_pass_rate: float, seed: Optional[int])` | `bool` | Push N jobs through the simulated fleet at once and report each outcome. | `Sim`, `say` |  |
| `main` | [411–450](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/offline_demo.py#L411-L450) | `()` |  |  | `fleet_run`, `say` |  |

## `reasoning_agent.py`

234 lines · 1 classes, 10 methods, 3 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/reasoning_agent.py) · agents: [AG01](../../03_Agent_Documentation/Individual_Agent_Manuals/AG01_Reasoning_Agent.md) · status: Implemented · tested in simulation

> Natural-language prompt -&gt; validated instruction, via Ollama.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `build_system_prompt` | [53–69](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/reasoning_agent.py#L53-L69) | `(site: SiteConfig)` | `str` |  |  |  |
| `call_ollama` | [72–88](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/reasoning_agent.py#L72-L88) | `(prompt_text: str, system_prompt: str)` | `Dict[str, Any]` |  |  |  |
| **class `ReasoningAgent`** | [91–226](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/reasoning_agent.py#L91-L226) |  |  |  |  |  |
| `ReasoningAgent.__init__` | [92–103](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/reasoning_agent.py#L92-L103) | `(site: SiteConfig, llm=call_ollama, client_id: str='reasoning_agent')` |  |  | `build_system_prompt`, `mqtt_common.py:make_client`, `mqtt_common.py:guarded` |  |
| `ReasoningAgent._on_connect` | [106–115](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/reasoning_agent.py#L106-L115) | `(client, userdata, flags, reason_code, properties)` |  |  | `mqtt_common.py:connected_ok`, `config.py:topic` | `subscribe subs` |
| `ReasoningAgent._on_message` | [117–135](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/reasoning_agent.py#L117-L135) | `(client, userdata, msg)` |  |  | `config.py:topic`, `ReasoningAgent._handle_confirm`, `ReasoningAgent._feedback` |  |
| `ReasoningAgent._feedback` | [137–139](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/reasoning_agent.py#L137-L139) | `(request_id: str, **fields)` |  |  | `config.py:topic` | `publish config.topic(config.HMI_FEEDBACK_TOPIC)` |
| `ReasoningAgent.process_prompt` | [142–163](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/reasoning_agent.py#L142-L163) | `(prompt: str, request_id: str)` | `Optional[Dict[str, Any]]` | Returns the validated instruction, or None (after sending feedback). | `ReasoningAgent._feedback`, `validation.py:validate_instruction` |  |
| `ReasoningAgent._work` | [165–182](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/reasoning_agent.py#L165-L182) | `()` |  |  | `ReasoningAgent._expire_confirmations`, `ReasoningAgent.process_prompt`, `ReasoningAgent._feedback`, `config.py:topic`, `ReasoningAgent._forward` |  |
| `ReasoningAgent._forward` | [184–187](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/reasoning_agent.py#L184-L187) | `(instruction: Dict[str, Any])` |  |  | `config.py:topic`, `ReasoningAgent._feedback` | `publish config.topic(config.INSTRUCTION_TOPIC)` |
| `ReasoningAgent._handle_confirm` | [189–204](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/reasoning_agent.py#L189-L204) | `(text: str)` |  |  | `ReasoningAgent._feedback`, `ReasoningAgent._forward` |  |
| `ReasoningAgent._expire_confirmations` | [206–213](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/reasoning_agent.py#L206-L213) | `()` |  |  | `ReasoningAgent._feedback` |  |
| `ReasoningAgent.run_forever` | [216–226](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/reasoning_agent.py#L216-L226) | `()` |  |  | `mqtt_common.py:start`, `mqtt_common.py:stop` |  |
| `main` | [229–230](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/reasoning_agent.py#L229-L230) | `()` |  |  | `ReasoningAgent` |  |

## `robot_agent.py`

387 lines · 1 classes, 13 methods, 2 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_agent.py) · agents: [AG03](../../03_Agent_Documentation/Individual_Agent_Manuals/AG03_Robot_Agent_Framework.md), [AG04](../../03_Agent_Documentation/Individual_Agent_Manuals/AG04_AMR_Subsystem_Agent.md), [AG05](../../03_Agent_Documentation/Individual_Agent_Manuals/AG05_Arm_Subsystem_Agent.md), [AG06](../../03_Agent_Documentation/Individual_Agent_Manuals/AG06_QC_Conveyor_Agent.md) · status: Implemented · tested in simulation

> Bridges one robot SUBSYSTEM (a MiR base, a UR arm, a QC camera) to the scheduler over MQTT. Run one process per subsystem. With vendor REST/TCP APIs it does not have to run on the robot itself -- any PC that can reach both the broker and the robot controller works.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| **class `RobotAgent`** | [70–317](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_agent.py#L70-L317) |  |  |  |  |  |
| `RobotAgent.__init__` | [71–110](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_agent.py#L71-L110) | `(robot_id: str, subsystem: str, driver: Driver, heartbeat_s: float=5.0, interlock_with:...)` |  |  | `mqtt_common.py:task_topic`, `mqtt_common.py:status_topic`, `mqtt_common.py:state_topic`, `mqtt_common.py:make_client`, `mqtt_common.py:guarded` |  |
| `RobotAgent._on_connect` | [113–122](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_agent.py#L113-L122) | `(client, userdata, flags, reason_code, properties)` |  |  | `mqtt_common.py:connected_ok`, `RobotAgent._publish_heartbeat` | `subscribe subs` |
| `RobotAgent._on_message` | [124–139](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_agent.py#L124-L139) | `(client, userdata, msg)` |  |  | `mqtt_common.py:parse_json`, `RobotAgent._handle_cancel`, `RobotAgent._handle_task`, `mqtt_common.py:parse_robot_topic` |  |
| `RobotAgent._publish_status` | [141–144](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_agent.py#L141-L144) | `(payload: Dict[str, Any], retain: bool=False)` |  |  |  | `publish self.status_topic` |
| `RobotAgent._publish_heartbeat` | [146–167](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_agent.py#L146-L167) | `(refresh: bool=True)` |  | refresh=False re-sends the last driver state with an updated busy flag -- used from the MQTT thread, where a slow vendor API call would stall the connection. |  | `publish self.state_topic` |
| `RobotAgent._interlock_problem` | [170–195](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_agent.py#L170-L195) | `(task: Dict[str, Any])` | `Optional[str]` |  |  |  |
| `RobotAgent._handle_task` | [197–237](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_agent.py#L197-L237) | `(task: Dict[str, Any])` |  |  | `RobotAgent._publish_status`, `RobotAgent._interlock_problem`, `drivers/base.py:failed`, `RobotAgent._remember`, `RobotAgent._publish_heartbeat` |  |
| `RobotAgent._run` | [239–258](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_agent.py#L239-L258) | `(task: Dict[str, Any], key, cancel: threading.Event)` |  |  | `drivers/base.py:failed`, `RobotAgent._remember`, `RobotAgent._publish_heartbeat`, `RobotAgent._publish_status` |  |
| `RobotAgent._handle_cancel` | [260–278](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_agent.py#L260-L278) | `(msg: Dict[str, Any])` |  |  | `RobotAgent._remember` |  |
| `RobotAgent._remember` | [280–283](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_agent.py#L280-L283) | `(key, result)` |  |  |  |  |
| `RobotAgent.start` | [286–287](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_agent.py#L286-L287) | `()` |  |  | `mqtt_common.py:start` |  |
| `RobotAgent.run_forever` | [289–298](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_agent.py#L289-L298) | `()` |  |  | `RobotAgent.start`, `RobotAgent._publish_heartbeat`, `RobotAgent.shutdown` |  |
| `RobotAgent.shutdown` | [300–317](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_agent.py#L300-L317) | `()` |  |  | `mqtt_common.py:stop` | `publish self.state_topic` |
| `load_agent_config` | [320–322](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_agent.py#L320-L322) | `(path: str)` | `Dict[str, Any]` |  |  |  |
| `main` | [325–383](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_agent.py#L325-L383) | `()` |  |  | `load_agent_config`, `drivers/__init__.py:create_driver`, `config.py:describe_mode`, `RobotAgent` |  |

## `robot_registry.py`

314 lines · 3 classes, 23 methods, 0 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_registry.py) · agents: [AG02](../../03_Agent_Documentation/Individual_Agent_Manuals/AG02_Task_Scheduler.md) · status: Implemented · tested in simulation

> Fleet metadata plus live health, with atomic claim helpers.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| **class `SubsystemHealth`** `@dataclass` | [45–54](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_registry.py#L45-L54) |  |  |  |  |  |
| **class `Robot`** `@dataclass` | [58–122](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_registry.py#L58-L122) |  |  |  |  |  |
| `Robot.topics` | [68–69](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_registry.py#L68-L69) | `()` | `List[str]` |  |  |  |
| `Robot.has_capability` | [71–72](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_registry.py#L71-L72) | `(capability: str)` | `bool` |  |  |  |
| `Robot.manipulator_matches` | [74–80](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_registry.py#L74-L80) | `(require_manipulator: Optional[bool], capability: str)` | `bool` |  |  |  |
| `Robot.can_operate_in` | [82–85](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_registry.py#L82-L85) | `(zone: Optional[str])` | `bool` |  |  |  |
| `Robot.navigation_topics` | [87–88](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_registry.py#L87-L88) | `()` | `List[str]` |  |  |  |
| `Robot.missing_locations` | [90–98](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_registry.py#L90-L98) | `(needed: Iterable[str])` | `List[str]` | Locations from `needed` that this robot's base has no coordinates for. | `Robot.navigation_topics` |  |
| `Robot.subsystem_for_capability` | [100–105](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_registry.py#L100-L105) | `(capability: str)` | `Optional[str]` | MQTT topic segment of the subsystem providing this capability. |  |  |
| `Robot.health_problem` | [107–122](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_registry.py#L107-L122) | `(now: float, heartbeat_timeout_s: float, min_battery: float)` | `Optional[str]` | None if every subsystem is healthy, else a human-readable reason. | `Robot.topics` |  |
| **class `RobotRegistry`** | [125–314](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_registry.py#L125-L314) |  |  | Thread-safe in-memory registry of robots, backed by a JSON file. |  |  |
| `RobotRegistry.__init__` | [128–138](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_registry.py#L128-L138) | `(metadata_path: str, require_heartbeat: bool=True, heartbeat_timeout_s: float=15.0, min...)` |  |  | `RobotRegistry._load` |  |
| `RobotRegistry._load` | [140–159](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_registry.py#L140-L159) | `()` |  |  | `Robot` |  |
| `RobotRegistry.all` | [162–164](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_registry.py#L162-L164) | `()` | `List[Robot]` |  |  |  |
| `RobotRegistry.get` | [166–168](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_registry.py#L166-L168) | `(robot_id: str)` | `Optional[Robot]` |  |  |  |
| `RobotRegistry.zones_with_capability` | [170–176](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_registry.py#L170-L176) | `(capability: str)` | `List[str]` |  |  |  |
| `RobotRegistry.reachable_locations` | [178–186](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_registry.py#L178-L186) | `()` | `Optional[Set[str]]` | Union of the locations the fleet's bases report coordinates for, or None when no base reports any (then nothing is checked). |  |  |
| `RobotRegistry.is_allocatable` | [188–194](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_registry.py#L188-L194) | `(robot: Robot, now: Optional[float]=None)` | `bool` |  |  |  |
| `RobotRegistry._matches` | [196–210](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_registry.py#L196-L210) | `(robot: Robot, required_capabilities: List[str], zone: Optional[str], require_manipulat...)` | `bool` |  | `RobotRegistry.is_allocatable` |  |
| `RobotRegistry.try_claim` | [213–234](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_registry.py#L213-L234) | `(required_capabilities: List[str], zone: Optional[str]=None, require_manipulator: Optio...)` | `Optional[Robot]` | Atomically find an allocatable, capable robot and mark it busy. | `RobotRegistry._matches` |  |
| `RobotRegistry.set_status` | [237–244](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_registry.py#L237-L244) | `(robot_id: str, status: str, reason: str='')` |  |  |  |  |
| `RobotRegistry.mark_idle` | [246–247](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_registry.py#L246-L247) | `(robot_id: str)` |  |  | `RobotRegistry.set_status` |  |
| `RobotRegistry.update_health` | [250–283](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_registry.py#L250-L283) | `(robot_id: str, topic: str, payload: Dict[str, Any], now: Optional[float]=None)` | `bool` | Apply a heartbeat. | `SubsystemHealth` |  |
| `RobotRegistry.snapshot_statuses` | [286–288](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_registry.py#L286-L288) | `()` | `Dict[str, Dict[str, str]]` |  |  |  |
| `RobotRegistry.restore_statuses` | [290–296](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_registry.py#L290-L296) | `(statuses: Dict[str, Dict[str, str]])` |  |  |  |  |
| `RobotRegistry.fleet_view` | [298–314](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_registry.py#L298-L314) | `(now: Optional[float]=None)` | `List[Dict[str, Any]]` |  |  |  |

## `scheduler.py`

688 lines · 1 classes, 32 methods, 0 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py) · agents: [AG02](../../03_Agent_Documentation/Individual_Agent_Manuals/AG02_Task_Scheduler.md) · status: Implemented · tested in simulation

> The task planning and scheduling agent.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| **class `TaskScheduler`** | [81–688](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L81-L688) |  |  |  |  |  |
| `TaskScheduler.__init__` | [82–114](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L82-L114) | `(registry: RobotRegistry, mqtt_client, site: SiteConfig, state_path: Optional[str]=None...)` |  |  | `allocator.py:TaskAllocator`, `TaskScheduler._load_state` |  |
| `TaskScheduler.submit_instruction` | [119–152](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L119-L152) | `(instruction: Any)` | `str` | Validate, decompose and start a task. | `validation.py:validate_instruction`, `task_decomposer.py:decompose`, `TaskScheduler._event`, `TaskScheduler._dispatch_roots`, `TaskScheduler._commit` |  |
| `TaskScheduler.on_robot_status` | [154–197](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L154-L197) | `(robot_id: str, subsystem: str, payload: Any)` |  |  | `TaskScheduler._commit`, `TaskScheduler._release_after_inactive`, `TaskScheduler._on_done`, `TaskScheduler._on_failure`, `TaskScheduler._drain_pending` |  |
| `TaskScheduler.on_robot_heartbeat` | [199–206](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L199-L206) | `(robot_id: str, subsystem: str, payload: Any)` |  |  | `TaskScheduler._drain_pending`, `TaskScheduler._commit` |  |
| `TaskScheduler.handle_command` | [208–227](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L208-L227) | `(cmd: Any)` | `Dict[str, Any]` | Operator commands (from scheduler/commands). | `TaskScheduler._cmd_cancel_task`, `TaskScheduler._cmd_reset_robot`, `TaskScheduler._cmd_set_maintenance`, `TaskScheduler.snapshot`, `TaskScheduler._drain_pending`, `TaskScheduler._commit` |  |
| `TaskScheduler.tick` | [229–252](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L229-L252) | `(now: Optional[float]=None)` |  | Watchdog. | `TaskScheduler._release_after_inactive`, `TaskScheduler._on_failure`, `TaskScheduler._drain_pending`, `TaskScheduler._prune`, `TaskScheduler._commit` |  |
| `TaskScheduler.task_state` | [255–258](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L255-L258) | `(task_id: str)` | `Optional[str]` |  |  |  |
| `TaskScheduler.get_task` | [260–263](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L260-L263) | `(task_id: str)` | `Optional[Dict[str, Any]]` |  |  |  |
| `TaskScheduler.pending` | [265–267](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L265-L267) | `()` | `List[Tuple[str, str]]` |  |  |  |
| `TaskScheduler.in_flight` | [269–271](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L269-L271) | `()` | `Dict[str, Dict[str, Any]]` |  |  |  |
| `TaskScheduler.snapshot` | [273–290](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L273-L290) | `()` | `Dict[str, Any]` |  |  |  |
| `TaskScheduler._dispatch_roots` | [295–299](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L295-L299) | `(task_id: str)` |  | Internals (self._lock held) | `TaskScheduler._try_dispatch` |  |
| `TaskScheduler._try_dispatch` | [301–351](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L301-L351) | `(task_id: str, sid: str, from_queue: bool=False)` | `bool` |  | `TaskScheduler._conveyor_blocker`, `TaskScheduler._queue`, `TaskScheduler._fail_task`, `TaskScheduler._event` |  |
| `TaskScheduler._queue` | [353–358](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L353-L358) | `(task_id: str, sid: str, sub, from_queue: bool, reason: str)` |  |  | `TaskScheduler._event` |  |
| `TaskScheduler._belt_station` | [360–370](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L360-L370) | `(task, since=('load',))` | `Optional[str]` | The conveyor QC station of this task, if one of its `since` steps has been dispatched and its unload pick is not done yet. |  |  |
| `TaskScheduler._part_on_belt` | [372–375](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L372-L375) | `(task)` | `Optional[str]` | The conveyor QC station whose belt may hold this task's part: from the moment the load step was dispatched until the unload pick is done. | `TaskScheduler._belt_station` |  |
| `TaskScheduler._belt_claimed` | [377–379](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L377-L379) | `(task)` | `Optional[str]` | The conveyor this task is using: from its drive there until the unload pick is done. | `TaskScheduler._belt_station` |  |
| `TaskScheduler._conveyor_blocker` | [381–393](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L381-L393) | `(task, sub)` | `Optional[str]` | Why this approach/load step may not go to the belt now, or None. | `TaskScheduler._belt_claimed` |  |
| `TaskScheduler._drain_pending` | [395–404](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L395-L404) | `()` |  |  | `TaskScheduler._try_dispatch` |  |
| `TaskScheduler._on_done` | [406–443](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L406-L443) | `(task, sub, robot_id: str, payload: Dict[str, Any])` |  |  | `TaskScheduler._on_failure`, `TaskScheduler._event`, `TaskScheduler._try_dispatch`, `TaskScheduler._task_complete` |  |
| `TaskScheduler._on_failure` | [445–498](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L445-L498) | `(task, sub, robot_id: str, reason: str)` |  |  | `TaskScheduler._event`, `TaskScheduler._try_dispatch`, `TaskScheduler._fail_task`, `TaskScheduler._dispatch_roots` |  |
| `TaskScheduler._fail_task` | [500–518](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L500-L518) | `(task, error: str, state: str='failed')` |  |  | `TaskScheduler._part_on_belt`, `TaskScheduler._event` |  |
| `TaskScheduler._release_after_inactive` | [520–539](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L520-L539) | `(task, sub, robot_id: str, state: str)` |  | A terminal status/timeout arrived for a task that is already failed/cancelled. | `TaskScheduler._part_on_belt` |  |
| `TaskScheduler._task_complete` | [541–546](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L541-L546) | `(task)` | `bool` |  |  |  |
| `TaskScheduler._cmd_cancel_task` | [549–569](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L549-L569) | `(task_id)` | `Dict[str, Any]` |  | `TaskScheduler._part_on_belt`, `TaskScheduler._fail_task` |  |
| `TaskScheduler._cmd_reset_robot` | [571–591](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L571-L591) | `(robot_id)` | `Dict[str, Any]` |  | `TaskScheduler._belt_claimed`, `TaskScheduler._part_on_belt`, `TaskScheduler._event` |  |
| `TaskScheduler._cmd_set_maintenance` | [593–606](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L593-L606) | `(robot_id, on: bool)` | `Dict[str, Any]` |  |  |  |
| `TaskScheduler._event` | [609–617](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L609-L617) | `(event: str, task_id: Optional[str], **fields)` |  |  |  |  |
| `TaskScheduler._prune` | [619–631](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L619-L631) | `(now: float)` |  |  |  |  |
| `TaskScheduler._commit` | [633–641](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L633-L641) | `()` |  |  | `TaskScheduler._save_state` |  |
| `TaskScheduler._save_state` | [643–659](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L643-L659) | `()` |  |  |  |  |
| `TaskScheduler._load_state` | [661–688](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L661-L688) | `()` |  |  |  |  |

## `scheduler_service.py`

140 lines · 0 classes, 0 methods, 2 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler_service.py) · agents: [AG02](../../03_Agent_Documentation/Individual_Agent_Manuals/AG02_Task_Scheduler.md) · status: Implemented · tested in simulation

> Production entry point for the scheduler. MQTT is the only transport.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `acquire_single_instance_lock` | [44–60](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler_service.py#L44-L60) | `(state_path: str)` |  | Exclusive lock file so two schedulers can't run from the same state directory. |  |  |
| `main` | [63–136](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler_service.py#L63-L136) | `()` |  |  | `config.py:describe_mode`, `acquire_single_instance_lock`, `robot_registry.py:RobotRegistry`, `mqtt_client.py:SchedulerMQTTClient`, `scheduler.py:TaskScheduler`, `config.py:topic` |  |

## `simulation/__init__.py`

1 lines · 0 classes, 0 methods, 0 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/__init__.py) · agents: [AG12](../../03_Agent_Documentation/Individual_Agent_Manuals/AG12_Digital_Twin_Engine.md) · status: Implemented · tested in simulation


*No functions or classes (module-level code only).*

## `simulation/gui/__init__.py`

1 lines · 0 classes, 0 methods, 0 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/__init__.py) · agents: [AG13](../../03_Agent_Documentation/Individual_Agent_Manuals/AG13_Simulation_GUI.md) · status: Implemented · tested in simulation


*No functions or classes (module-level code only).*

## `simulation/gui/server.py`

454 lines · 2 classes, 16 methods, 9 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py) · agents: [AG13](../../03_Agent_Documentation/Individual_Agent_Manuals/AG13_Simulation_GUI.md) · status: Implemented · tested in simulation

> Web GUI for the fleet: a live plant view (digital twin), the robots, the jobs, the event log, an operator console for natural-language jobs (through the reasoning agent and the local Llama model), and fault injection.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `_load` | [73–78](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L73-L78) | `(path: str, default=None)` |  |  |  |  |
| **class `Hub`** | [81–159](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L81-L159) |  |  | MQTT -&gt; browsers. |  |  |
| `Hub.__init__` | [85–106](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L85-L106) | `()` |  |  | `mqtt_common.py:make_client`, `mqtt_common.py:guarded` |  |
| `Hub.start` | [108–109](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L108-L109) | `()` |  |  | `mqtt_common.py:start` |  |
| `Hub._on_connect` | [111–115](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L111-L115) | `(c, u, flags, rc, props)` |  |  | `mqtt_common.py:connected_ok`, `Hub.broadcast` | `subscribe self.subs` |
| `Hub._on_disconnect` | [117–119](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L117-L119) | `(c, u, flags, rc, props)` |  |  | `Hub.broadcast` |  |
| `Hub._on_message` | [121–134](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L121-L134) | `(c, u, msg)` |  |  | `Hub.broadcast` |  |
| `Hub.broadcast` | [136–143](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L136-L143) | `(item)` |  |  |  |  |
| `Hub.subscribe` | [145–151](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L145-L151) | `()` | `queue.Queue` |  |  |  |
| `Hub.unsubscribe` | [153–156](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L153-L156) | `(q)` |  |  |  |  |
| `Hub.publish` | [158–159](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L158-L159) | `(base_topic: str, payload: Dict[str, Any])` |  |  | `config.py:topic` | `publish config.topic(base_topic)` |
| `_age` | [166–175](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L166-L175) | `(item: Optional[Dict[str, Any]], now: float)` | `Optional[float]` | How old the information is: the sender's own ts if it sent one, else when it arrived here; None for a retained replay without ts (its age is unknown). |  |  |
| `build_links` | [178–226](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L178-L226) | `(latest: Dict[str, Any], connected: bool, broker: str, llm: Dict[str, Any], now: float,...)` | `List[Dict[str, Any]]` |  | `_age`, `_device_state` |  |
| `_site_stale_s` | [229–231](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L229-L231) | `()` | `float` |  | `_load` |  |
| `_device_state` | [234–240](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L234-L240) | `(ln: Dict[str, Any], stale_s: float)` | `str` | ok = someone is connected or used the interface within stale_s (the ONIX driver opens a WebSocket per request, so 0 clients between requests is normal); idle = nobody uses it. |  |  |
| `probe_llm` | [246–259](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L246-L259) | `(timeout: float=3.0)` | `None` |  |  |  |
| `links_loop` | [262–277](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L262-L277) | `(stop: threading.Event)` | `None` |  | `_site_stale_s`, `probe_llm`, `build_links` |  |
| `gui_config` | [280–295](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L280-L295) | `()` | `Dict[str, Any]` |  | `_load`, `config.py:describe_mode` |  |
| **class `Handler`** | [298–430](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L298-L430) | bases: BaseHTTPRequestHandler |  |  |  |  |
| `Handler.log_message` | [301–302](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L301-L302) | `(fmt, *args)` |  |  |  |  |
| `Handler._authorized` | [305–319](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L305-L319) | `()` | `bool` |  |  |  |
| `Handler._json` | [321–328](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L321-L328) | `(code: int, body: Any)` |  |  |  |  |
| `Handler._body` | [330–337](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L330-L337) | `()` | `Dict[str, Any]` |  |  |  |
| `Handler.do_GET` | [340–365](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L340-L365) | `()` |  |  | `Handler._authorized`, `Handler._json`, `gui_config`, `Handler._sse` |  |
| `Handler._sse` | [367–386](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L367-L386) | `()` |  |  |  | `subscribe ?`<br>`unsubscribe q` |
| `Handler.do_POST` | [389–430](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L389-L430) | `()` |  |  | `Handler._authorized`, `Handler._body`, `Handler._json` | `publish 'twin/control'`<br>`publish config.COMMAND_TOPIC`<br>`publish config.HMI_CONFIRM_TOPIC`<br>`publish config.HMI_PROMPT_TOPIC` |
| `main` | [433–450](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L433-L450) | `()` |  |  | `config.py:describe_mode`, `mqtt_common.py:start` |  |

## `simulation/gui/static/app.js`

525 lines · 0 classes, 0 methods, 38 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js) · agents: [AG13](../../03_Agent_Documentation/Individual_Agent_Manuals/AG13_Simulation_GUI.md) · status: Implemented · tested in simulation

> Fleet Digital Twin GUI. Plain JS, no build step. Data: Server-Sent Events from /events (every MQTT message the GUI server subscribes to, topic without the run-mode prefix). Actions: POST /api/*.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `el` | [15](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L15) | `(tag, attrs = {}, parent = null, text = null)` |  |  |  |  |
| `h` | [22](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L22) | `(tag, cls, text)` |  |  |  |  |
| `fmtT` | [23](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L23) | `(ts)` |  |  |  |  |
| `deg` | [24](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L24) | `(r)` |  |  |  |  |
| `rad` | [25](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L25) | `(d)` |  |  |  |  |
| `post` | [26](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L26) | `(path, body)` |  |  |  |  |
| `setupMap` | [37](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L37) | `()` |  |  |  |  |
| `px` | [96](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L96) | `(x)` |  |  |  |  |
| `py` | [97](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L97) | `(y)` |  |  |  |  |
| `offset` | [98](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L98) | `(p, d)` |  |  |  |  |
| `partColor` | [100](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L100) | `(p)` |  |  |  |  |
| `drawPart` | [106](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L106) | `(parent, x, y, p, size = 16)` |  |  |  |  |
| `amrPose` | [115](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L115) | `()` |  |  |  |  |
| `armTarget` | [121](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L121) | `(tw)` |  |  |  |  |
| `reach` | [132](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L132) | `(j)` |  |  |  |  |
| `renderPlant` | [138](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L138) | `()` |  |  |  |  |
| `drawArmTop` | [200](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L200) | `(parent, pose, ang, len, tw)` |  |  |  |  |
| `renderStation` | [210](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L210) | `()` |  |  |  |  |
| `renderArmSide` | [240](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L240) | `()` |  |  |  |  |
| `renderRobots` | [275](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L275) | `()` |  |  |  |  |
| `renderJobs` | [323](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L323) | `()` |  |  |  |  |
| `renderKpis` | [343](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L343) | `()` |  |  |  |  |
| `count` | [346](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L346) | `(s)` |  |  |  |  |
| `awaiting` | [363](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L363) | `(f)` |  | hmi/feedback messages of one request are merged, so needs_confirmation stays set after the answer: a request awaits the operator only until… |  |  |
| `answer` | [364](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L364) | `(f, confirm)` |  |  |  |  |
| `renderFeedback` | [372](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L372) | `()` |  |  |  |  |
| `renderLinks` | [396](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L396) | `(p)` |  |  |  |  |
| `addLog` | [410](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L410) | `(cat, src, msg, level = "", ts = null)` |  |  |  |  |
| `schedEventText` | [417](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L417) | `(e)` |  |  |  |  |
| `onMsg` | [425](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L425) | `(m)` |  |  |  |  |
| `syncControls` | [459](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L459) | `()` |  |  |  |  |
| `set` | [461](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L461) | `(id, v)` |  |  |  |  |
| `wireControls` | [466](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L466) | `()` |  |  |  |  |
| `slide` | [469](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L469) | `(id, fn)` |  |  |  |  |
| `fillSelects` | [497](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L497) | `()` |  |  |  |  |
| `pick` | [499](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L499) | `(id, def)` |  |  |  |  |
| `boot` | [504](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L504) | `()` |  |  |  |  |
| `frame` | [521](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L521) | `()` |  |  |  |  |

## `simulation/recorder/__init__.py`

1 lines · 0 classes, 0 methods, 0 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/recorder/__init__.py) · agents: [AG14](../../03_Agent_Documentation/Individual_Agent_Manuals/AG14_Recorder_and_Report.md) · status: Implemented · tested in simulation


*No functions or classes (module-level code only).*

## `simulation/recorder/recorder.py`

309 lines · 3 classes, 17 methods, 2 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/recorder/recorder.py) · agents: [AG14](../../03_Agent_Documentation/Individual_Agent_Manuals/AG14_Recorder_and_Report.md) · status: Implemented · tested in simulation

> The cell's flight recorder: every MQTT message of the fleet, as received, into one SQLite file. A run can then be measured afterwards (simulation/tools/report.py: job and step KPIs, the sim-vs-real gap), and a failure explained from what was actually on the wire instead of from logs spread over a dozen containers.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `parse_rates` | [80–89](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/recorder/recorder.py#L80-L89) | `(spec: str)` | `Dict[str, float]` | 'twin/state=1,robots/+/+/state=0.2' -&gt; {filter: min interval s}. |  |  |
| **class `Downsampler`** | [92–107](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/recorder/recorder.py#L92-L107) |  |  | Keeps at most one message per `interval` for each topic matching a filter. |  |  |
| `Downsampler.__init__` | [95–97](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/recorder/recorder.py#L95-L97) | `(rates: Dict[str, float])` |  |  |  |  |
| `Downsampler.keep` | [99–107](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/recorder/recorder.py#L99-L107) | `(topic: str, ts: float)` | `bool` |  |  |  |
| **class `Store`** | [110–163](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/recorder/recorder.py#L110-L163) |  |  | The SQLite side. |  |  |
| `Store.__init__` | [113–124](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/recorder/recorder.py#L113-L124) | `(path: str, keep_days: float=7.0, max_mb: float=500.0)` |  |  | `Store.set_meta` |  |
| `Store.add` | [126–128](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/recorder/recorder.py#L126-L128) | `(rows: Sequence[Row])` |  |  |  |  |
| `Store.set_meta` | [130–134](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/recorder/recorder.py#L130-L134) | `(**kv)` |  |  |  |  |
| `Store.used_mb` | [136–140](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/recorder/recorder.py#L136-L140) | `()` | `float` |  |  |  |
| `Store.retention` | [142–156](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/recorder/recorder.py#L142-L156) | `(now: float)` | `int` |  | `Store.used_mb` |  |
| `Store.close` | [158–163](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/recorder/recorder.py#L158-L163) | `()` |  |  |  |  |
| **class `Recorder`** | [166–287](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/recorder/recorder.py#L166-L287) |  |  |  |  |  |
| `Recorder.__init__` | [167–182](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/recorder/recorder.py#L167-L182) | `(db_path: str, topics: List[str], downsample: Dict[str, float], keep_days: float, max_m...)` |  |  | `Downsampler` |  |
| `Recorder._on_connect` | [185–192](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/recorder/recorder.py#L185-L192) | `(c, u, flags, rc, props)` |  |  | `mqtt_common.py:connected_ok`, `config.py:topic` | `subscribe config.topic(t)` |
| `Recorder._on_disconnect` | [194–197](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/recorder/recorder.py#L194-L197) | `(c, u, flags, rc, props)` |  |  |  |  |
| `Recorder.on_message` | [199–209](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/recorder/recorder.py#L199-L209) | `(topic: str, payload: bytes, qos: int, retain: bool, ts: Optional[float]=None)` |  |  |  |  |
| `Recorder._on_message` | [211–212](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/recorder/recorder.py#L211-L212) | `(c, u, msg)` |  |  | `Recorder.on_message` |  |
| `Recorder._write_loop` | [215–254](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/recorder/recorder.py#L215-L254) | `()` |  |  | `Store` |  |
| `Recorder.start` | [257–266](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/recorder/recorder.py#L257-L266) | `(host: Optional[str]=None, port: Optional[int]=None)` |  |  | `mqtt_common.py:make_client`, `mqtt_common.py:guarded`, `mqtt_common.py:start` |  |
| `Recorder.close` | [268–273](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/recorder/recorder.py#L268-L273) | `()` |  |  | `mqtt_common.py:stop` |  |
| `Recorder.run_forever` | [275–287](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/recorder/recorder.py#L275-L287) | `()` |  |  | `Recorder.close` |  |
| `main` | [290–305](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/recorder/recorder.py#L290-L305) | `(argv=None)` |  |  | `config.py:describe_mode`, `Recorder`, `parse_rates` |  |

## `simulation/tools/__init__.py`

1 lines · 0 classes, 0 methods, 0 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/__init__.py) · agents: [AG15](../../03_Agent_Documentation/Individual_Agent_Manuals/AG15_Test_and_Health_Tools.md) · status: Implemented · tested in simulation


*No functions or classes (module-level code only).*

## `simulation/tools/healthcheck.py`

213 lines · 0 classes, 0 methods, 8 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/healthcheck.py) · agents: [AG15](../../03_Agent_Documentation/Individual_Agent_Manuals/AG15_Test_and_Health_Tools.md) · status: Implemented · tested in simulation

> Container health checks for the services that have no port of their own to probe: the robot agents, the scheduler, the reasoning agent, the mock LLM and the traffic recorder. docker-compose.yml runs this inside the service's own container; exit code 0 marks it healthy.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `read_retained` | [60–102](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/healthcheck.py#L60-L102) | `(topic: str, wait_s: float=4.0, host: Optional[str]=None, port: Optional[int]=None)` | `Tuple[Optional[Any], str]` | The retained message on `topic` decoded as JSON, or (None, why not). | `mqtt_common.py:make_client`, `mqtt_common.py:connected_ok`, `mqtt_common.py:guarded` | `subscribe topic` |
| `_age` | [105–109](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/healthcheck.py#L105-L109) | `(ts: Any, now: float)` | `Optional[float]` |  |  |  |
| `check_agent` | [112–130](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/healthcheck.py#L112-L130) | `(name: str, max_age_s: float=20.0, wait_s: float=4.0, host: Optional[str]=None, port: O...)` | `Result` | name = '&lt;robot_id&gt;/&lt;subsystem&gt;', e.g. | `mqtt_common.py:state_topic`, `read_retained`, `_age` |  |
| `check_scheduler` | [133–146](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/healthcheck.py#L133-L146) | `(max_age_s: float=20.0, wait_s: float=4.0, host: Optional[str]=None, port: Optional[int...)` | `Result` |  | `config.py:topic`, `read_retained`, `_age` |  |
| `check_http` | [149–155](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/healthcheck.py#L149-L155) | `(url: str, timeout_s: float=3.0)` | `Result` |  |  |  |
| `check_llm` | [158–159](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/healthcheck.py#L158-L159) | `(timeout_s: float=3.0)` | `Result` |  | `check_http` |  |
| `check_sqlite` | [162–179](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/healthcheck.py#L162-L179) | `(path: str, max_age_s: float=30.0, now: Optional[float]=None)` | `Result` | The recorder keeps meta(key='heartbeat', value=&lt;epoch s&gt;) fresh while it runs. | `_age` |  |
| `main` | [182–209](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/healthcheck.py#L182-L209) | `(argv=None)` | `int` |  | `check_agent`, `check_scheduler`, `check_llm`, `check_http`, `check_sqlite` |  |

## `simulation/tools/mock_ollama.py`

95 lines · 1 classes, 4 methods, 2 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/mock_ollama.py) · agents: [AG15](../../03_Agent_Documentation/Individual_Agent_Manuals/AG15_Test_and_Health_Tools.md) · status: Implemented · tested in simulation

> A tiny stand-in for the Ollama API (/api/tags, /api/generate, /api/chat) for machines that cannot download a model (offline CI, a laptop without enough RAM). It understands the usual transport requests with simple rules and answers in the same JSON shape the reasoning agent asks Llama for.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `understand` | [27–49](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/mock_ollama.py#L27-L49) | `(text: str)` | `dict` |  |  |  |
| **class `H`** | [52–81](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/mock_ollama.py#L52-L81) | bases: BaseHTTPRequestHandler |  |  |  |  |
| `H.log_message` | [55–56](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/mock_ollama.py#L55-L56) | `(*a)` |  |  |  |  |
| `H._send` | [58–64](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/mock_ollama.py#L58-L64) | `(body)` |  |  |  |  |
| `H.do_GET` | [66–69](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/mock_ollama.py#L66-L69) | `()` |  |  | `H._send` |  |
| `H.do_POST` | [71–81](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/mock_ollama.py#L71-L81) | `()` |  |  | `H._send`, `understand` |  |
| `main` | [84–91](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/mock_ollama.py#L84-L91) | `()` |  |  |  |  |

## `simulation/tools/report.py`

415 lines · 0 classes, 0 methods, 14 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/report.py) · agents: [AG14](../../03_Agent_Documentation/Individual_Agent_Manuals/AG14_Recorder_and_Report.md) · status: Implemented · tested in simulation

> KPIs of a recorded run (simulation/recorder), and the gap between two runs: typically the twin and the real cell doing the same jobs. A twin is only as useful as its measured sim-to-real gap, so this is how the twin gets calibrated and how a change is judged before it reaches the cell.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `parse_time` | [58–64](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/report.py#L58-L64) | `(value: Optional[str])` | `Optional[float]` |  |  |  |
| `load` | [67–83](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/report.py#L67-L83) | `(path: str, since: Optional[float]=None, until: Optional[float]=None)` | `List[Dict[str, Any]]` |  |  |  |
| `stats` | [86–92](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/report.py#L86-L92) | `(values: List[float])` | `Optional[Dict[str, float]]` |  |  |  |
| `compute` | [96–187](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/report.py#L96-L187) | `(rows: List[Dict[str, Any]])` | `Dict[str, Any]` |  | `stats`, `links`, `twin_truth` |  |
| `links` | [190–211](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/report.py#L190-L211) | `(rows: List[Dict[str, Any]])` | `Dict[str, Any]` | Heartbeat gaps per sender: the communication picture of the run. |  |  |
| `twin_truth` | [214–231](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/report.py#L214-L231) | `(live: List[Dict[str, Any]])` | `Optional[Dict[str, Any]]` |  |  |  |
| `flat` | [235–252](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/report.py#L235-L252) | `(rep: Dict[str, Any])` | `Dict[str, Optional[float]]` | The KPIs worth comparing, as name -&gt; value. |  |  |
| `gap` | [255–258](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/report.py#L255-L258) | `(a: Optional[float], b: Optional[float])` | `Optional[float]` |  |  |  |
| `hints` | [261–306](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/report.py#L261-L306) | `(sim: Dict[str, Any], real: Dict[str, Any], layout: Dict[str, Any], min_n: int=3)` | `List[str]` | What the twin's parameters would need to be to match the real run. |  |  |
| `_fmt` | [310–315](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/report.py#L310-L315) | `(v)` | `str` |  |  |  |
| `_when` | [318–319](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/report.py#L318-L319) | `(ts)` | `str` |  |  |  |
| `text` | [322–363](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/report.py#L322-L363) | `(rep: Dict[str, Any], name: str)` | `str` |  | `_when`, `_fmt` |  |
| `comparison` | [366–379](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/report.py#L366-L379) | `(a: Dict[str, Any], b: Dict[str, Any], name_a: str, name_b: str, layout: Dict[str, Any])` | `str` |  | `flat`, `gap`, `_fmt`, `hints` |  |
| `main` | [382–411](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/report.py#L382-L411) | `(argv=None)` | `int` |  | `parse_time`, `compute`, `load`, `gap`, `flat`, `hints`, `text`, `comparison` |  |

## `simulation/tools/scenarios.py`

480 lines · 2 classes, 12 methods, 10 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/scenarios.py) · agents: [AG15](../../03_Agent_Documentation/Individual_Agent_Manuals/AG15_Test_and_Health_Tools.md) · status: Implemented · tested in simulation

> Fault and recovery scenarios against the running simulation stack: the smoke test's big brother. Each scenario (simulation/config/scenarios/*.json) gives the fleet jobs, injects faults through the twin's control topic at defined moments (a time, or the n-th scheduler event of a kind), then checks:


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| **class `ScenarioError`** | [81–82](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/scenarios.py#L81-L82) | bases: ValueError |  |  |  |  |
| `load_scenario` | [86–110](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/scenarios.py#L86-L110) | `(path: str)` | `Dict[str, Any]` |  | `ScenarioError`, `parse_expect` |  |
| `parse_expect` | [113–121](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/scenarios.py#L113-L121) | `(v)` |  |  | `ScenarioError` |  |
| `lookup` | [124–130](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/scenarios.py#L124-L130) | `(result: Dict[str, Any], path: str)` |  |  |  |  |
| `check_expectations` | [133–143](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/scenarios.py#L133-L143) | `(result: Dict[str, Any], expect: Dict[str, Any])` | `List[str]` |  | `parse_expect`, `lookup` |  |
| `check_invariants` | [146–164](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/scenarios.py#L146-L164) | `(rows: List[Dict[str, Any]], bins: Dict[str, Any], invariants: List[str])` | `List[str]` | The twin's ground truth: every bin delivery, every camera verdict, per part. |  |  |
| `check_quiet` | [167–178](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/scenarios.py#L167-L178) | `(rows: List[Dict[str, Any]], quiet: List[Dict[str, Any]], fired_at: Dict[int, float])` | `List[str]` |  |  |  |
| **class `Bus`** | [182–279](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/scenarios.py#L182-L279) |  |  | One MQTT connection: sends jobs and commands, records what it sees. |  |  |
| `Bus.__init__` | [185–199](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/scenarios.py#L185-L199) | `()` |  |  | `mqtt_common.py:make_client`, `mqtt_common.py:guarded` |  |
| `Bus._on_connect` | [201–204](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/scenarios.py#L201-L204) | `(c, u, flags, rc, props)` |  |  | `mqtt_common.py:connected_ok`, `config.py:topic` | `subscribe config.topic('#')` |
| `Bus._on_message` | [206–227](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/scenarios.py#L206-L227) | `(c, u, msg)` |  |  | `mqtt_common.py:parse_json` |  |
| `Bus.connect` | [229–232](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/scenarios.py#L229-L232) | `()` |  |  | `mqtt_common.py:start` |  |
| `Bus.close` | [234–235](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/scenarios.py#L234-L235) | `()` |  |  | `mqtt_common.py:stop` |  |
| `Bus.twin_cmd` | [237–238](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/scenarios.py#L237-L238) | `(cmd: Dict[str, Any])` |  |  | `config.py:topic` | `publish config.topic('twin/control')` |
| `Bus.scheduler_cmd` | [240–241](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/scenarios.py#L240-L241) | `(cmd: Dict[str, Any])` |  |  | `config.py:topic` | `publish config.topic(config.COMMAND_TOPIC)` |
| `Bus.submit` | [243–246](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/scenarios.py#L243-L246) | `(instruction: Dict[str, Any])` | `str` |  | `config.py:topic` | `publish config.topic(config.INSTRUCTION_TOPIC)` |
| `Bus.wait` | [248–256](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/scenarios.py#L248-L256) | `(pred: Callable[[], bool], timeout: float, step: float=0.5)` | `bool` |  |  |  |
| `Bus.fleet_ready` | [259–265](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/scenarios.py#L259-L265) | `()` | `bool` |  |  |  |
| `Bus.plant_clear` | [267–269](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/scenarios.py#L267-L269) | `()` | `bool` |  |  |  |
| `Bus.why_not_ready` | [271–279](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/scenarios.py#L271-L279) | `()` | `str` |  |  |  |
| `run_scenario` | [283–366](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/scenarios.py#L283-L366) | `(bus: Bus, sc: Dict[str, Any], log=print)` | `Dict[str, Any]` |  | `simulation/tools/report.py:compute`, `check_invariants`, `check_expectations`, `check_quiet` |  |
| `teardown` | [369–407](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/scenarios.py#L369-L407) | `(bus: Bus, sc: Optional[Dict[str, Any]], log=print, timeout: float=240)` | `bool` | Bring the plant and the fleet back to a clean, idle state. |  |  |
| `summary_line` | [410–415](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/scenarios.py#L410-L415) | `(r: Dict[str, Any])` | `str` |  |  |  |
| `main` | [418–476](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/scenarios.py#L418-L476) | `(argv=None)` | `int` |  | `load_scenario`, `Bus`, `config.py:describe_mode`, `teardown`, `run_scenario`, `summary_line` |  |

## `simulation/tools/smoke_test.py`

135 lines · 0 classes, 0 methods, 1 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/smoke_test.py) · agents: [AG15](../../03_Agent_Documentation/Individual_Agent_Manuals/AG15_Test_and_Health_Tools.md) · status: Implemented · tested in simulation

> End-to-end check of the running simulation stack: waits until the fleet is up, gives it work, and passes only when every part ended in the RIGHT bin according to the digital twin's ground truth.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `main` | [36–131](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/smoke_test.py#L36-L131) | `()` |  |  | `mqtt_common.py:make_client`, `mqtt_common.py:connected_ok`, `config.py:topic`, `mqtt_common.py:parse_json`, `mqtt_common.py:start`, `config.py:describe_mode`, `mqtt_common.py:stop` | `publish config.topic(config.HMI_CONFIRM_TOPIC)`<br>`publish config.topic(config.HMI_PROMPT_TOPIC)`<br>`publish config.topic(config.INSTRUCTION_TOPIC)`<br>`subscribe [(config.topic(config.FLEET_STATUS_TOPIC), 0), (config.to...` |

## `simulation/twin/__init__.py`

1 lines · 0 classes, 0 methods, 0 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/__init__.py) · agents: [AG12](../../03_Agent_Documentation/Individual_Agent_Manuals/AG12_Digital_Twin_Engine.md) · status: Implemented · tested in simulation


*No functions or classes (module-level code only).*

## `simulation/twin/dobot.py`

214 lines · 1 classes, 6 methods, 1 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/dobot.py) · agents: [AG12](../../03_Agent_Documentation/Individual_Agent_Manuals/AG12_Digital_Twin_Engine.md) · status: Implemented · tested in simulation

> Emulated Dobot Nova 2 controller: the TCP dashboard port (29999) that drivers/dobot.py talks to, with the reply format of the Dobot TCP/IP Remote Control Interface ("ErrorID,{values},Cmd(args);"). The real-time feedback port (30004) is in feedback.py; it reports the joints and joint speeds this module animates.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `_lerp` | [34–36](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/dobot.py#L34-L36) | `(a: List[float], b: List[float], t: float)` | `List[float]` |  |  |  |
| **class `DobotEmulator`** | [39–214](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/dobot.py#L39-L214) |  |  |  |  |  |
| `DobotEmulator.__init__` | [40–70](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/dobot.py#L40-L70) | `(world: World, host: str='0.0.0.0', port: int=29999)` |  |  |  |  |
| `DobotEmulator.port` `@property` | [73–74](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/dobot.py#L73-L74) | `()` | `int` |  |  |  |
| `DobotEmulator.close` | [76–79](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/dobot.py#L76-L79) | `()` |  |  |  |  |
| `DobotEmulator.respond` | [82–138](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/dobot.py#L82-L138) | `(cmd: str)` | `str` |  |  |  |
| `DobotEmulator._run_project` | [141–205](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/dobot.py#L141-L205) | `(project: str)` |  |  | `_lerp`, `DobotEmulator._aborted` |  |
| `DobotEmulator._aborted` | [207–214](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/dobot.py#L207-L214) | `()` |  |  |  |  |

## `simulation/twin/engine.py`

312 lines · 1 classes, 7 methods, 2 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/engine.py) · agents: [AG12](../../03_Agent_Documentation/Individual_Agent_Manuals/AG12_Digital_Twin_Engine.md) · status: Implemented · tested in simulation

> The digital twin of the cell. One process that stands in for all the hardware, speaking each device's REAL interface, so the real agents run against it unchanged:


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `build_map` | [60–65](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/engine.py#L60-L65) | `(stations_path: str)` |  |  | `stations.py:load` |  |
| **class `TwinEngine`** | [68–283](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/engine.py#L68-L283) |  |  |  |  |  |
| `TwinEngine.__init__` | [69–105](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/engine.py#L69-L105) | `(args)` |  |  | `simulation/twin/world.py:load_json`, `simulation/twin/world.py:World`, `simulation/twin/onix.py:TwinOnix`, `build_map`, `simulation/twin/persist.py:Persister`, `simulation/twin/dobot.py:DobotEmulator`, `simulation/twin/feedback.py:FeedbackServer`, `mqtt_common.py:make_client` (+1) |  |
| `TwinEngine._publish_result` | [108–113](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/engine.py#L108-L113) | `(payload, _in_state)` |  |  |  | `publish self.t_result` |
| `TwinEngine.links` | [115–135](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/engine.py#L115-L135) | `()` |  | The emulated device interfaces and who uses them: the device side of the GUI's links panel. |  |  |
| `TwinEngine._on_connect` | [137–145](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/engine.py#L137-L145) | `(c, u, flags, rc, props)` |  |  | `mqtt_common.py:connected_ok`, `config.py:topic`, `stations.py:load` | `publish config.topic('twin/info')`<br>`subscribe self.t_control` |
| `TwinEngine._on_message` | [147–154](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/engine.py#L147-L154) | `(c, u, msg)` |  |  | `mqtt_common.py:parse_json`, `TwinEngine.control` |  |
| `TwinEngine.control` | [157–244](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/engine.py#L157-L244) | `(cmd)` |  |  |  |  |
| `TwinEngine.run` | [247–283](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/engine.py#L247-L283) | `()` |  |  | `mqtt_common.py:guarded`, `mqtt_common.py:start`, `TwinEngine.links`, `mqtt_common.py:stop` | `publish self.t_events`<br>`publish self.t_links`<br>`publish self.t_state` |
| `main` | [286–308](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/engine.py#L286-L308) | `()` |  |  | `config.py:describe_mode`, `TwinEngine` |  |

## `simulation/twin/feedback.py`

178 lines · 2 classes, 4 methods, 3 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/feedback.py) · agents: [AG12](../../03_Agent_Documentation/Individual_Agent_Manuals/AG12_Digital_Twin_Engine.md) · status: Implemented · tested in simulation

> The Nova 2 controller's real-time feedback port (TCP 30004), emulated by the digital twin, plus the packet layout and a parser for the twin and its tests.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| **class `FeedbackError`** | [70–71](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/feedback.py#L70-L71) | bases: ValueError |  |  |  |  |
| `pack_feedback` | [74–87](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/feedback.py#L74-L87) | `(**values)` | `bytes` | One packet; fields not given are 0 (size, test value and robot type are set). |  |  |
| `parse_feedback` | [90–102](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/feedback.py#L90-L102) | `(packet: bytes)` | `Dict[str, Any]` | One 1440-byte packet -&gt; dict of FIELDS (vectors as lists of float). | `FeedbackError` |  |
| `packet_from_arm` | [105–114](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/feedback.py#L105-L114) | `(arm: Dict[str, Any], now: Optional[float]=None)` | `bytes` | The packet the controller would send for the twin's arm state (World.arm). | `pack_feedback` |  |
| **class `FeedbackServer`** | [117–178](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/feedback.py#L117-L178) |  |  | Pushes packet_from_arm(snapshot()) every 8 ms to every connected client. |  |  |
| `FeedbackServer.__init__` | [123–165](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/feedback.py#L123-L165) | `(snapshot: Callable[[], Dict[str, Any]], host: str='0.0.0.0', port: int=30004, period_s...)` |  |  | `packet_from_arm` |  |
| `FeedbackServer.port` `@property` | [168–169](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/feedback.py#L168-L169) | `()` | `int` |  |  |  |
| `FeedbackServer.stats` | [171–173](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/feedback.py#L171-L173) | `()` | `Dict[str, Any]` |  |  |  |
| `FeedbackServer.close` | [175–178](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/feedback.py#L175-L178) | `()` |  |  |  |  |

## `simulation/twin/noise.py`

107 lines · 1 classes, 10 methods, 0 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/noise.py) · agents: [AG12](../../03_Agent_Documentation/Individual_Agent_Manuals/AG12_Digital_Twin_Engine.md) · status: Implemented · tested in simulation

> Seeded sim-to-real disturbances for the digital twin.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| **class `Noise`** | [39–107](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/noise.py#L39-L107) |  |  |  |  |  |
| `Noise.__init__` | [40–41](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/noise.py#L40-L41) | `(cfg: Optional[Dict[str, Any]]=None, seed: Optional[int]=None)` |  |  | `Noise.configure` |  |
| `Noise.configure` | [43–58](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/noise.py#L43-L58) | `(cfg: Optional[Dict[str, Any]]=None, seed: Optional[int]=None)` |  | (Re)set every knob and restart the random streams. |  |  |
| `Noise.active` `@property` | [61–62](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/noise.py#L61-L62) | `()` | `bool` |  |  |  |
| `Noise.view` | [64–65](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/noise.py#L64-L65) | `()` | `Dict[str, Any]` |  |  |  |
| `Noise._factor` | [67–69](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/noise.py#L67-L69) | `(stream: str, sd: float)` | `float` |  |  |  |
| `Noise.amr_goal` | [72–83](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/noise.py#L72-L83) | `(x: float, y: float, theta: float)` | `Tuple[float, float, float, float]` | Where the base really stops for a goal, and the speed factor for this mission. |  |  |
| `Noise.arm_duration_factor` | [86–88](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/noise.py#L86-L88) | `()` | `float` |  | `Noise._factor` |  |
| `Noise.arm_grasp_fails` | [90–95](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/noise.py#L90-L95) | `()` | `bool` |  |  |  |
| `Noise.camera_delay_s` | [98–103](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/noise.py#L98-L103) | `()` | `float` |  |  |  |
| `Noise.belt_speed_factor` | [105–107](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/noise.py#L105-L107) | `()` | `float` |  | `Noise._factor` |  |

## `simulation/twin/onix.py`

78 lines · 1 classes, 5 methods, 0 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/onix.py) · agents: [AG12](../../03_Agent_Documentation/Individual_Agent_Manuals/AG12_Digital_Twin_Engine.md) · status: Implemented · tested in simulation

> The twin's ONIX AMR: tools/onix_simulator.py (the same HTTP :3000 / WS :4000 / WS :7000 API the real robot speaks, also used by the driver tests) plus the twin's optional arrival disturbances.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| **class `TwinOnix`** | [27–78](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/onix.py#L27-L78) | bases: OnixSimulator |  |  |  |  |
| `TwinOnix.__init__` | [28–39](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/onix.py#L28-L39) | `(*args, noise: Optional[Noise]=None, **kwargs)` |  |  |  |  |
| `TwinOnix._control_handler` | [42–49](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/onix.py#L42-L49) | `(ws)` |  | who is connected: counted around the simulator's own handlers, which stay unchanged |  |  |
| `TwinOnix._status_handler` | [51–58](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/onix.py#L51-L58) | `(ws)` |  |  |  |  |
| `TwinOnix.set_nominal_speed` | [60–64](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/onix.py#L60-L64) | `(speed: float, turn_speed: float)` |  | Plant speed changed (twin speed factor): keep this mission's jitter on top. |  |  |
| `TwinOnix.set_goal` | [66–78](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/onix.py#L66-L78) | `(x, y, theta)` |  |  |  |  |

## `simulation/twin/persist.py`

233 lines · 2 classes, 4 methods, 6 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/persist.py) · agents: [AG12](../../03_Agent_Documentation/Individual_Agent_Manuals/AG12_Digital_Twin_Engine.md) · status: Implemented · tested in simulation

> What the digital twin keeps across its own restart (TWIN_STATE_PATH, on the twin-state volume in Docker). Without it, restarting the twin (a code update, a crash, `docker compose up` after a change) zeroes the KPI counters and bins of a long soak run, and teleports the AMR back to its start pose while the scheduler, whose own state survives on its volume, still has it elsewhere.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| **class `StateError`** | [46–47](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/persist.py#L46-L47) | bases: ValueError |  |  |  |  |
| `dump` | [50–70](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/persist.py#L50-L70) | `(world)` | `Dict[str, Any]` | The part of the world that survives a restart, as plain JSON data. |  |  |
| `_num` | [73–80](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/persist.py#L73-L80) | `(v, what)` | `float` |  | `StateError` |  |
| `_count` | [83–87](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/persist.py#L83-L87) | `(v, what)` | `int` |  | `_num`, `StateError` |  |
| `restore` | [90–154](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/persist.py#L90-L154) | `(world, data: Dict[str, Any])` | `List[str]` | Apply a dump() to a freshly built world, before its emulators serve anyone. | `StateError`, `_count`, `_num` |  |
| `save` | [157–166](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/persist.py#L157-L166) | `(path: str, data: Dict[str, Any])` | `None` | Atomic: the file is either the previous state or this one, never half. |  |  |
| `load` | [169–177](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/persist.py#L169-L177) | `(path: str)` | `Optional[Dict[str, Any]]` | None if there is no saved state; StateError if there is one we can't read. | `StateError` |  |
| **class `Persister`** | [180–233](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/persist.py#L180-L233) |  |  | Restores the world at start, then saves it every `period_s` when it changed, and once more at shutdown. |  |  |
| `Persister.__init__` | [184–190](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/persist.py#L184-L190) | `(world, path: str, period_s: float=5.0)` |  |  |  |  |
| `Persister.restore` | [192–212](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/persist.py#L192-L212) | `()` | `bool` |  | `load`, `restore`, `dump` |  |
| `Persister.maybe_save` | [214–219](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/persist.py#L214-L219) | `(now: Optional[float]=None)` | `bool` |  | `Persister.save_now` |  |
| `Persister.save_now` | [221–233](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/persist.py#L221-L233) | `()` | `bool` |  | `dump`, `save` |  |

## `simulation/twin/world.py`

406 lines · 2 classes, 22 methods, 1 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/world.py) · agents: [AG12](../../03_Agent_Documentation/Individual_Agent_Manuals/AG12_Digital_Twin_Engine.md) · status: Implemented · tested in simulation

> The digital twin's plant model: one shared, lock-protected world with the ONIX base, the Dobot Nova 2 on it, the Opta conveyor with its camera, the part source and the bins. Every part is tracked from the moment the arm picks it up until it lands in a bin, together with its TRUE quality, so the twin can check what the real system can't: whether each part was routed correctly.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| **class `Part`** | [34–50](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/world.py#L34-L50) |  |  |  |  |  |
| `Part.__init__` | [37–46](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/world.py#L37-L46) | `(product: str, defective: bool, pid: Optional[str]=None)` |  |  |  |  |
| `Part.view` | [48–50](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/world.py#L48-L50) | `()` | `Dict[str, Any]` |  |  |  |
| **class `World`** | [53–401](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/world.py#L53-L401) |  |  |  |  |  |
| `World.__init__` | [54–96](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/world.py#L54-L96) | `(layout: Dict[str, Any], stations_path: str, site: Dict[str, Any], arm_projects: Dict[s...)` |  |  | `simulation/twin/noise.py:Noise` |  |
| `World.event` | [99–100](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/world.py#L99-L100) | `(kind: str, text: str, **fields)` |  |  |  |  |
| `World.location_pose` | [102–104](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/world.py#L102-L104) | `(name: str)` |  |  | `stations.py:load`, `stations.py:location_pose` |  |
| `World.amr_pose` | [106–108](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/world.py#L106-L108) | `()` |  |  |  |  |
| `World.base_at` | [110–122](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/world.py#L110-L122) | `(location: str)` | `Optional[str]` | None if the base is within the arm's reach of `location`, else why not. | `World.location_pose`, `World.amr_pose` |  |
| `World.is_conveyor_location` | [124–126](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/world.py#L124-L126) | `(location: str)` | `bool` |  |  |  |
| `World.part_on_belt` | [128–129](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/world.py#L128-L129) | `()` | `Optional[Part]` |  |  |  |
| `World.sensors` | [131–140](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/world.py#L131-L140) | `()` | `Dict[str, bool]` |  |  |  |
| `World.arm_grasp` | [143–211](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/world.py#L143-L211) | `(action: str, location: str)` | `Optional[str]` | The moment the gripper closes/opens. | `World.base_at`, `World.is_conveyor_location`, `World.part_on_belt`, `World.sensors`, `World.event`, `Part` |  |
| `World.exit_part_ready` | [213–215](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/world.py#L213-L215) | `()` | `bool` |  | `World.sensors` |  |
| `World._enter` | [218–221](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/world.py#L218-L221) | `(state: str, why: str)` |  |  | `World.event` |  |
| `World._fault` | [223–227](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/world.py#L223-L227) | `(fault: str, why: str)` |  |  | `World._enter` |  |
| `World.opta_reset` | [229–233](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/world.py#L229-L233) | `()` |  |  | `World._enter` |  |
| `World.opta_stop` | [235–238](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/world.py#L235-L238) | `()` |  |  | `World._enter` |  |
| `World._camera_verdict` | [240–260](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/world.py#L240-L260) | `(p: Part)` | `Dict[str, Any]` |  |  |  |
| `World._tick_conveyor` | [262–336](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/world.py#L262-L336) | `(now: float, dt: float)` |  |  | `World.sensors`, `World._enter`, `World._fault`, `World.part_on_belt`, `World._camera_verdict`, `World.event` |  |
| `World._tick_battery` | [339–359](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/world.py#L339-L359) | `(dt: float)` |  |  | `World.location_pose` |  |
| `World.tick` | [361–365](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/world.py#L361-L365) | `(dt: float)` |  |  | `World._tick_conveyor`, `World._tick_battery` |  |
| `World.arm_feedback_state` | [367–371](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/world.py#L367-L371) | `()` | `Dict[str, Any]` | Copy of what the real-time feedback port reports, taken under the lock. |  |  |
| `World.snapshot` | [374–401](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/world.py#L374-L401) | `()` | `Dict[str, Any]` |  | `World.sensors` |  |
| `load_json` | [404–406](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/world.py#L404-L406) | `(path: str)` | `Dict[str, Any]` |  |  |  |

## `stations.py`

169 lines · 1 classes, 0 methods, 14 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/stations.py) · agents: [AG04](../../03_Agent_Documentation/Individual_Agent_Manuals/AG04_AMR_Subsystem_Agent.md), [AG16](../../03_Agent_Documentation/Individual_Agent_Manuals/AG16_Launcher_and_Operator_Tools.md) · status: Implemented · needs hardware validation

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

## `task_decomposer.py`

143 lines · 0 classes, 0 methods, 2 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/task_decomposer.py) · agents: [AG02](../../03_Agent_Documentation/Individual_Agent_Manuals/AG02_Task_Scheduler.md) · status: Implemented · tested in simulation

> Turns the reasoning agent's structured instruction into an ordered list of atomic subtasks. Two new fields versus the first version matter a lot now that robots are mobile-manipulator combos with two subsystems:


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `decompose_pick_qc_route` | [61–132](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/task_decomposer.py#L61-L132) | `(instruction: Dict[str, Any], conveyor: Optional[Dict[str, Any]]=None)` | `List[Dict[str, Any]]` | Handles: { product, source, quality_check, success_dest, fail_dest } Produces: navigate -&gt; pick -&gt; navigate -&gt; quality_check -&gt; (branch) -&gt; navigate -&gt; place With a conveyor at th… |  |  |
| `decompose` | [135–143](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/task_decomposer.py#L135-L143) | `(instruction: Dict[str, Any], site=None)` | `List[Dict[str, Any]]` | Dispatch to the right decomposition strategy based on instruction shape. | `decompose_pick_qc_route` |  |

## `tests/conftest.py`

102 lines · 2 classes, 8 methods, 6 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/conftest.py) · agents: — · status: Test code

> Shared fixtures. No broker or hardware needed except where a test says so.


14 test functions and helpers: [`FakeMQTT.__init__`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/conftest.py#L26), [`FakeMQTT.publish_task`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/conftest.py#L31), [`FakeMQTT.publish_cancel`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/conftest.py#L34), [`FakeMQTT.publish_event`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/conftest.py#L37), [`FakeMQTT.event_names`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/conftest.py#L40), [`Clock.__init__`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/conftest.py#L45), [`Clock.__call__`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/conftest.py#L48), [`Clock.advance`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/conftest.py#L51), [`site`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/conftest.py#L60), [`conveyor_site`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/conftest.py#L70), [`clock`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/conftest.py#L78), [`healthy_registry`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/conftest.py#L82), [`registry`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/conftest.py#L92), [`beat`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/conftest.py#L96)

## `tests/fake_amr.py`

113 lines · 1 classes, 6 methods, 0 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/fake_amr.py) · agents: — · status: Test code

> A fake web-dashboard AMR (token login + JSON status/goto/cancel), shaped like what such robots typically expose. Used to test drivers/http_amr.py; the real robot's endpoints come from the capture (docs/AMR_API_CAPTURE.md).


6 test functions and helpers: [`FakeAMR.__init__`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/fake_amr.py#L13), [`FakeAMR.url`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/fake_amr.py#L86), [`FakeAMR.close`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/fake_amr.py#L89), [`FakeAMR.goto`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/fake_amr.py#L92), [`FakeAMR._tick`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/fake_amr.py#L98), [`FakeAMR.nav_posts`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/fake_amr.py#L112)

## `tests/fake_dobot.py`

106 lines · 1 classes, 5 methods, 0 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/fake_dobot.py) · agents: — · status: Test code

> Fake Dobot controller (dashboard port) following the reply format of the Dobot TCP/IP Remote Control Interface Guide: "ErrorID,{values},Cmd(args);". For testing drivers/dobot.py only -- not a substitute for the real arm.


5 test functions and helpers: [`FakeDobot.__init__`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/fake_dobot.py#L13), [`FakeDobot.port`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/fake_dobot.py#L42), [`FakeDobot.close`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/fake_dobot.py#L45), [`FakeDobot._tick`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/fake_dobot.py#L49), [`FakeDobot.respond`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/fake_dobot.py#L56)

## `tests/fake_ur.py`

126 lines · 1 classes, 9 methods, 0 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/fake_ur.py) · agents: — · status: Test code

> A fake UR controller: Dashboard Server (line protocol, responses per the PolyScope 5 Dashboard Server manual) + Modbus TCP server (FC3/FC6). Used to test drivers/ur.py without a robot. It is NOT a substitute for testing against URSim or the real arm.


9 test functions and helpers: [`FakeUR.__init__`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/fake_ur.py#L15), [`FakeUR.dash_port`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/fake_ur.py#L33), [`FakeUR.modbus_port`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/fake_ur.py#L37), [`FakeUR.close`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/fake_ur.py#L40), [`FakeUR._serve`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/fake_ur.py#L45), [`FakeUR._tick`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/fake_ur.py#L52), [`FakeUR.respond`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/fake_ur.py#L60), [`FakeUR._dash_handler`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/fake_ur.py#L90), [`FakeUR._modbus_handler`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/fake_ur.py#L101)

## `tests/mqtt_fixtures.py`

118 lines · 1 classes, 1 methods, 6 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/mqtt_fixtures.py) · agents: — · status: Test code

> Broker fixture shared by tests that need a real MQTT broker (EMQX via TEST_MQTT_*, else local mosquitto).


7 test functions and helpers: [`wait_for`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/mqtt_fixtures.py#L18), [`Broker.env`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/mqtt_fixtures.py#L36), [`broker`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/mqtt_fixtures.py#L47), [`_port_open`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/mqtt_fixtures.py#L74), [`clear_retained`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/mqtt_fixtures.py#L82), [`purge_sessions`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/mqtt_fixtures.py#L97), [`_purge_one`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/mqtt_fixtures.py#L106)

## `tests/test_conveyor.py`

659 lines · 0 classes, 0 methods, 52 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_conveyor.py) · agents: — · status: Test code

> Conveyor QC station (the conveyor agent: Arduino Opta + Hikrobot SC3000).


52 test functions and helpers: [`conveyor`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_conveyor.py#L35), [`inspect`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_conveyor.py#L51), [`test_opta_verdicts`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_conveyor.py#L59), [`test_invalid_message_can_be_a_failed_inspection_instead`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_conveyor.py#L69), [`test_unrecognised_verdict_is_never_a_pass`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_conveyor.py#L79), [`test_result_that_arrived_before_the_qc_step_is_used`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_conveyor.py#L87), [`test_result_from_before_the_part_was_loaded_is_ignored`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_conveyor.py#L96), [`test_each_result_is_used_once`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_conveyor.py#L103), [`test_two_results_for_one_part_is_ambiguous_and_never_routes`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_conveyor.py#L114), [`test_second_result_during_exit_travel_is_ambiguous`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_conveyor.py#L125), [`test_verdict_is_reported_only_once_the_part_can_be_at_the_exit`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_conveyor.py#L134), [`test_cancel_during_exit_travel`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_conveyor.py#L144), [`test_retry_after_a_cancel_during_exit_travel_still_gets_the_verdict`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_conveyor.py#L154), [`test_operator_reset_forgets_missing_and_buffered_verdicts`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_conveyor.py#L165), [`test_stale_verdict_after_a_missed_one_fails_closed`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_conveyor.py#L181), [`test_late_verdict_that_arrives_before_the_next_load_pays_the_debt`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_conveyor.py#L201), [`test_retry_of_the_same_part_takes_its_late_verdict`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_conveyor.py#L215), [`test_age_ms_matches_by_inspection_time`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_conveyor.py#L224), [`test_waits_for_a_result_that_comes_later`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_conveyor.py#L235), [`test_duplicate_delivery_counts_once`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_conveyor.py#L244), [`test_retained_and_garbage_messages_are_ignored`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_conveyor.py#L253), [`test_without_not_before_a_recent_result_is_accepted`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_conveyor.py#L267), [`test_cancel_while_waiting`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_conveyor.py#L273), [`test_state_reports_link_and_last_result`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_conveyor.py#L282), [`test_topic_follows_the_run_mode_namespace_unless_told_not_to`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_conveyor.py#L292), [`make`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_conveyor.py#L299), [`ack`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_conveyor.py#L304), [`steps`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_conveyor.py#L312), [`test_conveyor_decomposition_order`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_conveyor.py#L316), [`test_conveyor_job_end_to_end`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_conveyor.py#L328), [`run_to_conveyor_qc`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_conveyor.py#L360), [`test_conveyor_qc_failure_releases_empty_carrier`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_conveyor.py#L366), [`test_conveyor_qc_retry_keeps_not_before`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_conveyor.py#L381), [`test_cancel_during_conveyor_qc_frees_carrier_and_blocks_the_belt`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_conveyor.py#L394), [`test_failed_load_onto_belt_flags_robot_and_station`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_conveyor.py#L414), [`test_one_part_on_the_belt_at_a_time_and_qc_only_on_the_conveyor_station`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_conveyor.py#L426), [`test_belt_is_not_loaded_while_its_station_is_down`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_conveyor.py#L461), [`test_conveyor_station_must_exist_and_serve_the_location`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_conveyor.py#L472), [`test_conveyor_station_may_not_work_elsewhere`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_conveyor.py#L480), [`test_reset_refused_while_the_belt_is_still_in_use`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_conveyor.py#L487), [`test_state_saved_before_belt_steps_named_their_station_is_upgraded`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_conveyor.py#L503), [`exit_site`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_conveyor.py#L518), [`test_conveyor_with_separate_exit_location`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_conveyor.py#L525), [`test_driving_to_the_exit_fails_task_instead_of_restarting_it`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_conveyor.py#L543), [`test_exit_location_needs_coordinates_too`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_conveyor.py#L559), [`test_conveyor_flag_forms`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_conveyor.py#L574), [`test_bad_conveyor_config_rejected`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_conveyor.py#L583), [`test_every_shipped_agent_config_uses_a_known_driver`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_conveyor.py#L591), [`test_dobot_projects_cover_every_pick_and_place_of_the_shipped_job`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_conveyor.py#L603), [`test_conveyor_agent_config_matches_the_opta_sketch`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_conveyor.py#L612), [`test_driver_reads_the_opta_messages_over_mqtt`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_conveyor.py#L625), [`test_conveyor_simulator_refuses_real_mode`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_conveyor.py#L655)

## `tests/test_dobot.py`

158 lines · 0 classes, 0 methods, 19 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_dobot.py) · agents: — · status: Test code

> drivers/dobot.py against a fake controller that speaks the documented reply format.


19 test functions and helpers: [`arm`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_dobot.py#L12), [`driver`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_dobot.py#L18), [`run`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_dobot.py#L26), [`test_success_with_result_register`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_dobot.py#L30), [`test_project_reports_failure`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_dobot.py#L37), [`test_project_ends_without_result`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_dobot.py#L43), [`test_alarm_during_project`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_dobot.py#L49), [`test_disabled_during_project_is_failure`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_dobot.py#L57), [`test_preflight_refuses`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_dobot.py#L64), [`test_auto_enable`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_dobot.py#L71), [`test_cancel_stops_project`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_dobot.py#L78), [`test_timeout_stops_project`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_dobot.py#L87), [`test_unknown_project_and_zone`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_dobot.py#L93), [`test_v3_protocol`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_dobot.py#L99), [`test_state_and_result_channel_check`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_dobot.py#L115), [`test_result_channel_unusable_on_v3_reported`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_dobot.py#L125), [`test_unreachable_controller`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_dobot.py#L134), [`test_travel_pose_required_after_project`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_dobot.py#L144), [`test_travel_joints_placeholder_rejected`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_dobot.py#L156)

## `tests/test_drivers.py`

292 lines · 1 classes, 3 methods, 26 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_drivers.py) · agents: — · status: Test code

> Driver tests against local fakes of the vendor interfaces (no hardware).


29 test functions and helpers: [`fake_ur`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_drivers.py#L18), [`ur_driver`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_drivers.py#L24), [`run`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_drivers.py#L32), [`test_ur_success`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_drivers.py#L36), [`test_ur_program_reports_failure`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_drivers.py#L42), [`test_ur_program_ends_without_result`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_drivers.py#L48), [`test_ur_protective_stop_during_program`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_drivers.py#L53), [`test_ur_preflight_refuses`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_drivers.py#L65), [`test_ur_unknown_zone_and_missing_program`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_drivers.py#L72), [`test_ur_protective_stop_pauses_program_fails_fast`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_drivers.py#L78), [`test_ur_cancel_stops_program`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_drivers.py#L92), [`test_ur_timeout`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_drivers.py#L101), [`test_ur_state`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_drivers.py#L108), [`test_ur_unreachable`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_drivers.py#L116), [`FakeMiR.__init__`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_drivers.py#L127), [`FakeMiR.port`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_drivers.py#L199), [`FakeMiR.close`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_drivers.py#L202), [`fake_mir`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_drivers.py#L207), [`mir_driver`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_drivers.py#L213), [`test_mir_navigate_success_with_correct_auth`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_drivers.py#L222), [`test_mir_wrong_password`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_drivers.py#L227), [`test_mir_mission_aborted`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_drivers.py#L232), [`test_mir_not_ready`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_drivers.py#L239), [`test_mir_unknown_zone_and_unknown_mission`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_drivers.py#L246), [`test_mir_cancel_deletes_queue_entry`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_drivers.py#L252), [`test_mir_estop_mid_mission_fails_fast_and_aborts`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_drivers.py#L260), [`test_mir_state`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_drivers.py#L272), [`test_env_substitution`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_drivers.py#L282), [`test_env_substitution_missing`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_drivers.py#L289)

## `tests/test_gui_links.py`

156 lines · 0 classes, 0 methods, 9 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_gui_links.py) · agents: — · status: Test code

> The GUI's links panel (simulation/gui/server.py build_links / probe_llm) and the twin's device-side counters it shows (simulation/twin: dashboard and WebSocket clients).


9 test functions and helpers: [`item`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_gui_links.py#L19), [`rows_by_name`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_gui_links.py#L23), [`test_infrastructure_and_agents`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_gui_links.py#L27), [`test_broker_down_and_scheduler_stopped`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_gui_links.py#L47), [`test_twin_device_rows_are_marked_simulated`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_gui_links.py#L56), [`test_a_link_used_by_short_connections_is_in_use`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_gui_links.py#L72), [`tags_server`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_gui_links.py#L86), [`test_llm_probe`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_gui_links.py#L105), [`test_twin_counts_its_clients`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_gui_links.py#L125)

## `tests/test_healthcheck.py`

124 lines · 0 classes, 0 methods, 10 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_healthcheck.py) · agents: — · status: Test code

> Container health checks (simulation/tools/healthcheck.py).


10 test functions and helpers: [`_retain`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_healthcheck.py#L21), [`test_agent_healthy_when_online_and_fresh`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_healthcheck.py#L30), [`test_agent_unhealthy_when_stale_offline_or_missing`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_healthcheck.py#L37), [`test_agent_check_stays_inside_its_namespace`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_healthcheck.py#L50), [`test_scheduler_running_vs_stopped`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_healthcheck.py#L57), [`test_unreachable_broker_is_unhealthy_not_a_crash`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_healthcheck.py#L67), [`http_server`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_healthcheck.py#L73), [`test_http_and_llm_checks`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_healthcheck.py#L92), [`test_sqlite_heartbeat`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_healthcheck.py#L104), [`test_cli_exit_codes`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_healthcheck.py#L121)

## `tests/test_http_amr.py`

140 lines · 0 classes, 0 methods, 16 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_http_amr.py) · agents: — · status: Test code

> drivers/http_amr.py against a fake web-dashboard robot.


16 test functions and helpers: [`amr`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_http_amr.py#L13), [`driver`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_http_amr.py#L19), [`nav`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_http_amr.py#L41), [`test_navigate_success_ignores_stale_success`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_http_amr.py#L45), [`test_already_at_target`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_http_amr.py#L54), [`test_navigation_failure_reports_robot_error`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_http_amr.py#L59), [`test_rejected_goal`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_http_amr.py#L65), [`test_unmapped_zone`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_http_amr.py#L70), [`test_estop_before_and_during`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_http_amr.py#L75), [`test_never_starts_moving`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_http_amr.py#L88), [`test_cancel`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_http_amr.py#L95), [`test_refuses_when_robot_already_moving`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_http_amr.py#L103), [`test_token_expiry_relogin`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_http_amr.py#L109), [`test_state_battery_scaling_and_estop`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_http_amr.py#L117), [`test_unreachable`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_http_amr.py#L126), [`test_util_helpers`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_http_amr.py#L135)

## `tests/test_integration_mqtt.py`

444 lines · 2 classes, 11 methods, 10 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_integration_mqtt.py) · agents: — · status: Test code

> End-to-end tests over a real MQTT broker with simulated robots: scheduler + robot agents + reasoning agent, all talking MQTT exactly as in production.


21 test functions and helpers: [`Listener.__init__`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_integration_mqtt.py#L46), [`Listener.json`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_integration_mqtt.py#L55), [`Listener.publish`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_integration_mqtt.py#L65), [`Listener.close`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_integration_mqtt.py#L68), [`Stack.__init__`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_integration_mqtt.py#L76), [`Stack.add_agent`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_integration_mqtt.py#L107), [`Stack.add_driver_agent`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_integration_mqtt.py#L116), [`Stack._on_instruction`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_integration_mqtt.py#L124), [`Stack._tick`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_integration_mqtt.py#L130), [`Stack.all_healthy`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_integration_mqtt.py#L137), [`Stack.close`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_integration_mqtt.py#L140), [`stack`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_integration_mqtt.py#L153), [`test_end_to_end_task_over_mqtt`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_integration_mqtt.py#L160), [`test_garbage_messages_do_not_kill_scheduler`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_integration_mqtt.py#L173), [`test_three_parallel_tasks_complete`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_integration_mqtt.py#L187), [`test_task_survives_agent_wifi_drop`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_integration_mqtt.py#L195), [`test_agent_crash_publishes_last_will_and_robot_is_skipped`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_integration_mqtt.py#L223), [`test_operator_cancel_over_mqtt`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_integration_mqtt.py#L237), [`test_reasoning_agent_validates_llm_output`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_integration_mqtt.py#L256), [`test_full_job_with_dobot_and_web_amr_drivers`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_integration_mqtt.py#L283), [`test_robot_01_as_deployed_onix_dobot_qc`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_integration_mqtt.py#L343)

## `tests/test_locations.py`

182 lines · 1 classes, 0 methods, 14 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_locations.py) · agents: — · status: Test code

> Location coordinates end to end, without a broker: * the scheduler refuses jobs whose locations no base has coordinates for; * a carrier job only goes to a robot whose base covers all its locations; * the arm refuses to pick/place unless its base reports it is at the zone; * the ONIX driver's heartbeat reports the verified arrival location.


14 test functions and helpers: [`make`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_locations.py#L24), [`report`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_locations.py#L29), [`test_no_base_reporting_means_no_restriction`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_locations.py#L35), [`test_job_refused_when_no_base_has_coordinates`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_locations.py#L42), [`test_carrier_goes_to_a_robot_whose_base_covers_every_location`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_locations.py#L51), [`test_job_waits_until_the_location_is_taught`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_locations.py#L62), [`test_locations_survive_a_last_will_and_show_in_fleet_view`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_locations.py#L76), [`arm_agent`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_locations.py#L91), [`last_status`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_locations.py#L100), [`test_arm_refuses_unless_base_is_at_the_zone`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_locations.py#L104), [`test_require_base_at_zone_must_be_interlocked`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_locations.py#L121), [`test_base_heartbeat_carries_location_and_hides_it_while_driving`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_locations.py#L126), [`onix`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_locations.py#L151), [`test_onix_reports_verified_arrival_even_where_names_overlap`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_locations.py#L166)

## `tests/test_mir_emulator.py`

103 lines · 0 classes, 0 methods, 9 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_mir_emulator.py) · agents: — · status: Test code

> Optional conformance test of drivers/mir.py against a spec-based MiR REST emulator (https://github.com/JimothyJohn/amr-emulator), which enforces the real auth scheme, mission-queue lifecycle and fault states.


9 test functions and helpers: [`_driver`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_mir_emulator.py#L26), [`_faults`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_mir_emulator.py#L39), [`_clear_faults`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_mir_emulator.py#L48), [`test_state_and_auth`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_mir_emulator.py#L53), [`test_navigate_runs_mission_to_done`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_mir_emulator.py#L58), [`test_cancel_aborts_mission`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_mir_emulator.py#L65), [`test_emergency_stop_reported_and_refused`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_mir_emulator.py#L76), [`test_mission_failure_mid_drive_is_reported`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_mir_emulator.py#L89), [`test_estop_mid_drive_fails_fast`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_mir_emulator.py#L98)

## `tests/test_modes.py`

53 lines · 0 classes, 0 methods, 6 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_modes.py) · agents: — · status: Test code

> Real/test mode isolation on a shared broker.


6 test functions and helpers: [`test_topics_are_namespaced_and_foreign_namespace_ignored`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_modes.py#L12), [`run`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_modes.py#L22), [`test_config_test_mode_defaults`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_modes.py#L29), [`test_cli_flag_selects_test_mode`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_modes.py#L38), [`test_sim_fleet_refuses_real_mode`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_modes.py#L44), [`test_sim_agent_refused_in_real_mode_unless_stand_in`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_modes.py#L49)

## `tests/test_mqtt_scanner.py`

131 lines · 0 classes, 0 methods, 9 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_mqtt_scanner.py) · agents: — · status: Test code

> MQTT-only QC scanner: drivers/mqtt_inspection.py &lt;-&gt; tools/scanner_bridge.py over a real broker.


9 test functions and helpers: [`start_bridge`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_mqtt_scanner.py#L19), [`stop_bridge`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_mqtt_scanner.py#L26), [`make_driver`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_mqtt_scanner.py#L34), [`inspect`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_mqtt_scanner.py#L43), [`test_simulated_scanner_verdicts`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_mqtt_scanner.py#L49), [`test_command_scanner`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_mqtt_scanner.py#L68), [`test_no_scanner_times_out_and_reports_why`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_mqtt_scanner.py#L84), [`test_scanner_going_offline_is_seen`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_mqtt_scanner.py#L96), [`test_foreign_and_late_results_are_ignored_and_cancel_works`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_mqtt_scanner.py#L108)

## `tests/test_onix.py`

188 lines · 0 classes, 0 methods, 24 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_onix.py) · agents: — · status: Test code

> drivers/onix.py against the ONIX simulator (same API as the robot's web app).


24 test functions and helpers: [`sim`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_onix.py#L16), [`stations_file`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_onix.py#L25), [`driver`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_onix.py#L35), [`nav`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_onix.py#L43), [`sent`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_onix.py#L47), [`test_drives_to_coordinates_and_verifies_arrival`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_onix.py#L51), [`test_station_mode_uses_path_navigation`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_onix.py#L63), [`test_coordinates_reread_for_every_move`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_onix.py#L69), [`test_small_positioning_error_within_tolerance_is_accepted`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_onix.py#L78), [`test_stopping_short_of_the_target_fails_and_cancels`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_onix.py#L84), [`test_wrong_final_heading_fails`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_onix.py#L91), [`test_blocked_on_the_way`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_onix.py#L97), [`test_goal_rejected`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_onix.py#L103), [`test_goal_ignored`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_onix.py#L109), [`test_estop_before_start_refuses`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_onix.py#L115), [`test_estop_during_drive`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_onix.py#L122), [`test_not_localized_refuses_and_lost_localization_fails`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_onix.py#L129), [`test_persistent_robot_error_fails`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_onix.py#L140), [`test_cancel_stops_the_robot`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_onix.py#L148), [`test_mission_timeout`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_onix.py#L156), [`test_already_moving_refuses`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_onix.py#L162), [`test_unassigned_unknown_and_missing_locations`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_onix.py#L170), [`test_wrong_api_key`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_onix.py#L179), [`test_unreachable_robot`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_onix.py#L184)

## `tests/test_recorder.py`

148 lines · 0 classes, 0 methods, 8 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_recorder.py) · agents: — · status: Test code

> The flight recorder (simulation/recorder/recorder.py): what is stored, how it is bounded, that it never publishes, and the process against a real broker.


8 test functions and helpers: [`_rows`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_recorder.py#L21), [`_meta`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_recorder.py#L29), [`test_rates_and_downsampler`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_recorder.py#L37), [`test_store_retention_by_age_and_size`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_recorder.py#L50), [`test_recorder_stores_relative_topics_and_keeps_replays`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_recorder.py#L69), [`test_no_heartbeat_while_disconnected`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_recorder.py#L98), [`test_the_recorder_never_publishes`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_recorder.py#L111), [`test_recorder_process_against_a_broker`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_recorder.py#L116)

## `tests/test_report.py`

162 lines · 1 classes, 6 methods, 7 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_report.py) · agents: — · status: Test code

> KPIs from a recording (simulation/tools/report.py), on synthetic recordings with known answers: jobs, steps, retries, links, twin truth, the sim-vs-real gap and the calibration hints.


13 test functions and helpers: [`Run.__init__`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_report.py#L18), [`Run.msg`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_report.py#L21), [`Run.event`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_report.py#L24), [`Run.step`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_report.py#L27), [`Run.job`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_report.py#L40), [`Run.save`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_report.py#L52), [`_sim`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_report.py#L59), [`test_jobs_steps_and_truth`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_report.py#L67), [`test_heartbeat_dropouts`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_report.py#L101), [`test_window_filter`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_report.py#L114), [`test_gap_and_hints`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_report.py#L120), [`test_no_hints_from_a_sped_up_twin_or_few_samples`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_report.py#L137), [`test_cli_text_and_json`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_report.py#L150)

## `tests/test_robot_agent.py`

195 lines · 1 classes, 4 methods, 18 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_robot_agent.py) · agents: — · status: Test code

> Robot agent behaviour without a broker (publish is captured).


22 test functions and helpers: [`SlowDriver.__init__`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_robot_agent.py#L15), [`SlowDriver.execute`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_robot_agent.py#L21), [`SlowDriver.cancel`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_robot_agent.py#L29), [`SlowDriver.get_state`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_robot_agent.py#L32), [`make_agent`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_robot_agent.py#L36), [`statuses`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_robot_agent.py#L44), [`wait_for`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_robot_agent.py#L48), [`task`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_robot_agent.py#L57), [`test_executes_once_and_resends_result_on_duplicate`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_robot_agent.py#L64), [`test_rejects_second_task_while_busy`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_robot_agent.py#L77), [`test_rejects_stale_task`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_robot_agent.py#L86), [`test_rejects_unsupported_action`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_robot_agent.py#L93), [`test_interlock_blocks_when_sibling_busy_or_unknown`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_robot_agent.py#L99), [`test_cancel_while_running`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_robot_agent.py#L111), [`test_cancel_before_task_arrives_blocks_late_task`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_robot_agent.py#L121), [`test_new_attempt_runs_after_old_attempt_cancelled`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_robot_agent.py#L130), [`test_driver_exception_reported_as_failed`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_robot_agent.py#L140), [`test_idle_heartbeat_published_before_result`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_robot_agent.py#L146), [`test_interlock_blocks_when_sibling_arm_not_in_travel_pose`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_robot_agent.py#L157), [`test_heartbeat_carries_travel_pose`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_robot_agent.py#L168), [`test_base_requires_positive_travel_pose_from_mounted_arm`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_robot_agent.py#L178), [`test_require_travel_pose_must_be_interlocked`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_robot_agent.py#L193)

## `tests/test_scenarios.py`

115 lines · 1 classes, 1 methods, 8 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_scenarios.py) · agents: — · status: Test code

> The scenario runner's offline parts (simulation/tools/scenarios.py): scenario files, expectations and the twin's ground-truth invariants. The scenarios themselves run against the Docker stack (docker compose run --rm scenarios).


9 test functions and helpers: [`test_every_shipped_scenario_loads`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_scenarios.py#L15), [`test_bad_scenarios_are_refused`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_scenarios.py#L24), [`test_expectations`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_scenarios.py#L41), [`_ev`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_scenarios.py#L50), [`test_invariants_see_misroutes_and_unchecked_passes`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_scenarios.py#L54), [`test_refuses_real_mode`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_scenarios.py#L74), [`test_quiet_windows`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_scenarios.py#L80), [`_Msg.__init__`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_scenarios.py#L96), [`test_teardown_does_not_cancel_a_task_that_already_finished`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_scenarios.py#L102)

## `tests/test_scheduler.py`

407 lines · 0 classes, 0 methods, 35 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_scheduler.py) · agents: — · status: Test code

> Scheduler behaviour, including a regression test for every bug found in the review of the original code. No broker needed.


35 test functions and helpers: [`make`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_scheduler.py#L14), [`last`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_scheduler.py#L19), [`ack`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_scheduler.py#L23), [`run_to_qc`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_scheduler.py#L32), [`test_full_task_both_branches`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_scheduler.py#L39), [`test_dispatch_goes_to_right_subsystems`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_scheduler.py#L55), [`test_bug_duplicate_done_does_not_double_dispatch`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_scheduler.py#L67), [`test_bug_ack_from_wrong_robot_ignored`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_scheduler.py#L75), [`test_bug_missing_qc_result_is_not_a_pass`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_scheduler.py#L84), [`test_bug_qc_string_false_is_not_a_pass`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_scheduler.py#L97), [`test_bug_pick_failure_does_not_leave_task_in_limbo`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_scheduler.py#L105), [`test_bug_qc_station_failure_flags_carrier_and_station`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_scheduler.py#L120), [`test_bug_unknown_location_rejected_before_dispatch`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_scheduler.py#L133), [`test_bug_qc_zone_without_station_rejected`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_scheduler.py#L140), [`test_bug_malformed_instruction_raises_cleanly`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_scheduler.py#L148), [`test_bug_malformed_status_ignored`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_scheduler.py#L155), [`test_bug_running_state_is_not_a_failure`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_scheduler.py#L162), [`test_bug_finished_tasks_are_pruned`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_scheduler.py#L171), [`test_no_accept_times_out_and_retries`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_scheduler.py#L185), [`test_action_timeout_cancels_then_escalates`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_scheduler.py#L197), [`test_late_done_from_timed_out_attempt_ignored`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_scheduler.py#L213), [`test_navigate_failure_before_pick_reassigns_to_other_robot`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_scheduler.py#L225), [`test_navigate_failure_with_product_on_board_fails_task`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_scheduler.py#L237), [`test_offline_robot_not_allocated`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_scheduler.py#L251), [`test_stale_heartbeat_low_battery_and_estop_not_allocated`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_scheduler.py#L259), [`test_maintenance_robot_skipped`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_scheduler.py#L274), [`test_cancel_task_before_pick_frees_robot_on_confirmation`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_scheduler.py#L282), [`test_cancel_task_with_product_on_board_flags_robot`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_scheduler.py#L294), [`test_reset_refused_while_robot_in_use`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_scheduler.py#L305), [`test_bad_commands_rejected`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_scheduler.py#L313), [`test_restart_restores_state_and_finishes_task`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_scheduler.py#L319), [`test_restart_gives_grace_before_timing_out`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_scheduler.py#L339), [`test_concurrent_submissions_never_double_claim`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_scheduler.py#L354), [`test_queued_event_announced_once`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_scheduler.py#L380), [`test_reassignment_never_reuses_a_dispatch_identity`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_scheduler.py#L390)

## `tests/test_stations.py`

94 lines · 0 classes, 0 methods, 5 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_stations.py) · agents: — · status: Test code

> stations.json logic and tools/amr_stations.py (against the ONIX simulator for live commands).


5 test functions and helpers: [`test_stations_from_map_and_refresh_follows_links`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_stations.py#L20), [`test_location_pose_tolerances_and_location_at`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_stations.py#L35), [`run_tool`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_stations.py#L51), [`test_tool_pull_assign_set_teach_where_check`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_stations.py#L56), [`test_repository_stations_file_matches_the_robot_map`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_stations.py#L90)

## `tests/test_tools.py`

88 lines · 0 classes, 0 methods, 8 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_tools.py) · agents: — · status: Test code

> Capture-analysis tools.


8 test functions and helpers: [`entry`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_tools.py#L13), [`har`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_tools.py#L22), [`test_har_summary_finds_commands_status_and_rosbridge`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_tools.py#L43), [`test_har_summary_redacts_secrets`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_tools.py#L52), [`test_redact_text_forms_and_bearer`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_tools.py#L58), [`test_har_summary_cli`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_tools.py#L63), [`test_api_watch_flatten_and_diff`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_tools.py#L73), [`test_offline_demo_runs_without_broker`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_tools.py#L80)

## `tests/test_twin.py`

116 lines · 0 classes, 0 methods, 7 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_twin.py) · agents: — · status: Test code

> Digital twin (simulation/twin): the plant model, the Opta state machine and the Dobot emulator, driven by the REAL dobot driver. No broker needed.


7 test functions and helpers: [`twin`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_twin.py#L17), [`_teleport`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_twin.py#L45), [`_arm`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_twin.py#L51), [`_run`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_twin.py#L57), [`test_full_part_cycle_routes_by_true_quality`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_twin.py#L61), [`test_arm_refuses_when_base_is_elsewhere_and_on_injected_grasp_failure`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_twin.py#L87), [`test_opta_faults_without_camera_result`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_twin.py#L100)

## `tests/test_twin_feedback.py`

140 lines · 0 classes, 0 methods, 6 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_twin_feedback.py) · agents: — · status: Test code

> The twin's Nova 2 real-time feedback port (simulation/twin/feedback.py): packet layout per the Dobot TCP/IP guide V4.6.0 ch. 3, the 8 ms stream, and joints/mode that follow the emulated projects run by the REAL dobot driver.


6 test functions and helpers: [`test_layout_matches_the_guide_offsets`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_twin_feedback.py#L19), [`test_roundtrip_and_rejects_garbage`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_twin_feedback.py#L33), [`test_status_bytes_follow_the_mode`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_twin_feedback.py#L47), [`_read_packets`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_twin_feedback.py#L55), [`test_server_streams_every_8_ms_to_several_readers`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_twin_feedback.py#L69), [`test_feedback_follows_a_project_run_by_the_real_driver`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_twin_feedback.py#L90)

## `tests/test_twin_noise.py`

159 lines · 0 classes, 0 methods, 12 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_twin_noise.py) · agents: — · status: Test code

> Seeded sim-to-real disturbances of the digital twin (simulation/twin/noise.py, onix.py): off by default and exactly reproducible when on. The AMR part runs the REAL ONIX driver against the twin's ONIX, so the verified-arrival check sees the disturbance as it would see a real robot's positioning error.


12 test functions and helpers: [`test_default_noise_is_off_and_draws_nothing`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_twin_noise.py#L19), [`test_same_seed_same_disturbances_per_subsystem`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_twin_noise.py#L29), [`test_factors_are_clipped_and_knobs_validated`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_twin_noise.py#L46), [`test_configure_in_place_reaches_every_holder`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_twin_noise.py#L57), [`stations_file`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_twin_noise.py#L68), [`_sim`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_twin_noise.py#L77), [`_nav`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_twin_noise.py#L83), [`test_twin_onix_without_noise_arrives_exactly`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_twin_noise.py#L90), [`test_small_arrival_noise_is_seen_but_within_tolerance`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_twin_noise.py#L100), [`test_large_arrival_noise_fails_verified_arrival`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_twin_noise.py#L112), [`test_speed_jitter_survives_a_plant_speed_change`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_twin_noise.py#L122), [`test_world_grasp_failure_and_camera_latency`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_twin_noise.py#L135)

## `tests/test_twin_persist.py`

288 lines · 0 classes, 0 methods, 15 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_twin_persist.py) · agents: — · status: Test code

> What the digital twin keeps across its own restart (simulation/twin/persist.py): counters, bins, stock, AMR/arm pose and numbering; in-flight parts are counted lost, never resurrected; a bad file is set aside, never half-applied.


15 test functions and helpers: [`_world`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_twin_persist.py#L22), [`worlds`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_twin_persist.py#L34), [`_deliver`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_twin_persist.py#L45), [`test_roundtrip_keeps_counters_pose_and_numbering`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_twin_persist.py#L62), [`test_parts_in_flight_are_counted_lost_not_resurrected`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_twin_persist.py#L102), [`test_unusable_file_is_set_aside_and_nothing_applied`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_twin_persist.py#L137), [`test_missing_file_is_a_fresh_start`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_twin_persist.py#L154), [`test_layout_changes_are_tolerated`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_twin_persist.py#L161), [`test_saves_only_when_changed_and_not_too_often`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_twin_persist.py#L176), [`test_a_stale_temp_file_never_wins`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_twin_persist.py#L193), [`_free_ports`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_twin_persist.py#L206), [`_start_engine`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_twin_persist.py#L216), [`_latest_state`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_twin_persist.py#L235), [`_control`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_twin_persist.py#L252), [`test_engine_saves_on_sigterm_and_restores_on_start`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_twin_persist.py#L263)

## `tests/test_validation.py`

48 lines · 0 classes, 0 methods, 6 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_validation.py) · agents: — · status: Test code


6 test functions and helpers: [`test_valid_instruction_cleaned`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_validation.py#L8), [`test_invalid_fields`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_validation.py#L22), [`test_missing_keys`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_validation.py#L27), [`test_qc_zone_must_have_station`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_validation.py#L34), [`test_site_requires_locations`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_validation.py#L40), [`test_system_prompt_lists_exactly_site_locations`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/test_validation.py#L45)

## `tools/__init__.py`

1 lines · 0 classes, 0 methods, 0 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/__init__.py) · agents: [AG16](../../03_Agent_Documentation/Individual_Agent_Manuals/AG16_Launcher_and_Operator_Tools.md) · status: Tool · implemented


*No functions or classes (module-level code only).*

## `tools/amr_stations.py`

238 lines · 0 classes, 0 methods, 15 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/amr_stations.py) · agents: [AG16](../../03_Agent_Documentation/Individual_Agent_Manuals/AG16_Launcher_and_Operator_Tools.md), [AG04](../../03_Agent_Documentation/Individual_Agent_Manuals/AG04_AMR_Subsystem_Agent.md) · status: Tool · implemented

> Maintain stations.json: the x, y, theta of every station on the AMR's map, and of every scheduler location (manufacturing_1, quality_station, ...).


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `agent_settings` | [36–42](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/amr_stations.py#L36-L42) | `(path)` |  |  |  |  |
| `api` | [45–52](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/amr_stations.py#L45-L52) | `(args)` |  |  | `drivers/onix.py:OnixAPI` |  |
| `load_or_new` | [55–56](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/amr_stations.py#L55-L56) | `(path)` |  |  | `stations.py:load`, `stations.py:empty` |  |
| `site_locations` | [59–64](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/amr_stations.py#L59-L64) | `()` |  |  |  |  |
| `fmt_pose` | [67–70](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/amr_stations.py#L67-L70) | `(e)` |  |  | `stations.py:has_pose` |  |
| `apply_tolerances` | [73–77](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/amr_stations.py#L73-L77) | `(entry, args)` |  |  |  |  |
| `cmd_pull` | [81–100](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/amr_stations.py#L81-L100) | `(args)` |  |  | `load_or_new`, `api`, `stations.py:refresh_from_map`, `site_locations`, `stations.py:save`, `cmd_list` |  |
| `cmd_list` | [103–121](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/amr_stations.py#L103-L121) | `(args)` |  |  | `load_or_new`, `fmt_pose`, `site_locations`, `stations.py:assigned_locations` |  |
| `cmd_assign` | [124–134](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/amr_stations.py#L124-L134) | `(args)` |  |  | `load_or_new`, `apply_tolerances`, `stations.py:save`, `fmt_pose` |  |
| `cmd_teach` | [137–151](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/amr_stations.py#L137-L151) | `(args)` |  |  | `api`, `load_or_new`, `apply_tolerances`, `stations.py:save`, `fmt_pose` |  |
| `cmd_set` | [154–161](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/amr_stations.py#L154-L161) | `(args)` |  |  | `load_or_new`, `apply_tolerances`, `stations.py:save`, `fmt_pose` |  |
| `cmd_unassign` | [164–170](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/amr_stations.py#L164-L170) | `(args)` |  |  | `load_or_new`, `stations.py:save` |  |
| `cmd_where` | [173–183](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/amr_stations.py#L173-L183) | `(args)` |  |  | `api`, `load_or_new`, `stations.py:location_at`, `stations.py:assigned_locations`, `stations.py:location_pose`, `stations.py:pose_error` |  |
| `cmd_check` | [186–199](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/amr_stations.py#L186-L199) | `(args)` |  |  | `load_or_new`, `site_locations`, `stations.py:assigned_locations`, `fmt_pose` |  |
| `main` | [202–234](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/amr_stations.py#L202-L234) | `()` |  |  | `agent_settings` |  |

## `tools/api_watch.py`

95 lines · 0 classes, 0 methods, 3 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/api_watch.py) · agents: [AG16](../../03_Agent_Documentation/Individual_Agent_Manuals/AG16_Launcher_and_Operator_Tools.md), [AG09](../../03_Agent_Documentation/Individual_Agent_Manuals/AG09_AMR_Agent_App.md) · status: Tool · implemented

> Poll ONE read-only status URL of the robot and print only the fields that change. Run it while you drive the robot from its own web dashboard: the fields that flip when the robot starts moving, arrives, gets e-stopped or charges are exactly the ones the http_amr driver config needs.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `flatten` | [26–36](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/api_watch.py#L26-L36) | `(obj: Any, prefix: str='')` | `Dict[str, Any]` |  |  |  |
| `diff` | [39–42](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/api_watch.py#L39-L42) | `(old: Dict[str, Any], new: Dict[str, Any])` |  |  |  |  |
| `main` | [45–88](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/api_watch.py#L45-L88) | `()` |  |  | `flatten`, `diff` |  |

## `tools/conveyor_sim.py`

131 lines · 0 classes, 0 methods, 2 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/conveyor_sim.py) · agents: [AG16](../../03_Agent_Documentation/Individual_Agent_Manuals/AG16_Launcher_and_Operator_Tools.md), [AG06](../../03_Agent_Documentation/Individual_Agent_Manuals/AG06_QC_Conveyor_Agent.md) · status: Tool · implemented

> Simulated conveyor agent (Arduino Opta + camera) for TEST mode. Publishes results in exactly the Opta's format on the conveyor topic, so the real conveyor_inspection driver (agents/qc_01_conveyor.json) can be tested end to end without the belt:


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `opta_payload` | [44–52](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/conveyor_sim.py#L44-L52) | `(cycle: int, ok: bool, valid: bool=True, raw: str='')` | `dict` | The JSON the Opta publishes (see publishResult() in the conveyor_agent sketch). |  |  |
| `main` | [55–127](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/conveyor_sim.py#L55-L127) | `()` |  |  | `config.py:topic`, `config.py:describe_mode`, `mqtt_common.py:make_client`, `opta_payload`, `mqtt_common.py:connected_ok`, `mqtt_common.py:start`, `mqtt_common.py:guarded`, `mqtt_common.py:stop` | `publish result_topic`<br>`subscribe request_topic` |

## `tools/dobot_console.py`

64 lines · 0 classes, 0 methods, 1 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/dobot_console.py) · agents: [AG16](../../03_Agent_Documentation/Individual_Agent_Manuals/AG16_Launcher_and_Operator_Tools.md), [AG05](../../03_Agent_Documentation/Individual_Agent_Manuals/AG05_Arm_Subsystem_Agent.md) · status: Tool · implemented

> Type Dobot TCP/IP commands by hand and see the raw replies -- the quickest way to confirm the controller IP, firmware generation and TCP mode before using the agent.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `main` | [26–60](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/dobot_console.py#L26-L60) | `()` |  |  | `drivers/dobot.py:DobotDashboard` |  |

## `tools/fleetctl.py`

176 lines · 0 classes, 0 methods, 1 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/fleetctl.py) · agents: [AG16](../../03_Agent_Documentation/Individual_Agent_Manuals/AG16_Launcher_and_Operator_Tools.md) · status: Tool · implemented

> Command-line operator console for the scheduler.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `main` | [41–172](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/fleetctl.py#L41-L172) | `()` |  |  | `mqtt_common.py:make_client`, `config.py:topic`, `mqtt_common.py:parse_json`, `mqtt_common.py:start`, `mqtt_common.py:stop`, `config.py:describe_mode` | `publish topic`<br>`subscribe [(config.topic(config.EVENT_TOPIC), 1), (config.topic(con...` |

## `tools/har_summary.py`

204 lines · 0 classes, 0 methods, 8 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/har_summary.py) · agents: [AG16](../../03_Agent_Documentation/Individual_Agent_Manuals/AG16_Launcher_and_Operator_Tools.md), [AG09](../../03_Agent_Documentation/Individual_Agent_Manuals/AG09_AMR_Agent_App.md) · status: Tool · implemented

> Turn a browser network capture (HAR file) of the robot's web dashboard into a readable, REDACTED summary of its API: which requests the page sends when you click "go to point", which endpoint it polls for status, and whether it uses WebSockets (and whether those look like ROS rosbridge).


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `redact` | [35–40](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/har_summary.py#L35-L40) | `(obj: Any)` | `Any` |  |  |  |
| `redact_text` | [43–55](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/har_summary.py#L43-L55) | `(text: str)` | `str` | Redact a body that may be JSON, form-encoded or plain text. | `redact` |  |
| `short` | [58–59](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/har_summary.py#L58-L59) | `(text: str, limit: int=MAX_BODY)` | `str` |  |  |  |
| `body_of` | [62–72](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/har_summary.py#L62-L72) | `(entry: Dict[str, Any], side: str)` | `str` |  |  |  |
| `path_query` | [75–78](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/har_summary.py#L75-L78) | `(url: str)` |  |  |  |  |
| `is_static` | [81–85](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/har_summary.py#L81-L85) | `(entry: Dict[str, Any])` | `bool` |  | `path_query` |  |
| `summarize` | [88–183](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/har_summary.py#L88-L183) | `(har: Dict[str, Any], host: str=None)` | `str` |  | `path_query`, `is_static`, `redact_text`, `body_of`, `short` |  |
| `main` | [186–200](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/har_summary.py#L186-L200) | `()` |  |  | `summarize` |  |

## `tools/mir_missions.py`

64 lines · 0 classes, 0 methods, 1 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/mir_missions.py) · agents: [AG16](../../03_Agent_Documentation/Individual_Agent_Manuals/AG16_Launcher_and_Operator_Tools.md) · status: Implemented · not used on site

> List the missions on a MiR robot with their GUIDs, to fill in the "locations" section of an agents/*_amr.json config.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `main` | [28–60](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/mir_missions.py#L28-L60) | `()` |  |  | `drivers/__init__.py:_resolve_env`, `drivers/mir.py:MiRDriver` |  |

## `tools/onix_simulator.py`

275 lines · 1 classes, 11 methods, 1 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/onix_simulator.py) · agents: [AG16](../../03_Agent_Documentation/Individual_Agent_Manuals/AG16_Launcher_and_Operator_Tools.md), [AG04](../../03_Agent_Documentation/Individual_Agent_Manuals/AG04_AMR_Subsystem_Agent.md), [AG12](../../03_Agent_Documentation/Individual_Agent_Manuals/AG12_Digital_Twin_Engine.md) · status: Tool · implemented

> A stand-in for the ONIX robot that speaks the same API as the real one (HTTP :3000 /map/live, WS :4000/nav, WS :7000/status). The simulated robot drives to free-nav goals and reports its pose, speeds, battery, e-stop and localization like the real robot does.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| **class `OnixSimulator`** | [35–242](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/onix_simulator.py#L35-L242) |  |  |  |  |  |
| `OnixSimulator.__init__` | [36–68](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/onix_simulator.py#L36-L68) | `(map_body: Optional[Dict[str, Any]]=None, ports=(0, 0, 0), speed: float=0.5, turn_speed...)` |  |  | `OnixSimulator._http_handler` |  |
| `OnixSimulator.ports` `@property` | [72–74](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/onix_simulator.py#L72-L74) | `()` | `Dict[str, int]` |  |  |  |
| `OnixSimulator.close` | [76–90](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/onix_simulator.py#L76-L90) | `()` |  |  |  |  |
| `OnixSimulator._physics` | [93–120](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/onix_simulator.py#L93-L120) | `()` |  |  |  |  |
| `OnixSimulator.status` | [122–127](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/onix_simulator.py#L122-L127) | `()` | `Dict[str, Any]` |  |  |  |
| `OnixSimulator.set_goal` | [129–132](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/onix_simulator.py#L129-L132) | `(x, y, theta)` |  |  |  |  |
| `OnixSimulator._http_handler` | [135–157](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/onix_simulator.py#L135-L157) | `()` |  |  |  |  |
| `OnixSimulator._run_ws` | [159–174](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/onix_simulator.py#L159-L174) | `(control_port, status_port)` |  |  | `main` |  |
| `OnixSimulator._decode` | [176–183](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/onix_simulator.py#L176-L183) | `(raw)` | `Optional[Dict[str, Any]]` |  |  |  |
| `OnixSimulator._control_handler` | [185–213](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/onix_simulator.py#L185-L213) | `(ws)` |  |  | `OnixSimulator._decode`, `OnixSimulator.set_goal` |  |
| `OnixSimulator._status_handler` | [215–242](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/onix_simulator.py#L215-L242) | `(ws)` |  |  | `OnixSimulator._decode`, `OnixSimulator.status` |  |
| `main` | [245–271](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/onix_simulator.py#L245-L271) | `()` |  |  | `stations.py:load`, `OnixSimulator` |  |

## `tools/run_sim_fleet.py`

104 lines · 0 classes, 0 methods, 1 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/run_sim_fleet.py) · agents: [AG16](../../03_Agent_Documentation/Individual_Agent_Manuals/AG16_Launcher_and_Operator_Tools.md) · status: Tool · implemented

> Start a simulated agent for every subsystem in robots_metadata.json, in one process, so the whole pipeline (scheduler_service.py + reasoning agent + HMI) can be exercised with no hardware.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `main` | [35–100](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/run_sim_fleet.py#L35-L100) | `()` |  |  | `config.py:describe_mode`, `drivers/sim.py:SimDriver`, `robot_agent.py:RobotAgent` |  |

## `tools/scanner_bridge.py`

147 lines · 0 classes, 0 methods, 3 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/scanner_bridge.py) · agents: [AG16](../../03_Agent_Documentation/Individual_Agent_Manuals/AG16_Launcher_and_Operator_Tools.md), [AG06](../../03_Agent_Documentation/Individual_Agent_Manuals/AG06_QC_Conveyor_Agent.md) · status: Implemented · not used on site

> Runs on the vision / scanner PC. Connects the camera to the fleet over MQTT only: it answers inspection requests from the QC agent.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `inspect` | [44–50](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/scanner_bridge.py#L44-L50) | `(request: dict)` | `dict` | Put your camera code here. |  |  |
| `run_command` | [53–71](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/scanner_bridge.py#L53-L71) | `(command: str, request: dict, timeout: float)` | `dict` |  |  |  |
| `main` | [74–143](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/scanner_bridge.py#L74-L143) | `()` |  |  | `config.py:topic`, `config.py:describe_mode`, `mqtt_common.py:make_client`, `run_command`, `inspect`, `mqtt_common.py:connected_ok`, `mqtt_common.py:start`, `mqtt_common.py:guarded` (+1) | `publish hb_t`<br>`publish res_t`<br>`subscribe req_t` |

## `validation.py`

158 lines · 2 classes, 6 methods, 1 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/validation.py) · agents: [AG01](../../03_Agent_Documentation/Individual_Agent_Manuals/AG01_Reasoning_Agent.md), [AG02](../../03_Agent_Documentation/Individual_Agent_Manuals/AG02_Task_Scheduler.md) · status: Implemented · unit-tested

> Site configuration loading and instruction validation, shared by the scheduler and the reasoning agent so they can never disagree about which locations exist.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| **class `InstructionError`** | [25–26](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/validation.py#L25-L26) | bases: ValueError |  | The instruction is malformed or refers to something that doesn't exist. |  |  |
| **class `SiteConfig`** `@dataclass` | [30–96](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/validation.py#L30-L96) |  |  |  |  |  |
| `SiteConfig.load` `@classmethod` | [41–44](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/validation.py#L41-L44) | `(path: str)` | `'SiteConfig'` |  | `SiteConfig.from_dict` |  |
| `SiteConfig.from_dict` `@classmethod` | [47–71](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/validation.py#L47-L71) | `(data: Dict[str, Any])` | `'SiteConfig'` |  |  |  |
| `SiteConfig.timeout_for` | [73–74](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/validation.py#L73-L74) | `(action: str)` | `float` |  |  |  |
| `SiteConfig.retries_for` | [76–77](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/validation.py#L76-L77) | `(action: str)` | `int` |  |  |  |
| `SiteConfig.conveyor_for` | [79–87](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/validation.py#L79-L87) | `(location: str)` | `Optional[Dict[str, Any]]` | The conveyor settings of a QC location, or None when the part is inspected while the robot holds it. |  |  |
| `SiteConfig.job_locations` | [89–96](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/validation.py#L89-L96) | `(instruction: Dict[str, Any])` | `List[str]` | Every location the carrier robot may drive to for this job. | `SiteConfig.conveyor_for` |  |
| `validate_instruction` | [99–158](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/validation.py#L99-L158) | `(instruction: Any, site: SiteConfig, inspection_zones: Optional[Iterable[str]]=None, re...)` | `Dict[str, Any]` | Returns a cleaned copy of the instruction or raises InstructionError. | `InstructionError` |  |
