# 13.5 Glossary

Terms, abbreviations and identifiers used in this manual and in the code. Where a term has a precise meaning in the code, the entry says where.

## Identifiers used in this manual

| Prefix | Meaning | Where |
|---|---|---|
| AG01–AG17 | The 17 documented software components (agents, firmware, tools, apps) | [Agent index](../03_Agent_Documentation/Agent_Index.md) |
| C1–C10 | Conflicts between project sources listed by the knowledge base | [Discrepancies](Discrepancies.md#conflicts-between-project-sources-kb-c1c10) |
| D1–D28 | Architecture decisions | [Technical decisions](Technical_Decisions.md) |
| DX-01–DX-26 | Discrepancies found by this analysis | [Discrepancies](Discrepancies.md) |
| E01–E07 | Errors observed while verifying this manual | [Common errors](../10_Troubleshooting/Common_Errors.md#errors-observed-during-this-work) |
| KB 01–12 | The 12 files of the project knowledge base | [README](../README.md) |
| Q1–Q7, U-01–U-27, U-AMR-1 | Questions only the owner can answer | [Unresolved questions](Unresolved_Questions.md) |
| WP0–WP6 | Work packages of the simulation and hardware-integration plan | [Future development](../11_Developer_Reference/Future_Development.md#3-simulation-and-hardware-integration-work-packages) |

## Status and command tags

Status marks (defined in the [README](../README.md#how-to-read-the-status-marks)):

| Mark | Meaning |
|---|---|
| `IMPLEMENTED` | The code exists in the named repository and commit |
| `TESTED-SIM` | Exercised in simulation (digital twin, simulated robots or fakes) with a recorded pass |
| `NEEDS-HW-VALIDATION` | Implemented, but never confirmed with the physical device |
| `PARTIAL` | Implemented with known gaps that stop it from doing its job end to end |
| `PROPOSED` | Described in reports, roadmap or research only; not implemented |
| `PHYSICAL-HW` | A physical device or wiring, not software |
| `BLOCKED` | Implemented, but cannot run until missing on-site data is supplied |
| `UNTESTED` | Implemented, with no automated test and not run in this documentation pass |

Command tags (defined in [Command conventions](../07_Command_Reference/Command_Conventions.md#tags)) and fix tags (defined in [Common errors](../10_Troubleshooting/Common_Errors.md)):

| Tag | Meaning |
|---|---|
| `VERIFIED` | Run on Linux during this work; the observed result and date are given |
| `FROM-DOCS` | Copied from the project's documentation or parser and checked against the code, but not run |
| `FROM-CONFIG` | Built from the project's configuration (a service, port or topic) with a standard client sub-command |
| `NEEDS-HW` | Needs the physical device; it may move a robot or a belt. Never run here |
| `WINDOWS-UNTESTED` | Windows syntax from the project's documentation or `.bat` files; no Windows command was run |
| `VERIFIED FIX` | A fix applied during this work, with the expected behaviour observed afterwards |
| `SUGGESTION` | This manual's recommendation, derived from the code; not run |

## Terms

| Term | Meaning |
|---|---|
| **accepted** | The first status a robot agent sends for a subtask, before `done`, `failed` or `cancelled` ([robot_agent.py L11](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_agent.py#L11)) |
| **ACL** | Access-control list of the MQTT broker: which client may read or write which topic |
| **allocator** | The scheduler part that chooses a robot for a subtask; the highest battery wins among free robots (decision D5) |
| **AMR** | Autonomous mobile robot; here the ONIX base of robot_01 |
| **approach / load** | Handover steps at the conveyor. The scheduler queues them while the belt is not free |
| **arm** | The Dobot Nova 2 collaborative arm mounted on the AMR |
| **at_location** | The place a base reports in its heartbeat once arrival is verified. The arm works only where the base reports `at_location` (decision D9) |
| **attempt** | The retry number of a subtask. A status is matched to a subtask only with the same attempt (decision D6) |
| **bandit (Thompson sampling)** | The learning method the CRA uses to choose robots |
| **carrier** | The robot that holds the part from pick to final place. **Sticky carrier**: it keeps the part for the whole job (decision D4) |
| **claim** | An atomic reservation of a robot by the registry (decision D5) |
| **client / server sketch** | The two Opta deploy sketches. The Opta is the TCP client of the camera in one and the TCP server in the other |
| **Compose profile** | A named group of services in the Compose file (`planner`, `llm`, `mock-llm`, `central`, …) |
| **CRA** | Central Reasoning Agent: the goal-driven orchestrator with reinforcement learning ([AG08](../03_Agent_Documentation/Individual_Agent_Manuals/AG08_Central_Reasoning_Agent.md)) |
| **dashboard port 29999** | The Dobot controller's TCP command port. It allows one connection at a time |
| **DH model** | Denavit–Hartenberg description of the arm's geometry, used for kinematics |
| **digital twin** | The simulation in `simulation/twin`: it emulates the ONIX, Dobot, Opta and SC3000 interfaces so that the real agent code runs against it ([AG12](../03_Agent_Documentation/Individual_Agent_Manuals/AG12_Digital_Twin_Engine.md)) |
| **DobotStudio Pro project** | A program taught on the Dobot controller. The TSA arm driver starts projects instead of sending raw motions (decision D10) |
| **EMQX** | The MQTT broker of the real plant |
| **e-stop** | Emergency stop |
| **escalation** | The CRA's hand-over to a person after repeated failures (decision D14) |
| **exit_travel_s** | Seconds the conveyor agent waits for a part to reach the belt exit before unloading; 8 s, a placeholder ([qc_01_conveyor.json L16](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/agents/qc_01_conveyor.json#L16)) |
| **fail-closed** | Treating anything unclear as a failure. QC passes a part only on an explicit `pass: true` (decision D7) |
| **feedback port 30004** | The Dobot controller's real-time state stream. The twin emulates it (WP2) |
| **fleetctl** | The operator command-line tool `tools/fleetctl.py` ([AG16](../03_Agent_Documentation/Individual_Agent_Manuals/AG16_Launcher_and_Operator_Tools.md)) |
| **FW 3.0 / 3.1** | Opta firmware versions: 3.0 on conveyor `main`; 3.1 (multi-product) on a branch |
| **handover** | A subtask field that marks the steps at the conveyor (`approach`, `load`) |
| **health check** | A container check that the service *works*, not only that its process runs (decision D22) |
| **heartbeat** | The retained status message each agent publishes regularly; its age shows whether the agent is alive |
| **I4 / I5 / I6** | Optional Opta inputs: e-stop monitor, drive OK (ATV12 fault relay), external reset |
| **IK / FK** | Inverse / forward kinematics: joint angles from a pose, and the pose from joint angles |
| **in-flight table** | The scheduler's record of dispatched subtasks waiting for a status (decision D6) |
| **job / goal / step** | CRA terms: a goal is what the operator wants, a job one part's way through the cell, a step one robot action |
| **KB** | The project knowledge base, files 01–12 |
| **last will** | A message the broker publishes for a client that disconnects without saying goodbye ("agent connection lost") |
| **launch.py** | The TSA launcher for servers, robots, agents and checks ([AG16](../03_Agent_Documentation/Individual_Agent_Manuals/AG16_Launcher_and_Operator_Tools.md)) |
| **LLM** | Large language model; here Llama 3 8B or Qwen3 14B through Ollama |
| **LM1 / LM2** | Station names on the ONIX map; whether they are `manufacturing_1` and `quality_station` is unconfirmed (U-04) |
| **lost_on_restart** | Parts the twin drops on restart because they were in a gripper or on the belt ([twin/persist.py L15–20](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/persist.py#L15-L20), decision D25) |
| **mirror mode** | A read-only twin GUI fed by the real plant's MQTT traffic (`docker-compose.mirror.yml`) |
| **mock LLM** | A rule-based stand-in for Ollama (`simulation/tools/mock_ollama.py`), used for tests without a model |
| **Mosquitto** | The MQTT broker of the simulation stack |
| **MQTT** | The publish/subscribe protocol that connects all agents (decision D1) |
| **multi-product** | Running several products on one cell, with the camera program switched per product (decision D18; unmerged branches) |
| **noise knobs** | Seeded, per-subsystem random variation in the twin; off by default (decision D24) |
| **not_before** | A time sent with a QC step: only a verdict after it belongs to this part ([scheduler.py L338–340](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py#L338-L340)) |
| **OK / NG / invalid** | Camera verdicts: good, not good, unreadable. Invalid counts as NG |
| **Ollama** | The local LLM server (`/api/generate`) |
| **ONIX** | The vendor of the AMR; its API ports are 3000, 4000 and 7000 |
| **Opta** | The Arduino Opta PLC that runs the conveyor ([AG07](../03_Agent_Documentation/Individual_Agent_Manuals/AG07_Conveyor_Opta_Firmware.md)) |
| **orchestrator** | The part that turns requests into robot work: either the scheduler with the reasoning agent, or the CRA |
| **preflight** | A check before work starts. `launch.py` sends a probe message on `fleet/preflight/…` to test the broker ([launch.py L253](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/launch.py#L253)) |
| **Q-learning** | The tabular reinforcement-learning method the CRA uses for recovery |
| **QC** | Quality check: the camera inspection at the conveyor (station `qc_01`) |
| **QoS 1** | MQTT "at least once" delivery: a message can arrive twice, hence exact in-flight matching (decision D6) |
| **REAL / TEST mode** | The run modes. TEST uses the `sim/` topic prefix, `-test` client ids and its own state file; REAL uses the plain names ([config.py L46–52](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/config.py#L46-L52)) |
| **recorder** | The passive subscriber that stores MQTT traffic in SQLite for KPI reports ([AG14](../03_Agent_Documentation/Individual_Agent_Manuals/AG14_Recorder_and_Report.md)) |
| **registry** | The scheduler's list of robots, their subsystems, status and claims |
| **REQUIRE_CONFIRMATION** | Setting that makes the operator confirm each LLM-parsed job before robots move ([DX-13](Discrepancies.md#settings-defined-in-two-places)) |
| **retained message** | An MQTT message the broker keeps and gives to every new subscriber (statuses, heartbeats) |
| **RL** | Reinforcement learning |
| **S1 / S2 / S3** | The conveyor's three part sensors |
| **SC3000** | The Hikrobot smart camera that inspects parts (TCP port 8000) |
| **scenario** | A scripted fault-and-recovery run of the twin with a pass/fail verdict ([AG15](../03_Agent_Documentation/Individual_Agent_Manuals/AG15_Test_and_Health_Tools.md)) |
| **settle_s** | Seconds the base must stay stopped and localized within tolerance before arrival counts (decision D9) |
| **`sim/` prefix** | The topic prefix of TEST mode |
| **site.json / stations.json** | The site description: places, stations and coordinates. The LLM's system prompt and the validation are both built from it (decision D11) |
| **subsystem** | One controllable part of a robot (`amr`, `arm`; the QC station's is `scanner`), each with its own agent process (decision D2) |
| **subtask** | One step of a job, sent to one subsystem on `robots/<id>/<sub>/task` |
| **TCP** | Either the network protocol, or the arm's *tool centre point*; the text says which |
| **TSA** | Task-Scheduler-Agent, the main repository |
| **VLA** | Vision-language-action model: a learned policy from camera images and a text task to arm actions ([AG11](../03_Agent_Documentation/Individual_Agent_Manuals/AG11_Nova2_VLA_Controller.md)) |
