# AG03 — Robot Agent framework (`robot_agent.py` + driver layer)

| Item | Value |
|---|---|
| Kind | Subsystem agent runtime: one process per robot **subsystem** (AMR base, arm, QC station) |
| Repository · files | Task-Scheduler-Agent · [`robot_agent.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_agent.py) (387 lines) · [`drivers/__init__.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/__init__.py) · [`drivers/base.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/base.py) · [`drivers/sim.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/sim.py) · [`mqtt_common.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/mqtt_common.py) · `agents/*.json` |
| Instances | [AG04 AMR](AG04_AMR_Subsystem_Agent.md) (`onix`), [AG05 arm](AG05_Arm_Subsystem_Agent.md) (`dobot`), [AG06 QC conveyor](AG06_QC_Conveyor_Agent.md) (`conveyor_inspection`, plus the `mqtt_inspection` and `sim` variants) |
| Runs on | the robot PC (AMR and arm agents, which need the robot network), the central server (QC agent), Docker services `agent-amr`, `agent-arm`, `agent-qc` (simulation) |
| Talks to | [AG02 Task Scheduler](AG02_Task_Scheduler.md) and the [Central Reasoning Agent](AG08_Central_Reasoning_Agent.md) (same contract) · sibling subsystems of the same robot · its device through a driver |
| Status | `IMPLEMENTED` `TESTED-SIM`. Covered by unit tests (`tests/test_robot_agent.py`), integration over a broker, and the Docker twin. The drivers for the real devices still need hardware validation (see AG04–AG06). |

## A. Overview

**Purpose.** This module connects one robot subsystem to the MQTT task contract. It hides the vendor API behind a `Driver` with one method per concern: `execute`, `cancel`, `get_state` and `close`. Adding a vendor means adding a driver and a JSON config, not changing the scheduler (decision D3).

**Responsibilities** (docstring, [L1–35](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_agent.py#L1-L35)):

1. Run the hardware action in a worker thread, so MQTT stays alive and a cancel is handled while the robot moves.
2. Execute a task delivered twice (normal with QoS 1) only once, and re-send the stored result.
3. Refuse a stale task, one that arrives after its accept deadline (`expires_at` plus the clock-skew tolerance).
4. Refuse a task while a sibling subsystem of the same robot is busy, offline or not in its travel pose. Two options tighten this:
   - `require_travel_pose`: the base drives only when the arm reports its tucked-in pose.
   - `require_base_at_zone`: the arm works only when the base reports it is at the task's location.
   
   The docstring states that this is a **software** interlock only.
5. Publish a retained heartbeat every `heartbeat_s` (5 s), with a last will `{"online": false}`.
6. Publish terminal statuses (`done`, `failed`, `cancelled`) as retained, so a restarted scheduler still sees them.

**Internal architecture**

```mermaid
flowchart LR
    classDef impl fill:#e6f4ea,stroke:#1e7b34,color:#0b3d1a
    classDef hw fill:#e3eefc,stroke:#1c4fa0,stroke-width:2px,color:#0d2a5c
    classDef store fill:#fffbe6,stroke:#8a7a00,color:#3d3600
    CFG[("agents/&lt;id&gt;_&lt;sub&gt;.json<br/>${ENV} secrets resolved")]:::store --> F["create_driver<br/>(drivers/__init__.py)"]:::impl
    F --> D["Driver subclass<br/>onix · dobot · conveyor_inspection ·<br/>mqtt_inspection · sim · http_amr · mir · ur"]:::impl
    MQ["MQTT thread<br/>_on_message"]:::impl -->|"task"| HT["_handle_task<br/>dedupe · stale · busy · interlock"]:::impl
    MQ -->|"cancel"| HC["_handle_cancel"]:::impl
    MQ -->|"sibling state"| SIB[("_siblings")]:::store
    SIB --> HT
    HT -->|"worker thread"| RUN["_run → driver.execute(task, cancel)"]:::impl
    HC -->|"cancel event + driver.cancel()"| RUN
    RUN --> D
    D --> DEV["Device API<br/>(ONIX / Dobot / Opta via MQTT)"]:::hw
    LOOP["run_forever<br/>every heartbeat_s"]:::impl -->|"driver.get_state()"| HB["_publish_heartbeat<br/>(retained)"]:::impl
    RUN --> RES[("_results cache<br/>500 entries")]:::store
```

*Figure: The robot agent process.*

**Driver contract** ([`drivers/base.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/base.py)):

| Element | Meaning |
|---|---|
| [`Driver.execute(subtask, cancel)`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/base.py#L56) | Blocking call. Returns `done(result)`, `failed(error)` or `cancelled()` ([L24–38](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/base.py#L24-L38)). It must stop early when `cancel` is set. |
| [`Driver.cancel()`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/base.py#L59) | Stops the hardware motion; called from the MQTT thread. |
| [`Driver.get_state()`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/base.py#L64) | Builds a dict with [`robot_state`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/base.py#L42) (`ready`, `estop`, `battery`, `detail`, and optional `travel_pose`, `at_location`, `at_locations`, `locations`, `pose`). |
| [`Driver.close()`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/base.py#L67) | Releases connections at shutdown. |
| `actions` | Tuple of supported actions (`navigate`, `pick`, `place`, `quality_check`). Other actions are refused. |

Driver types in [`DRIVER_TYPES`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/__init__.py#L15): `sim`, `onix`, `dobot`, `mqtt_inspection`, `conveyor_inspection`, `http_amr`, `mir`, `ur`. The `http_amr`, `mir` and `ur` drivers serve other vendors and are not used on this site. `"${VAR}"` strings in a config are replaced from the environment by [`_resolve_env`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/__init__.py#L18), so credentials stay in `.env`.

## B. Source mapping

| Function | Purpose | Inputs → output | Internal processing | Peers |
|---|---|---|---|---|
| [`RobotAgent.__init__`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_agent.py#L71) | Build the agent | robot id, subsystem, driver, heartbeat period, interlock options | Checks that `require_travel_pose` and `require_base_at_zone` name siblings listed in `interlock_with`. Sets up the topics, a persistent session (`clean_session=False`) and the last will. | broker |
| [`_on_connect`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_agent.py#L113) | Subscriptions | — | Subscribes to its own `task` topic, and to `robots/<id>/+/state` when it has interlocks. Sends a heartbeat at once. | — |
| [`_on_message`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_agent.py#L124) | Routing | MQTT message | Sends `type=cancel` to `_handle_cancel` and other tasks to `_handle_task`. Stores sibling heartbeats. | — |
| [`_publish_heartbeat`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_agent.py#L146) | Liveness and health | `refresh` | Calls `driver.get_state()`; an exception becomes `ready:false` instead of killing the loop. Publishes `{online, ready, estop, battery, detail, busy, current, ts}` plus the driver extras. A base that is driving reports `at_location: null`. | scheduler, siblings |
| [`_interlock_problem`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_agent.py#L170) | Software interlock | task → reason or `None` | For each sibling, checks that it has a state, is online, is not busy and is in its travel pose, and, for the arm, that the base is at the task's zone. | sibling agents |
| [`_handle_task`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_agent.py#L197) | Admission | task message | A duplicate re-sends the stored result, and a duplicate while running re-sends `accepted`. The task is refused when the agent is busy, the action is unsupported, the task is stale or an interlock fails. Otherwise it starts the worker, publishes `busy` *before* `accepted`, then publishes `accepted`. | scheduler |
| [`_run`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_agent.py#L239) | Execution | task | Calls `driver.execute`, catches exceptions (`driver exception: …`) and validates the outcome. It stores the result, refreshes the heartbeat **before** publishing the retained terminal status, so siblings see the base location before the next step. | scheduler |
| [`_handle_cancel`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_agent.py#L260) | Cancel | `{subtask_id, attempt, reason}` | If the step is running: sets the cancel event and calls `driver.cancel()`. If not started yet: stores a `cancelled` result. | driver |
| [`run_forever`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_agent.py#L289) / [`shutdown`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_agent.py#L300) | Lifecycle | — | Sends a heartbeat every `heartbeat_s`. SIGTERM or Ctrl+C cancels the running step, waits up to 10 s, publishes a retained `{"online": false, "detail": "agent stopped"}` and closes the driver. | — |
| [`main`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_agent.py#L325) | CLI | `--config`, `--robot-id`, `--subsystem`, `--check`, `--run ACTION ZONE`, `--allow-sim` | `--check` prints `driver.get_state()` and, for the Dobot driver, the result channel; no MQTT. `--run` executes one action on the hardware with no MQTT (**the robot moves**). A `sim` driver in REAL mode is refused unless it is a deliberate stand-in. | — |

**Complete function tables (generated)**

<!-- BEGIN GENERATED: functions TSA:robot_agent.py,TSA:drivers/__init__.py,TSA:drivers/base.py,TSA:drivers/sim.py,TSA:mqtt_common.py,TSA:config.py,TSA:modes.py -->
#### `robot_agent.py`

387 lines · 1 classes, 13 methods, 2 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_agent.py) · agents: [AG03](AG03_Robot_Agent_Framework.md), [AG04](AG04_AMR_Subsystem_Agent.md), [AG05](AG05_Arm_Subsystem_Agent.md), [AG06](AG06_QC_Conveyor_Agent.md) · status: Implemented · tested in simulation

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

#### `drivers/__init__.py`

61 lines · 0 classes, 0 methods, 2 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/__init__.py) · agents: [AG03](AG03_Robot_Agent_Framework.md) · status: Implemented · tested in simulation

> Hardware drivers for robot_agent.py. Pick one per subsystem in the agent's config file with "type". Add a new vendor by subclassing drivers.base.Driver and registering it in DRIVERS below.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `_resolve_env` | [18–31](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/__init__.py#L18-L31) | `(value: Any)` | `Any` | Replace "${VAR}" strings with environment values, recursively, so secrets stay in .env / systemd EnvironmentFile instead of JSON configs. |  |  |
| `create_driver` | [34–61](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/__init__.py#L34-L61) | `(cfg: Dict[str, Any])` | `Driver` |  | `_resolve_env`, `drivers/sim.py:SimDriver`, `drivers/mir.py:MiRDriver`, `drivers/ur.py:URDriver`, `drivers/dobot.py:DobotDriver`, `drivers/onix.py:OnixDriver`, `drivers/http_amr.py:HttpAmrDriver`, `drivers/mqtt_inspection.py:MqttInspectionDriver` (+1) |  |

#### `drivers/base.py`

68 lines · 1 classes, 5 methods, 4 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/base.py) · agents: [AG03](AG03_Robot_Agent_Framework.md) · status: Implemented · tested in simulation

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

#### `drivers/sim.py`

68 lines · 1 classes, 3 methods, 0 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/sim.py) · agents: [AG03](AG03_Robot_Agent_Framework.md) · status: Implemented · tested in simulation

> Simulated hardware. Use it to validate the whole MQTT loop (scheduler, agents, HMI) before touching a real robot, and in automated tests.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| **class `SimDriver`** | [28–68](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/sim.py#L28-L68) | bases: Driver |  |  |  |  |
| `SimDriver.__init__` | [29–41](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/sim.py#L29-L41) | `(cfg: Dict[str, Any])` |  |  |  |  |
| `SimDriver.execute` | [43–59](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/sim.py#L43-L59) | `(subtask: Dict[str, Any], cancel: threading.Event)` | `Dict[str, Any]` |  | `drivers/base.py:failed`, `drivers/base.py:cancelled`, `drivers/base.py:done` |  |
| `SimDriver.get_state` | [61–68](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/sim.py#L61-L68) | `()` | `Dict[str, Any]` |  | `drivers/base.py:robot_state` |  |

#### `mqtt_common.py`

117 lines · 0 classes, 0 methods, 10 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/mqtt_common.py) · agents: [AG01](AG01_Reasoning_Agent.md), [AG02](AG02_Task_Scheduler.md), [AG03](AG03_Robot_Agent_Framework.md) · status: Implemented · tested in simulation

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

#### `config.py`

110 lines · 0 classes, 0 methods, 3 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/config.py) · agents: [AG01](AG01_Reasoning_Agent.md), [AG02](AG02_Task_Scheduler.md), [AG03](AG03_Robot_Agent_Framework.md) · status: Implemented · tested in simulation

> Deployment settings, read from environment variables (or a local .env file).


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `_bool` | [28–32](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/config.py#L28-L32) | `(name: str, default: bool)` | `bool` |  |  |  |
| `topic` | [55–57](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/config.py#L55-L57) | `(name: str)` | `str` | Full MQTT topic for a base name, inside this run mode's namespace. |  |  |
| `describe_mode` | [60–64](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/config.py#L60-L64) | `()` | `str` |  |  |  |

#### `modes.py`

22 lines · 0 classes, 0 methods, 1 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/modes.py) · agents: [AG01](AG01_Reasoning_Agent.md), [AG02](AG02_Task_Scheduler.md), [AG03](AG03_Robot_Agent_Framework.md) · status: Implemented · unit-tested

> Lets every program take --test / --real on its command line. Import and call apply_cli_mode() BEFORE importing config, because config reads RUN_MODE when it is first imported.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `apply_cli_mode` | [17–22](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/modes.py#L17-L22) | `(argv: Optional[List[str]]=None)` | `None` |  |  |  |
<!-- END GENERATED -->

## C. Execution workflow

1. **Initialisation.**
   - `modes.apply_cli_mode()` handles `--test` / `--real`.
   - The agent config is loaded and `${VAR}` values are resolved.
   - `create_driver` builds the driver and the agent connects with its last will set.
2. **Configuration keys.** Values are taken from `agents/*.json`.

   | Key | Meaning |
   |---|---|
   | `robot_id`, `subsystem` | Identity (`--robot-id` and `--subsystem` override them) |
   | `heartbeat_s` | Heartbeat period (default 5 s) |
   | `interlock_with` | Sibling subsystems that must be idle |
   | `require_travel_pose` | Siblings that must report their travel pose |
   | `require_base_at_zone` | Base that must be at the task's location |
   | `clock_skew_tolerance_s` | Margin for the stale-task check (default 5 s) |
   | `allow_sim_in_real_mode` | Allows a deliberate simulated stand-in in REAL mode |
   | `driver{type, …}` | Driver type and its settings |
3. **Input.** A `task` or `cancel` message on `robots/<id>/<sub>/task`; sibling heartbeats.
4. **Decisions.** Admission rules, in this order:
   1. duplicate;
   2. busy;
   3. unsupported action;
   4. stale;
   5. interlock.
5. **Processing.** `driver.execute` runs in a worker thread with a cancel event.
6. **Communication.** The agent publishes `accepted` and later the retained terminal status, plus a retained heartbeat every 5 s. The scheduler also tolerates `running` and `progress` updates ([`PROGRESS_STATES`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L77)), but this agent never sends them.
7. **Output.** Results are driver-specific: `{"pass": bool}` for QC; navigation details for the AMR.
8. **Errors.**
   - A driver exception or an invalid outcome becomes `failed`.
   - A `get_state` error becomes `ready:false`.
   - A dead process triggers the broker's last will `{"online": false, "detail": "agent connection lost (last will)"}`.
9. **Shutdown.** The running step is cancelled, an offline heartbeat is published, the client disconnects and the driver closes.

```mermaid
stateDiagram-v2
    [*] --> Idle: connected, heartbeat busy=false
    Idle --> Refused: duplicate-done / busy / unsupported / stale / interlock
    Refused --> Idle: status failed (retained)
    Idle --> Running: accepted (heartbeat busy=true first)
    Running --> Idle: done (retained) after heartbeat refresh
    Running --> Idle: failed (retained), incl. driver exception
    Running --> Cancelling: cancel message / SIGTERM
    Cancelling --> Idle: cancelled (retained)
    Idle --> [*]: shutdown → heartbeat online=false
```

*Figure: Agent states as seen on the wire (internally: `_current` is set while running).*

## D. Communication

| Topic | Direction | QoS · retain | Payload |
|---|---|---|---|
| `robots/<id>/<sub>/task` | subscribe | 1 (persistent session) | `{"type":"task", subtask_id, attempt, action, zone, target, …, expires_at, not_before?}` or `{"type":"cancel", subtask_id, attempt, reason}` |
| `robots/<id>/<sub>/status` | publish | 1; terminal states retained | `{subtask_id, attempt, state: accepted\|done\|failed\|cancelled, result?, error?}` |
| `robots/<id>/<sub>/state` | publish | 1, retained; last will | `{online, ready, estop, battery, detail, busy, current, ts, travel_pose?, pose?, at_location?, at_locations?, locations?}` every `heartbeat_s` |
| `robots/<id>/+/state` | subscribe (with interlocks) | 1 | sibling heartbeats |

Topic helpers: [`task_topic`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/mqtt_common.py#L34), [`status_topic`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/mqtt_common.py#L38), [`state_topic`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/mqtt_common.py#L42) and [`parse_robot_topic`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/mqtt_common.py#L46). In TEST mode every topic starts with `sim/` and every client id ends in `-test` ([`config.py` L46–52](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/config.py#L46-L52)). TLS settings come from `MQTT_TLS` and the CA, cert and key paths ([L76–79](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/config.py#L76-L79)).

Failure handling on the wire:

- QoS 1 duplicates are de-duplicated on `(subtask_id, attempt)`; the last 500 results are cached ([`RESULT_CACHE`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_agent.py#L65)).
- A task delivered after `expires_at + clock_skew_tolerance_s` is refused as stale, with a hint about NTP.
- The heartbeat is refreshed before every terminal status.

## E. Commands

Run in the Task-Scheduler-Agent root.

| Purpose | Command | Source / verification |
|---|---|---|
| All agents of a robot (REAL) | `python3 launch.py robot robot_01` | README L288 `FROM-DOCS` `NEEDS-HW` |
| Selected agent configs (REAL) | `python3 launch.py agents agents/qc_01_conveyor.json` | README L311 `FROM-DOCS` |
| One agent directly | `python3 robot_agent.py --config agents/robot_01_amr.json` | module docstring `FROM-DOCS` |
| Simulated agent, TEST mode | `python3 robot_agent.py --test --robot-id qc_01 --subsystem scanner` | module docstring `FROM-DOCS` |
| Driver state only (no MQTT, nothing moves) | `python3 robot_agent.py --config agents/robot_01_amr.json --check` | COMMISSIONING L123 `FROM-DOCS` `NEEDS-HW` |
| One action, no MQTT (**robot moves**) | `python3 robot_agent.py --config agents/robot_01_amr.json --run navigate manufacturing_1` | COMMISSIONING L127 `FROM-DOCS` `NEEDS-HW` |
| CLI help | `python3 robot_agent.py --help` | `tsa-robot-agent-help` `VERIFIED` |
| Linux services | `sudo systemctl enable --now robot-fleet-robot@robot_01` · `sudo systemctl enable --now robot-fleet-agent@qc_01_conveyor` · `journalctl -u robot-fleet-robot@robot_01 -f` | README L396–399, COMMISSIONING L292 `FROM-DOCS` |
| Windows | `deploy\windows\robot.bat robot_01` · `deploy\windows\agents.bat agents\qc_01_conveyor.json` | `.bat` files pass `%*` to `launch.py` `WINDOWS-UNTESTED` |
| Docker (twin) | `docker compose logs -f agent-amr agent-arm agent-qc` · `docker compose restart agent-arm` | `FROM-CONFIG`: `docker compose logs` (all services) was `VERIFIED` on 2026-12-18; `restart agent-arm` was not run (the restarts of `broker`, `scheduler` and `twin` were, and the stack recovered) |
| Health (twin) | `docker compose ps` · inside: `python3 -m simulation.tools.healthcheck agent robot_01/amr` | health check `VERIFIED` 2026-12-18 (output `healthy: robot_01/amr online, heartbeat 2.7 s old, ready=True`) |
| Watch heartbeats (twin) | `docker compose exec broker mosquitto_sub -t 'sim/robots/+/+/state' -v` | `FROM-CONFIG`, not run: topic from `mqtt_common.state_topic`; the broker image has `mosquitto_sub` |
| Watch heartbeats (REAL, Linux) | `mosquitto_sub -h <broker> -u <user> -P <password> -t 'robots/+/+/state' -v` | Mosquitto client (package `mosquitto-clients`); topic from code. Do not type passwords into shared shells. |
| Unit tests | `python3 -m pytest -q tests/test_robot_agent.py` | needs a broker for part of the file (skips otherwise) |

## Status, limitations and open points

- **The interlocks are software only.** `docs/COMMISSIONING.md` requires a hardware arm/base interlock and one e-stop chain. The repositories have no record that they exist.
- **Windows Ctrl+C.** On Windows, Ctrl+C in `launch.py` terminates the children without cancelling motion (known issue 8).
- **Ambiguous `launch.py robot qc_01`.** It would start all three `qc_01_*` configs, including the always-pass stand-in, under one client id (known issue 6). Use `launch.py agents agents/qc_01_conveyor.json` instead.
