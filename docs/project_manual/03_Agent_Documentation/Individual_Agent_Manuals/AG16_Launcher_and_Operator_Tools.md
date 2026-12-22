# AG16 — Launcher, deployment units and operator tools

| Item | Value |
|---|---|
| Kind | Process supervisor (`launch.py`), start-on-boot units, and command-line tools for operators and commissioning. |
| Repository · files | Task-Scheduler-Agent @ `367b762`: [`launch.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/launch.py) (one command per machine role), [`manual_runner.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/manual_runner.py), [`offline_demo.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/offline_demo.py), `tools/` ([`fleetctl.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/fleetctl.py), [`amr_stations.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/amr_stations.py), [`dobot_console.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/dobot_console.py), [`onix_simulator.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/onix_simulator.py), [`run_sim_fleet.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/run_sim_fleet.py), [`conveyor_sim.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/conveyor_sim.py), [`scanner_bridge.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/scanner_bridge.py), [`api_watch.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/api_watch.py), [`har_summary.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/har_summary.py), [`mir_missions.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/mir_missions.py)), `deploy/systemd/`, `deploy/windows/` |
| Status | `IMPLEMENTED`. Help/usage of every tool `VERIFIED` here; `offline_demo -q` 11/11 PASS `VERIFIED`; `amr_stations list` and `check` `VERIFIED` (3 locations without a pose). Real-mode roles (`server`, `robot`, `agents`, `scanner`): `NEEDS-HW-VALIDATION`. Windows `.bat` launchers: `WINDOWS-UNTESTED`. |

## A. Overview — one command per machine role

From the [`launch.py` docstring](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/launch.py#L1-L30):

| Role | Command | Starts | Mode |
|---|---|---|---|
| Preflight | `python3 launch.py check [robot_01] [--test]` | nothing moves: broker login and pub/sub, Ollama, running scheduler, agents online, optional hardware state | either |
| Test | `python3 launch.py test [--with-llm] [--jobs N] [--speed X] [--hardware FILE] [--conveyor]` | scheduler + simulated fleet (+ reasoning agent) | TEST (`sim/`) |
| Server | `python3 launch.py server [--no-llm]` | scheduler + reasoning agent | REAL |
| Robot PC | `python3 launch.py robot robot_01` | every `agents/robot_01_*.json` (amr + arm) | REAL |
| Explicit agents | `python3 launch.py agents agents/qc_01_conveyor.json` | the listed agent configs | REAL |
| Scanner PC | `python3 launch.py scanner qc_01 --command "<program>"` | the MQTT scanner bridge | REAL |

**Supervision** ([`supervise`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/launch.py#L90-L128)): output is prefixed per program; a crashed program restarts with back-off 1 s doubling to 30 s (reset after 60 s of uptime); Ctrl+C stops all children, waits up to 25 s, then kills stragglers.

```mermaid
flowchart TB
    classDef impl fill:#e6f4ea,stroke:#1e7b34,color:#0b3d1a
    classDef hw fill:#e3eefc,stroke:#1c4fa0,stroke-width:2px,color:#0d2a5c
    classDef partial fill:#fff4e0,stroke:#b26a00,color:#4a2c00
    subgraph SERVER["Central server — launch.py server / robot-fleet-server.service"]
      S1["scheduler_service.py"]:::impl
      S2["reasoning_agent.py"]:::impl
      S3["robot_agent qc_01 (conveyor driver)<br/>launch.py agents agents/qc_01_conveyor.json"]:::impl
    end
    subgraph ROBOT["Robot PC — launch.py robot robot_01 / robot-fleet-robot@robot_01"]
      R1["robot_agent robot_01/amr (onix)"]:::impl
      R2["robot_agent robot_01/arm (dobot)"]:::impl
    end
    subgraph SCAN["Scanner PC (variant) — launch.py scanner qc_01"]
      Q1["scanner_bridge.py"]:::partial
    end
    R1 --> AMR["ONIX AMR"]:::hw
    R2 --> ARM["Dobot Nova 2"]:::hw
```

*Figure: Machine roles and what `launch.py` starts on each (the scanner role is an unused variant).*

## B. Source mapping

| Element | Purpose |
|---|---|
| [`Child`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/launch.py#L62), [`supervise`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/launch.py#L90), [`env_for`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/launch.py#L131) | Child process, restart loop, per-mode environment |
| [`role_test`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/launch.py#L139), [`role_server`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/launch.py#L179), [`role_robot`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/launch.py#L196), [`role_scanner`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/launch.py#L215), [`role_agents`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/launch.py#L230), [`role_check`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/launch.py#L239), [`main`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/launch.py#L408) | The roles |
| [`fleetctl.main`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/fleetctl.py#L41) | `status`, `submit [file]`, `cancel <task>`, `reset <robot>`, `maintenance <robot> on|off`, `watch`, `prompt "<text>"`, `confirm <request_id>`, `reject <request_id>` (answers on `hmi/confirm` when `REQUIRE_CONFIRMATION=1`); `--test` for the TEST namespace ([L5–18](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/fleetctl.py#L5-L18)) |
| [`manual_runner.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/manual_runner.py#L1-L12) | Submit one instruction to the **running** scheduler and follow it (it no longer starts a private scheduler) |
| [`offline_demo.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/offline_demo.py#L1-L14) | The real scheduler against in-memory robots: no broker, no network, no `.env` |
| [`amr_stations.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/amr_stations.py#L1-L14) | `pull`, `list`, `assign`, `teach` (**reads the robot pose**), `set`, `unassign`, `check` for `stations.json` |
| [`dobot_console.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/dobot_console.py#L1-L15) | Raw dashboard commands; **motion and enable commands typed here move the robot** |
| [`onix_simulator.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/onix_simulator.py#L1-L14) | ONIX API stand-in (HTTP 3000, WS 4000, WS 7000) |
| [`run_sim_fleet.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/run_sim_fleet.py#L1-L14) | Simulated agent for every subsystem in one process; refuses REAL mode |
| [`conveyor_sim.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/conveyor_sim.py#L1-L14) | Simulated Opta verdicts in the exact Opta format |
| [`api_watch.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/api_watch.py#L1-L13), [`har_summary.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/har_summary.py#L1-L14), [`mir_missions.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/mir_missions.py#L1-L8) | API discovery for unknown AMRs (GET-only watcher; redacted HAR summary; MiR mission list) |

<!-- BEGIN GENERATED: functions TSA:launch.py,TSA:manual_runner.py,TSA:offline_demo.py,TSA:tools/*.py -->
#### `launch.py`

454 lines · 1 classes, 4 methods, 12 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/launch.py) · agents: [AG16](AG16_Launcher_and_Operator_Tools.md) · status: Implemented · tested in simulation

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

#### `manual_runner.py`

79 lines · 0 classes, 0 methods, 1 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/manual_runner.py) · agents: [AG16](AG16_Launcher_and_Operator_Tools.md) · status: Tool · implemented

> Submit ONE instruction to the running scheduler_service.py and follow it until it completes or fails. (Earlier versions started a second, private scheduler instance -- two schedulers dispatching to the same robots is unsafe, so this now only talks to the real one over MQTT.)


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `main` | [37–75](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/manual_runner.py#L37-L75) | `()` |  |  | `mqtt_common.py:make_client`, `config.py:topic`, `mqtt_common.py:parse_json`, `mqtt_common.py:start`, `mqtt_common.py:stop` | `publish config.topic(config.INSTRUCTION_TOPIC)`<br>`subscribe config.topic(config.EVENT_TOPIC)` |

#### `offline_demo.py`

454 lines · 2 classes, 11 methods, 15 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/offline_demo.py) · agents: [AG16](AG16_Launcher_and_Operator_Tools.md) · status: Implemented · unit-tested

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

#### `tools/__init__.py`

1 lines · 0 classes, 0 methods, 0 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/__init__.py) · agents: [AG16](AG16_Launcher_and_Operator_Tools.md) · status: Tool · implemented


*No functions or classes (module-level code only).*

#### `tools/amr_stations.py`

238 lines · 0 classes, 0 methods, 15 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/amr_stations.py) · agents: [AG16](AG16_Launcher_and_Operator_Tools.md), [AG04](AG04_AMR_Subsystem_Agent.md) · status: Tool · implemented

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

#### `tools/api_watch.py`

95 lines · 0 classes, 0 methods, 3 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/api_watch.py) · agents: [AG16](AG16_Launcher_and_Operator_Tools.md), [AG09](AG09_AMR_Agent_App.md) · status: Tool · implemented

> Poll ONE read-only status URL of the robot and print only the fields that change. Run it while you drive the robot from its own web dashboard: the fields that flip when the robot starts moving, arrives, gets e-stopped or charges are exactly the ones the http_amr driver config needs.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `flatten` | [26–36](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/api_watch.py#L26-L36) | `(obj: Any, prefix: str='')` | `Dict[str, Any]` |  |  |  |
| `diff` | [39–42](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/api_watch.py#L39-L42) | `(old: Dict[str, Any], new: Dict[str, Any])` |  |  |  |  |
| `main` | [45–88](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/api_watch.py#L45-L88) | `()` |  |  | `flatten`, `diff` |  |

#### `tools/conveyor_sim.py`

131 lines · 0 classes, 0 methods, 2 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/conveyor_sim.py) · agents: [AG16](AG16_Launcher_and_Operator_Tools.md), [AG06](AG06_QC_Conveyor_Agent.md) · status: Tool · implemented

> Simulated conveyor agent (Arduino Opta + camera) for TEST mode. Publishes results in exactly the Opta's format on the conveyor topic, so the real conveyor_inspection driver (agents/qc_01_conveyor.json) can be tested end to end without the belt:


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `opta_payload` | [44–52](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/conveyor_sim.py#L44-L52) | `(cycle: int, ok: bool, valid: bool=True, raw: str='')` | `dict` | The JSON the Opta publishes (see publishResult() in the conveyor_agent sketch). |  |  |
| `main` | [55–127](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/conveyor_sim.py#L55-L127) | `()` |  |  | `config.py:topic`, `config.py:describe_mode`, `mqtt_common.py:make_client`, `opta_payload`, `mqtt_common.py:connected_ok`, `mqtt_common.py:start`, `mqtt_common.py:guarded`, `mqtt_common.py:stop` | `publish result_topic`<br>`subscribe request_topic` |

#### `tools/dobot_console.py`

64 lines · 0 classes, 0 methods, 1 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/dobot_console.py) · agents: [AG16](AG16_Launcher_and_Operator_Tools.md), [AG05](AG05_Arm_Subsystem_Agent.md) · status: Tool · implemented

> Type Dobot TCP/IP commands by hand and see the raw replies -- the quickest way to confirm the controller IP, firmware generation and TCP mode before using the agent.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `main` | [26–60](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/dobot_console.py#L26-L60) | `()` |  |  | `drivers/dobot.py:DobotDashboard` |  |

#### `tools/fleetctl.py`

176 lines · 0 classes, 0 methods, 1 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/fleetctl.py) · agents: [AG16](AG16_Launcher_and_Operator_Tools.md) · status: Tool · implemented

> Command-line operator console for the scheduler.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `main` | [41–172](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/fleetctl.py#L41-L172) | `()` |  |  | `mqtt_common.py:make_client`, `config.py:topic`, `mqtt_common.py:parse_json`, `mqtt_common.py:start`, `mqtt_common.py:stop`, `config.py:describe_mode` | `publish topic`<br>`subscribe [(config.topic(config.EVENT_TOPIC), 1), (config.topic(con...` |

#### `tools/har_summary.py`

204 lines · 0 classes, 0 methods, 8 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/har_summary.py) · agents: [AG16](AG16_Launcher_and_Operator_Tools.md), [AG09](AG09_AMR_Agent_App.md) · status: Tool · implemented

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

#### `tools/mir_missions.py`

64 lines · 0 classes, 0 methods, 1 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/mir_missions.py) · agents: [AG16](AG16_Launcher_and_Operator_Tools.md) · status: Implemented · not used on site

> List the missions on a MiR robot with their GUIDs, to fill in the "locations" section of an agents/*_amr.json config.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `main` | [28–60](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/mir_missions.py#L28-L60) | `()` |  |  | `drivers/__init__.py:_resolve_env`, `drivers/mir.py:MiRDriver` |  |

#### `tools/onix_simulator.py`

275 lines · 1 classes, 11 methods, 1 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/onix_simulator.py) · agents: [AG16](AG16_Launcher_and_Operator_Tools.md), [AG04](AG04_AMR_Subsystem_Agent.md), [AG12](AG12_Digital_Twin_Engine.md) · status: Tool · implemented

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

#### `tools/run_sim_fleet.py`

104 lines · 0 classes, 0 methods, 1 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/run_sim_fleet.py) · agents: [AG16](AG16_Launcher_and_Operator_Tools.md) · status: Tool · implemented

> Start a simulated agent for every subsystem in robots_metadata.json, in one process, so the whole pipeline (scheduler_service.py + reasoning agent + HMI) can be exercised with no hardware.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `main` | [35–100](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/run_sim_fleet.py#L35-L100) | `()` |  |  | `config.py:describe_mode`, `drivers/sim.py:SimDriver`, `robot_agent.py:RobotAgent` |  |

#### `tools/scanner_bridge.py`

147 lines · 0 classes, 0 methods, 3 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/scanner_bridge.py) · agents: [AG16](AG16_Launcher_and_Operator_Tools.md), [AG06](AG06_QC_Conveyor_Agent.md) · status: Implemented · not used on site

> Runs on the vision / scanner PC. Connects the camera to the fleet over MQTT only: it answers inspection requests from the QC agent.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `inspect` | [44–50](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/scanner_bridge.py#L44-L50) | `(request: dict)` | `dict` | Put your camera code here. |  |  |
| `run_command` | [53–71](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/scanner_bridge.py#L53-L71) | `(command: str, request: dict, timeout: float)` | `dict` |  |  |  |
| `main` | [74–143](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/scanner_bridge.py#L74-L143) | `()` |  |  | `config.py:topic`, `config.py:describe_mode`, `mqtt_common.py:make_client`, `run_command`, `inspect`, `mqtt_common.py:connected_ok`, `mqtt_common.py:start`, `mqtt_common.py:guarded` (+1) | `publish hb_t`<br>`publish res_t`<br>`subscribe req_t` |
<!-- END GENERATED -->

## C. Deployment units

| Unit (Ubuntu, `deploy/systemd/`) | ExecStart | Restart |
|---|---|---|
| `robot-fleet-server.service` | `/opt/robot-fleet/venv/bin/python launch.py server` | always, 3 s; stop timeout 30 s |
| `robot-fleet-robot@<robot>.service` | `… launch.py robot %i` | always, 3 s; 40 s |
| `robot-fleet-agent@<config>.service` | `… launch.py agents agents/%i.json` | always, 3 s; 40 s |
| `robot-fleet-scanner@<station>.service` | `… launch.py scanner %i` | always, 3 s; 20 s |

All units run as user `fleet` in `/opt/robot-fleet` with `EnvironmentFile=/opt/robot-fleet/.env`. Windows: `deploy\windows\server.bat`, `robot.bat`, `agents.bat`, `scanner.bat`, `test.bat`, `check.bat` call `venv\Scripts\python.exe launch.py <role> %*` from the repository root.

## D. Communication

The launcher itself does not use MQTT, except `check`, which logs in, publishes and subscribes a test message, reads retained heartbeats and the scheduler status, and probes Ollama over HTTP. `fleetctl` publishes on `scheduler/instructions`, `scheduler/commands`, `hmi/user_prompt` (`{"prompt", "request_id"}`) and `hmi/confirm`, and reads `scheduler/status`, `scheduler/events` and `hmi/feedback` ([fleetctl L53–55](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/fleetctl.py#L53-L55), [L82–92](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/fleetctl.py#L82-L92)).

## E. Commands

Run in `Task-Scheduler-Agent`. Tags: [Command conventions](../../07_Command_Reference/Command_Conventions.md).

| Purpose | Command | Tag | Source |
|---|---|---|---|
| Role help | `python3 launch.py --help` (and `check|test|server|robot|agents|scanner --help`) | `VERIFIED` | run here |
| Preflight | `python3 launch.py check` · `python3 launch.py check --test` · `python3 launch.py check robot_01` | `FROM-DOCS` (needs broker; `robot_01` reads hardware) | [README L215–217](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/README.md?plain=1#L215-L217) |
| TEST stack | `python3 launch.py test` · `python3 launch.py test --jobs 5 --speed 4` · `python3 launch.py test --conveyor --jobs 3` | `FROM-DOCS` (needs broker) | [README L237–241](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/README.md?plain=1#L237-L241) |
| One real device in TEST | `python3 launch.py test --hardware agents/robot_01_arm.json` | `FROM-DOCS` `NEEDS-HW` | [README L259](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/README.md?plain=1#L259) |
| Central server | `python3 launch.py server` (`--no-llm`: scheduler only) | `FROM-DOCS` `NEEDS-HW` | [README L282–283](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/README.md?plain=1#L282-L283) |
| Robot PC | `python3 launch.py robot robot_01` (run `check robot_01` first; keep someone at the e-stop) | `FROM-DOCS` `NEEDS-HW` | [README L278–288](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/README.md?plain=1#L278-L288) |
| QC agent (conveyor) | `python3 launch.py agents agents/qc_01_conveyor.json` | `FROM-DOCS` `NEEDS-HW` | [README L311](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/README.md?plain=1#L311) |
| Install units | `sudo cp deploy/systemd/*.service /etc/systemd/system/ && sudo systemctl daemon-reload` | `FROM-DOCS` | [README L394](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/README.md?plain=1#L394) |
| Enable units | `sudo systemctl enable --now robot-fleet-server` · `robot-fleet-robot@robot_01` · `robot-fleet-agent@qc_01_conveyor` | `FROM-DOCS` `NEEDS-HW` | [README L395–397](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/README.md?plain=1#L395-L397) |
| Logs | `journalctl -u robot-fleet-server -f` | `FROM-DOCS` | [README L399](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/README.md?plain=1#L399) |
| Windows | `deploy\windows\server.bat`, `agents.bat agents\qc_01_conveyor.json`, `robot.bat robot_01`, `scanner.bat qc_01`, `test.bat`, `check.bat` | `FROM-DOCS` `WINDOWS-UNTESTED` | [README L401–402](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/README.md?plain=1#L401-L402) |
| Operator console | `python3 tools/fleetctl.py status` (`--test` for TEST) · `submit` · `cancel <task_id>` · `reset <robot_id>` · `maintenance <robot_id> on|off` · `watch` · `prompt "<text>"` · `confirm <request_id>` · `reject <request_id>` | `VERIFIED` (usage); actions `FROM-DOCS` | [fleetctl L5–18](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/fleetctl.py#L5-L18) |
| Offline self-test | `python3 offline_demo.py -q` → 11 PASS lines · `--list` | `VERIFIED` | [offline_demo L8–12](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/offline_demo.py#L8-L12) |
| Stations | `python3 tools/amr_stations.py list` · `check` (exit 1 while poses are missing) | `VERIFIED` | [amr_stations L5–14](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/amr_stations.py#L5-L14) |
| Teach a location (**reads the robot pose**) | `python3 tools/amr_stations.py teach package_area` | `FROM-DOCS` `NEEDS-HW` | same |
| Dobot console (**can move the arm**) | `python3 tools/dobot_console.py --host <controller-ip>` | `FROM-DOCS` `NEEDS-HW` | [dobot_console L5–15](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/dobot_console.py#L5-L15) |
| ONIX stand-in | `python3 tools/onix_simulator.py` | `VERIFIED` (help) | [onix_simulator L9–12](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/onix_simulator.py#L9-L12) |
| Simulated fleet | `python3 tools/run_sim_fleet.py --test` | `VERIFIED` (help); run `FROM-DOCS` | [run_sim_fleet L8–9](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/run_sim_fleet.py#L8-L9) |

## Limitations

- The CRA README asks to stop units called `reasoning-agent` and `task-scheduler`; the units in this repository are named `robot-fleet-server` etc. (see [Discrepancies](../../13_Appendices/Discrepancies.md)).
- Known issue: `launch.py robot qc_01` would start every `agents/qc_01_*.json`, i.e. several QC variants at once; start the one QC config explicitly with `launch.py agents` (see [AG06](AG06_QC_Conveyor_Agent.md)).
