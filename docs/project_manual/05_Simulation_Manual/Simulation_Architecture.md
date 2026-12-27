# 5.1 Simulation architecture

The project has **several levels of simulation**, from a pure in-memory test of the scheduler to a containerised digital twin of the whole cell. They answer different questions, and none of them replaces a test on the physical cell.

## Simulation levels

| Level | What is real | What is simulated | Needs | Command (details in [Simulation execution](Simulation_Execution.md)) | Status |
|---|---|---|---|---|---|
| 1. Offline demo | Task Scheduler code, robot registry | robots (in memory), time, broker | Python only | `python3 offline_demo.py` | `VERIFIED` 11/11 PASS |
| 2. Unit and integration tests | every module under test | robots, devices, sometimes the broker | Python; some tests need Mosquitto or `TEST_MQTT_*` | `python3 -m pytest` | `VERIFIED` (see [Testing procedures](../11_Developer_Reference/Testing_Procedures.md)) |
| 3. `launch.py test` | scheduler, reasoning agent (with `--with-llm`), conveyor driver (with `--conveyor`), any REAL agent given with `--hardware` | the other subsystems (`tools/run_sim_fleet.py`), the Opta (`tools/conveyor_sim.py`) | a broker | `python3 launch.py test …` | `IMPLEMENTED`; help `VERIFIED` |
| 4. Docker digital twin | **all agents and their real drivers**, scheduler, reasoning agent, GUI, recorder | the device interfaces (ONIX HTTP/WS, Dobot TCP 29999 and 30004, Opta verdicts), the plant (parts, belt, bins, battery) | Docker Compose | `docker compose up -d --build --wait` | `TESTED-SIM` (Ubuntu, 2026-12-18) |
| 5. Mirror mode | the plant | nothing: the GUI shows real traffic | access to the plant broker | `docker compose -f docker-compose.mirror.yml …` | `IMPLEMENTED`; `NEEDS-HW-VALIDATION` |
| 6. CRA simulator | Central Reasoning Agent | fleet, robots, failures | Python | `python3 train.py …` | unit tests `VERIFIED` |
| 7. Manipulator fakes | pick cycle, kinematics, MQTT link | arm (`fake_dobot.py`), vision (`--fake-vision`) | Python | `python3 pick_runner.py --dry-run --fake-vision demo` | `VERIFIED` |
| 8. VLA dry run | pipeline, planning, task parsing | robot, camera | Python | `python3 -m nova2_vla --dry-run run "…"` | `VERIFIED` |
| 9. Opta PC simulation | sketch logic | Opta hardware, camera, broker (stub) | **harness not in the repository** | — | reported in the conveyor README (115 checks); not reproducible from the repository |

## The digital twin (level 4)

The twin ([AG12](../03_Agent_Documentation/Individual_Agent_Manuals/AG12_Digital_Twin_Engine.md)) is a single Python process that **speaks each device's real interface**, so the production drivers connect to it unchanged (decision D19). It refuses to start in REAL mode.

```mermaid
flowchart LR
    classDef impl fill:#e6f4ea,stroke:#1e7b34,color:#0b3d1a
    classDef sim fill:#f1e8fb,stroke:#6b3fa0,color:#2e1452
    classDef store fill:#fffbe6,stroke:#8a7a00,color:#3d3600
    subgraph AGENTS["Real agent code (TEST mode)"]
      A1["agent-amr<br/>drivers/onix.py"]:::impl
      A2["agent-arm<br/>drivers/dobot.py"]:::impl
      A3["agent-qc<br/>drivers/conveyor.py"]:::impl
    end
    subgraph TWIN["twin process (simulation/twin)"]
      O["TwinOnix<br/>HTTP 3000 · WS 4000 · WS 7000"]:::sim
      D["DobotEmulator<br/>TCP 29999"]:::sim
      F["FeedbackServer<br/>TCP 30004 · 1440 B / 8 ms"]:::sim
      W["World<br/>AMR pose, battery, arm, belt, camera, parts, bins"]:::sim
      N["Noise (seeded, default 0)"]:::sim
      P["Persister → twin_state.json"]:::store
      E["TwinEngine<br/>loop · control · publish"]:::sim
    end
    A1 <-->|HTTP / WebSocket| O
    A2 <-->|dashboard commands| D
    O & D & F --- W
    N --> W
    W --- P
    E --- W
    E -->|"sim/autonomous/product/Transformation"| BRK(("broker"))
    BRK --> A3
    E -->|"sim/twin/state · events · links · info"| BRK
    BRK -->|"sim/twin/control"| E
```

*Figure: Inside the twin. Each emulator implements the device protocol the driver already uses; the emulated Opta publishes verdicts in the real Opta's format.*

### What the twin models, and what it does not

| Modelled | Not modelled |
|---|---|
| AMR navigation to named stations with travel time, battery drain, e-stop, localisation loss, blocked path, teleport | real paths, obstacles, map, wheel slip |
| Dobot dashboard replies, robot mode, alarms, project runs, output registers, real-time feedback frames | arm dynamics, collisions, the content of the DobotStudio Pro projects |
| Belt travel, sensors S1–S3, camera verdict per part with a true quality, jam, camera offline | drive ramps (`dEC`), real sensor timing, image processing |
| Parts, stock at sources, bins at destinations, true quality (ground truth) | grasp physics: a grasp fails only by noise (`arm_grasp_fail_p`) or injection (`arm_fail_next`) |
| Seeded noise on arrival error, speeds, durations, grasp failures, camera latency (all 0 by default) | measured values: the shipped noise values are **not** measurements (decision D24) |

The twin's timings and geometry (`simulation/config/twin_layout.json`) are simulation parameters. The agents' and scheduler's timeouts stay wall-clock, so the twin runs scenarios at real-time pace unless `TWIN_SPEED` is raised (which then no longer matches the real timeouts).

### Ground truth and verification

The scenario runner and smoke test judge results on the **twin's ground truth**: each part's true quality and the bin it ended in. This catches errors the cell cannot see itself, such as a defective part that reached the good bin (decision D27). See [AG15](../03_Agent_Documentation/Individual_Agent_Manuals/AG15_Test_and_Health_Tools.md).

## Simulation versus hardware: how to read results

| A simulation pass shows | It does not show |
|---|---|
| The agents, scheduler and drivers follow the MQTT contract and the decision rules | that the devices behave as the emulators do |
| Fail-closed QC, retries, reassignment and e-stop recovery work as coded | real timings, tolerances or failure rates |
| The deployment (containers, health checks, persistence) works on the test host | Windows behaviour (not run), or the plant network |

Results on the physical cell must be recorded separately (the recorder can do this read-only on the real broker) and compared with `report.py --compare` (see [AG14](../03_Agent_Documentation/Individual_Agent_Manuals/AG14_Recorder_and_Report.md)). No such real recording exists yet.
