# AG12 — Digital twin engine (`simulation/twin`)

| Item | Value |
|---|---|
| Kind | Simulation process that stands in for **all** cell hardware by speaking each device's real interface, so the real robot agents and drivers run against it unchanged. |
| Repository · files | Task-Scheduler-Agent @ `367b762`: [`engine.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/engine.py) (312 lines), [`world.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/world.py) (406), [`dobot.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/dobot.py) (214), [`feedback.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/feedback.py) (178), [`onix.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/onix.py) (78, wraps [`tools/onix_simulator.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tools/onix_simulator.py)), [`noise.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/noise.py) (107), [`persist.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/persist.py) (233); layout [`simulation/config/twin_layout.json`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/config/twin_layout.json) |
| Runs as | Docker service `twin` (always on in the stack), or `RUN_MODE=test python3 -m simulation.twin.engine --config-dir simulation/config` |
| Status | `IMPLEMENTED` `TESTED-SIM`: unit tests, the smoke test (2/2), the seven scenarios (7/7) and a full stack run with all services healthy (2026-12-18, branch `claude/sim-hw-integration`). The twin's timings and geometry are **simulation parameters, not measurements** of the real cell. |

> The twin **only runs in TEST mode** (topics under `sim/`); it refuses to start in REAL mode, so a simulated verdict can never reach the real fleet ([engine L26–27](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/engine.py#L26-L27)).

## A. Overview

**Emulated interfaces** ([engine L1–30](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/engine.py#L1-L30)):

| Real device | Interface emulated | Module |
|---|---|---|
| ONIX AMR | HTTP 3000 `/map/live`, WS 4000 nav, WS 7000 status | [`onix.TwinOnix`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/onix.py#L27) (subclass of `tools/onix_simulator.OnixSimulator`) |
| Dobot Nova 2 | TCP 29999 dashboard, `RunScript("<project>")` | [`dobot.DobotEmulator`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/dobot.py#L39) |
| Dobot Nova 2 | TCP 30004 real-time feedback, 1,440 bytes every 8 ms | [`feedback.FeedbackServer`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/feedback.py#L117) |
| Arduino Opta conveyor | MQTT `<prefix>autonomous/product/Transformation`, state machine like the deploy sketch | [`world.World._tick_conveyor`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/world.py#L262) |
| SC3000 camera | One verdict per part from the part's **true** quality | [`world.World._camera_verdict`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/world.py#L240) |

**Process check.** Every [`Part`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/world.py#L34) carries its true quality, so the twin can tell whether every bad part reached the reject bin.

```mermaid
flowchart LR
    classDef impl fill:#e6f4ea,stroke:#1e7b34,color:#0b3d1a
    classDef sim fill:#f1e8fb,stroke:#6b3fa0,color:#2e1452
    classDef ext fill:#e3eefc,stroke:#1c4fa0,color:#0d2a5c
    classDef store fill:#fffbe6,stroke:#8a7a00,color:#3d3600
    subgraph TWIN["twin container (TEST mode only)"]
      W["world.World<br/>parts, AMR, arm, belt, camera, bins"]:::sim
      ON["TwinOnix<br/>HTTP 3000 · WS 4000 · WS 7000"]:::sim
      DB["DobotEmulator<br/>TCP 29999"]:::sim
      FB["FeedbackServer<br/>TCP 30004, 8 ms"]:::sim
      NZ["Noise<br/>(knobs default 0)"]:::sim
      PS["Persister"]:::sim
      W --- ON & DB & FB & NZ & PS
    end
    AA["agent-amr<br/>onix driver"]:::impl -->|"real ONIX API"| ON
    AR["agent-arm<br/>dobot driver"]:::impl -->|"real dashboard commands"| DB
    W -->|"sim/autonomous/product/Transformation"| BR["broker"]:::ext
    BR --> AQ["agent-qc<br/>conveyor driver"]:::impl
    W -->|"sim/twin/state 5 Hz · sim/twin/events · sim/twin/links 0.5 Hz"| BR
    BR -->|"sim/twin/control"| W
    PS --> ST[("twin-state volume<br/>/app/state/twin_state.json")]:::store
```

*Figure: Digital twin — emulated device interfaces and MQTT topics.*

## B. Source mapping

| Element | Purpose |
|---|---|
| [`TwinEngine`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/engine.py#L68): [`__init__`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/engine.py#L69), [`links`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/engine.py#L115), [`_on_message`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/engine.py#L147), [`control`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/engine.py#L157-L244), [`run`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/engine.py#L247) | Builds the world and servers; publishes state, events and links; applies control commands; main loop |
| [`main`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/engine.py#L286) | Options `--config-dir`, `--host`, `--onix-ports`, `--dobot-port`, `--feedback-port` (−1 disables), `--speed`, `--hz` (5), `--seed`, `--state-path`, `--state-save-s` (5) |
| [`World`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/world.py#L53): [`arm_grasp`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/world.py#L143), [`sensors`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/world.py#L131), [`opta_reset`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/world.py#L229), [`opta_stop`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/world.py#L235), [`tick`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/world.py#L361), [`snapshot`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/world.py#L374) | Plant state and physics |
| [`DobotEmulator.respond`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/dobot.py#L82), [`_run_project`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/dobot.py#L141) | Dashboard command replies; a project succeeds only when the base is within `reach_tolerance_m` of its location |
| [`pack_feedback`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/feedback.py#L74), [`parse_feedback`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/feedback.py#L90), [`packet_from_arm`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/feedback.py#L105) | 30004 packet layout |
| [`Noise`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/noise.py#L39), knobs [L34–36](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/noise.py#L34-L36) | Seeded disturbances; each subsystem has its own random stream |
| [`persist.dump`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/persist.py#L50), [`restore`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/persist.py#L90), [`Persister`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/persist.py#L180) | Counters, bins, stock, AMR and arm pose survive a restart |

<!-- BEGIN GENERATED: functions TSA:simulation/twin/*.py -->
#### `simulation/twin/__init__.py`

1 lines · 0 classes, 0 methods, 0 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/__init__.py) · agents: [AG12](AG12_Digital_Twin_Engine.md) · status: Implemented · tested in simulation


*No functions or classes (module-level code only).*

#### `simulation/twin/dobot.py`

214 lines · 1 classes, 6 methods, 1 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/dobot.py) · agents: [AG12](AG12_Digital_Twin_Engine.md) · status: Implemented · tested in simulation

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

#### `simulation/twin/engine.py`

312 lines · 1 classes, 7 methods, 2 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/engine.py) · agents: [AG12](AG12_Digital_Twin_Engine.md) · status: Implemented · tested in simulation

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

#### `simulation/twin/feedback.py`

178 lines · 2 classes, 4 methods, 3 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/feedback.py) · agents: [AG12](AG12_Digital_Twin_Engine.md) · status: Implemented · tested in simulation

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

#### `simulation/twin/noise.py`

107 lines · 1 classes, 10 methods, 0 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/noise.py) · agents: [AG12](AG12_Digital_Twin_Engine.md) · status: Implemented · tested in simulation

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

#### `simulation/twin/onix.py`

78 lines · 1 classes, 5 methods, 0 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/onix.py) · agents: [AG12](AG12_Digital_Twin_Engine.md) · status: Implemented · tested in simulation

> The twin's ONIX AMR: tools/onix_simulator.py (the same HTTP :3000 / WS :4000 / WS :7000 API the real robot speaks, also used by the driver tests) plus the twin's optional arrival disturbances.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| **class `TwinOnix`** | [27–78](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/onix.py#L27-L78) | bases: OnixSimulator |  |  |  |  |
| `TwinOnix.__init__` | [28–39](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/onix.py#L28-L39) | `(*args, noise: Optional[Noise]=None, **kwargs)` |  |  |  |  |
| `TwinOnix._control_handler` | [42–49](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/onix.py#L42-L49) | `(ws)` |  | who is connected: counted around the simulator's own handlers, which stay unchanged |  |  |
| `TwinOnix._status_handler` | [51–58](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/onix.py#L51-L58) | `(ws)` |  |  |  |  |
| `TwinOnix.set_nominal_speed` | [60–64](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/onix.py#L60-L64) | `(speed: float, turn_speed: float)` |  | Plant speed changed (twin speed factor): keep this mission's jitter on top. |  |  |
| `TwinOnix.set_goal` | [66–78](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/onix.py#L66-L78) | `(x, y, theta)` |  |  |  |  |

#### `simulation/twin/persist.py`

233 lines · 2 classes, 4 methods, 6 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/persist.py) · agents: [AG12](AG12_Digital_Twin_Engine.md) · status: Implemented · tested in simulation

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

#### `simulation/twin/world.py`

406 lines · 2 classes, 22 methods, 1 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/world.py) · agents: [AG12](AG12_Digital_Twin_Engine.md) · status: Implemented · tested in simulation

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
<!-- END GENERATED -->

## C. Execution workflow

1. **Start.** Refuse unless TEST mode → load `twin_layout.json`, `stations.json` and site config → build `World`, `TwinOnix`, `DobotEmulator`, `FeedbackServer` (unless port −1) → restore state from `TWIN_STATE_PATH` if present.
2. **Loop** ([`run`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/engine.py#L247)): tick the world (AMR motion, battery, belt, camera), publish `twin/state` at `--hz`, `twin/links` every 2 s ([L269](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/engine.py#L269)), save state every `TWIN_STATE_SAVE_S`.
3. **Control.** Commands on `sim/twin/control` (JSON `{"cmd": …}`) are applied under the world lock ([L157–244](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/engine.py#L157-L244)): `amr_estop`, `amr_localization`, `amr_block`, `amr_battery`, `amr_teleport`, `arm_alarm`, `arm_fail_next`, `arm_home`, `camera_offline`, `camera_force`, `camera_rates`, `belt_jam`, `opta_reset`, `opta_stop`, `clear_part`, `speed`, `noise`, `reset_stats`.
4. **Shutdown.** SIGTERM/SIGINT stop the loop; the state is saved.

**Noise knobs** (all default 0, which draws no random number at all; [noise L1–28](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/noise.py#L1-L28)): `amr_stop_error_sd_m`, `amr_yaw_error_sd_deg`, `amr_speed_jitter`, `arm_time_jitter`, `arm_grasp_fail_p`, `camera_time_sd_s`, `belt_speed_jitter`. Factors are clipped to 0.5–1.5.

## D. Communication

| Topic (TEST prefix `sim/`) | Direction | Rate | Consumer |
|---|---|---|---|
| `sim/twin/state` | publish | about 5 Hz | GUI, recorder |
| `sim/twin/events` | publish | on event | GUI event log, recorder |
| `sim/twin/links` | publish | 0.5 Hz | GUI links panel |
| `sim/twin/control` | subscribe | on demand | from GUI buttons and the scenario runner |
| `sim/autonomous/product/Transformation` | publish | one per part | `agent-qc` (conveyor driver), CRA |

Device interfaces are exposed only inside the compose network (`expose: 3000 4000 7000 29999 30004`); they are not published to the host.

## E. Commands

| Purpose | Command | Tag | Source |
|---|---|---|---|
| Help | `python3 -m simulation.twin.engine --help` (in Task-Scheduler-Agent) | `VERIFIED` | run here |
| Run outside Docker | `RUN_MODE=test python3 -m simulation.twin.engine --config-dir simulation/config` | `FROM-DOCS` (needs a broker) | [engine L29](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/engine.py#L29) |
| Start in the stack | `docker compose up -d` (in `simulation/`; the twin has no profile) | `TESTED-SIM` 2026-12-18 | [compose](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/docker-compose.yml) |
| Logs | `docker compose logs -f twin` | `FROM-CONFIG` (`docker compose logs` of all services `VERIFIED` 2026-12-18) | — |
| Health | `docker compose ps twin` (healthy = TCP 29999 accepts) | `FROM-CONFIG` (`docker compose ps` `VERIFIED` 2026-12-18) | compose healthcheck |
| Fresh plant | `docker compose down`, then `docker volume rm fleet-twin_twin-state` (`down -v` would also delete the scheduler state, the recording and the model) | `FROM-DOCS` | simulation README L143–144 |
| Reproducible world | set `TWIN_SEED=<n>` in `simulation/.env` | `FROM-DOCS` | compose |
| Inject a fault | GUI fault buttons, or `mosquitto_pub -h 127.0.0.1 -p 1883 -t sim/twin/control -m '{"cmd":"amr_estop","on":true}'` (port: `MQTT_PORT` in `.env`, default 1883) | `FROM-CONFIG` (payload from `control`; not run) | [engine L157–166](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/engine.py#L157-L166) |

## Status, limitations and open points

- Belt timings, camera time, project time (6 s) and reach tolerance (0.25 m) are **assumed** values in `twin_layout.json`; the measured belt and camera timings are missing (see [Unresolved questions](../../13_Appendices/Unresolved_Questions.md)).
- The twin models only `robot_01` and `qc_01`.
- The 30004 emulation follows the field offsets used in this repository; the packet layout has not been checked against a real controller.
