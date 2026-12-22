# 1.3 Technology review

This chapter separates three things that the project's reports and slides sometimes merge: **what the research literature proposes**, **what this project proposes**, and **what the code actually implements and has verified**. The paper list is the owner's own review, *Recent research papers for the Agentic IIoT project (2024–2026)*, whose links the owner checked on 15 Dec 2026. Paper contents were not re-assessed for this manual; the one-line relevance notes come from that review.

## Research status levels

| Level | Meaning in this manual |
|---|---|
| **Concept** | An idea from the literature. Nothing in the repositories implements it. |
| **Proposed** | The project's reports, roadmap or the owner's requests plan it, but no code exists on the documented branches. |
| **Implemented** | Code exists on a documented branch (see the baseline in the [README](../README.md#baseline-what-was-documented)). |
| **Verified** | Implemented, and a recorded run shows it working: in simulation (`TESTED-SIM`) or on the physical cell (none recorded in the repositories). |

## Technologies used in the code

| Technology | Used for | Where | Status |
|---|---|---|---|
| MQTT 3.1.1/5 with `paho-mqtt` 2.x | The only transport between agents (decision D1) | `requirements.txt` (`paho-mqtt>=2.0,<3`); every agent | Implemented, verified in simulation |
| Eclipse Mosquitto 2.0.20 | Broker of the simulation stack | `simulation/docker-compose.yml` service `broker` | Implemented, verified in simulation |
| EMQX | Broker of the real plant | knowledge base file 02; mirror compose (`MQTT_BROKER_HOST` "the plant EMQX") | Physical deployment reported; not verifiable from code |
| Ollama with `llama3:8b` | Local LLM that turns an operator sentence into a job (`/api/generate`) | [`reasoning_agent.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/reasoning_agent.py); compose services `ollama`, `ollama-pull` | Implemented, verified in simulation (with the real model and with the rule-based `mock-llm`) |
| Thompson-sampling bandit and tabular Q-learning | Robot choice, failure recovery and conveyor decisions of the Central Reasoning Agent | [`central_agent/learning.py`](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/learning.py) | Implemented; unit-tested (19 tests); `PARTIAL` as an orchestrator (see [AG08](../03_Agent_Documentation/Individual_Agent_Manuals/AG08_Central_Reasoning_Agent.md)) |
| Python 3.12 (`python:3.12-slim`) | All agents and the simulation images | `simulation/Dockerfile` L3 | Implemented |
| Docker Compose (profiles, health checks, named volumes) | Simulation and twin stack | `simulation/docker-compose*.yml` | Implemented, verified on Ubuntu; Windows not run |
| SQLite | Flight recorder (`fleet.db`); CRA knowledge store (`knowledge.db`) | `simulation/recorder/recorder.py`; [`central_agent/knowledge.py`](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/knowledge.py) | Implemented |
| Arduino Opta WiFi (AFX00002, STM32H7, M7 core) sketches, C++ | Conveyor state machine, camera trigger and verdict, MQTT publish | `conveyor_agent/*.ino` | Implemented; hardware use reported, not verifiable from code |
| Hikrobot SC3000 smart camera (TCP 8000) | Part inspection, OK/NG | Opta sketches (client and server variants) | Physical hardware; the vendor camera program is not in the repositories |
| Dobot TCP/IP protocol V4 (dashboard 29999, feedback 30004) | Arm control | [`drivers/dobot.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/dobot.py); manipulator `dobot_tcp.py`; VLA `nova2_vla/robot/` | Implemented; emulated by the twin |
| ONIX AMR HTTP/WebSocket API (3000, 4000, 7000) | Mobile base navigation and state | [`drivers/onix.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/onix.py); `amr-agent/amr_client.py` | Implemented; emulated by the twin |
| Feetech servo gripper over RS-485 (`scservo_sdk`) | Gripper | manipulator `gripper.py` | Implemented, needs hardware validation |
| Intel RealSense, YOLO, SAM, FoundationPose | 6D object pose on the vision PC | manipulator `foundationpose_mqtt.py` | Implemented; needs a GPU vision PC; not run here |
| LeRobot SmolVLA policy | Optional learned pick-and-place policy | VLA `nova2_vla/policy/` | Implemented as an option; **no trained policy configured** (`policy_path: null`), so the scripted strategy runs |
| Flutter (Dart) with `mqtt_client` | Operator mobile app | `robot_scheduler/lib/` | Implemented; not built here (no Flutter SDK) |
| Playwright + Chromium | GUI checks (15/15, 2026-12-18) and the screenshots (2026-12-19) made during this work | scratch scripts of the verification, not in any repository | Used for verification only; not part of the project |

## Paper-by-paper status

The **Status** column answers: does this project do what the paper describes?

### Group 1 – LLM and multi-agent systems for manufacturing

| # | Paper (year) | Relevance noted in the review | Closest project element | Status |
|---|---|---|---|---|
| 1 | Zhao et al., *LLM-based multi-agent manufacturing system for intelligent shopfloor* (2024/2025), arXiv 2405.16887 | LLM agents choose machines for shopfloor tasks, tested on a physical shopfloor | Reasoning Agent + Task Scheduler. Here the LLM only **parses** the instruction; machine choice is deterministic ([`allocator.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/allocator.py)) | Implemented differently; verified in simulation |
| 2 | Lim, Vogel-Heuser, Kovalenko, *LLM-enabled multi-agent manufacturing systems* (2024), arXiv 2406.01893 | Natural-language instructions turned into coordinated agent actions | Instruction → validated job → decomposed steps → robot agents | Implemented; verified in simulation |
| 3 | Lim, Kovalenko, *LLM-enabled control architecture for dynamic resource capability exploration* (2025), arXiv 2505.22814 | A central LLM re-plans when a resource fails | CRA recovery chooses an action with Q-learning (main branch). LLM-first planning is only on the unmerged branch `claude/project-thread-3cz9ue` | Partial (RL recovery); LLM re-planning proposed |
| 4 | Waseem et al., *Pretrained LLMs as real-time controllers for a robot-operated serial production line* (2025), arXiv 2503.03889 | GPT-4 assigns robots in real time; compared with MARL | No LLM-vs-RL comparison exists in the code or the recorded results | Concept |
| 5 | Xia, Zhang, Jazdi, Weyrich, *Incorporating LLMs into production systems* (2024), arXiv 2407.08550 | LLM agents + digital twin break tasks into microservice calls | The twin is used for testing; no LLM calls twin services | Concept |
| 6 | Xia, *Integrating LLM agents with digital twins for industrial autonomous systems* (PhD thesis, 2026), arXiv 2606.20761 | Three-layer framework (LLM agents, digital twin, automation) | Matches the layering used in [Overall architecture](../02_System_Architecture/Overall_Architecture.md) | Reference for the architecture description |

### Group 2 – Reinforcement learning and hybrid LLM + RL scheduling

| # | Paper (year) | Relevance noted in the review | Closest project element | Status |
|---|---|---|---|---|
| 7 | Bahrpeyma, Reichelt, *MARL-centred reference architecture for LLM augmentation in smart manufacturing* (2026), arXiv 2608.07148 | LLM for reasoning, RL for coordination, classical control for safe execution | CRA main: RL decides, the LLM only parses goals (`goal_parser.py`), drivers execute. "RL advises the LLM and takes over when it fails" is the unmerged branch | Partial |
| 8 | Jang et al., *Scalable MARL for factory-wide dynamic scheduling* (2024), arXiv 2409.13571 | Leader-follower MARL at factory scale | Not implemented; the cell has one mobile manipulator and one conveyor | Concept |
| 9 | Yang et al., *LLM-upgraded graph RL for carbon-aware job scheduling* (2025), arXiv 2512.06351 | RL scheduler using LLM embeddings | Not implemented | Concept |
| 10 | Cao, Yuan, *ReflecSched* (2025), arXiv 2508.01724 | LLM reasons over simulated look-ahead runs before deciding | The twin could provide look-ahead; nothing calls it for planning | Concept |
| 11 | Chen et al., *DyRo-MCTS* (2025), arXiv 2509.21902 | Online planning robust to new job arrivals | Not implemented | Concept |

### Group 3 – Digital twin and sim-to-real

| # | Paper (year) | Relevance noted in the review | Closest project element | Status |
|---|---|---|---|---|
| 12 | Abou-Chakra et al., *Real-is-Sim* (2025), arXiv 2504.03597 | The policy acts inside a twin kept in sync with the real robot | **Mirror mode** shows the real plant's MQTT traffic in the twin GUI (`docker-compose.mirror.yml`, read-only by default). There is no twin state synchronised from the real robot; twin-sync and the twin↔plant bridge (WP3) are not started | Mirror GUI implemented (not run against the plant here); synchronised twin proposed |
| 13 | Katyara et al., *Benchmarking sim2real gap* (2024), arXiv 2409.10784 | Measured sim-vs-real gaps for picking, inspection, assembly | Flight recorder and KPI report with a sim-vs-real comparison table (`simulation/tools/report.py`), twin noise knobs | Implemented and verified for simulated runs; no real run recorded to compare |
| 14 | Yang et al., *Sim-to-real transfer for long-horizon pick-and-place* (ICRA 2025), arXiv 2503.11012 | Pick-and-place moved from simulator to real robot without algorithm changes | The same agent code drives the twin and the real devices (only the address changes); manipulator and VLA programs have dry-run modes | Implemented; sim runs verified; transfer to the real arm not recorded |

### Group 4 – Vision inspection and conveyor picking

| # | Paper (year) | Relevance noted in the review | Closest project element | Status |
|---|---|---|---|---|
| 15 | Cao, Xu, Zhang, *Vision-based RL for grasping moving objects on a conveyor* (MDPI Machines, 2025) | YOLOv8 detection + PPO grasping of moving parts | The manipulator agent picks **static** objects (YOLO + SAM + FoundationPose); no RL grasping, no picking from a moving belt | Concept |
| 16 | Li et al., *DBPF: dynamic bin-picking* (2024), arXiv 2403.16786 | Closed-loop picking of moving objects with collision avoidance | Not implemented | Concept |
| 17 | Yang et al., *Survey on foundation-model-based industrial defect detection* (2025), arXiv 2502.19106 | Few-shot inspection across many products | Inspection is done by the SC3000 camera's own program. The multi-product program switch exists only on unmerged branches (TSA PR #2, conveyor FW 3.1) | Proposed |
| 18 | Baitieva et al., *Beyond academic benchmarks: visual industrial anomaly detection* (2025), arXiv 2503.23451 | Benchmark scores do not predict production performance; build your own test set | No inspection dataset or evaluation is in the repositories | Concept |

## Why these technologies (from the decision log)

The reasons below are quoted from the project's decision log (knowledge base file 09), summarised in [Technical decisions](../13_Appendices/Technical_Decisions.md). They are the project's own reasons, not an assessment by this manual.

| Choice | Decision | Recorded reason |
|---|---|---|
| MQTT only, no ROS 2 | D1 | One transport for every vendor; agents can be added or replaced independently; the embedded PLC can join |
| Local LLM only (Ollama on the plant machine) | D12 | Owner's choice of 2026-11-09: no internet dependency, no API cost |
| LLM output validated against `site.json`, optional operator confirmation | D11 | A wrong LLM answer must never reach the robots |
| Atomic claims, highest battery wins | D5 | No double-booking |
| Exact in-flight matching with a new attempt number per retry | D6 | MQTT QoS 1 duplicates and late acknowledgements |
| Fail-closed QC | D7 | A doubtful part must never be passed |
| Verified arrival before the arm works | D9 | The arm must not work at the wrong place |
| Simulation runs the real agent code against emulated device interfaces, TEST mode only | D19, D15 | Validate the actual deployment code; test and real share the same broker |
| No hardware link layer or twin↔plant bridge (WP3) and no real-device adapters (WP4) until the devices and protocols are named | D28 | Owner rule: never assume a hardware protocol |

Consequence for readers: the twin emulates **device interfaces**, not physics. It does not model contact, grasp success or real timing (see [Simulation architecture](../05_Simulation_Manual/Simulation_Architecture.md)). Learning-based allocation lives only in the separate Central Reasoning Agent, which is not yet a drop-in replacement for the Task Scheduler (see [AG08](../03_Agent_Documentation/Individual_Agent_Manuals/AG08_Central_Reasoning_Agent.md)).
