# 13.3 Unresolved questions

This appendix lists everything this manual could not verify and that only the owner can answer. Nothing in the manual fills these gaps with assumptions. Where a value is needed and unknown, the manual says so and tags the item `NEEDS-HW`, `BLOCKED` or `PROPOSED`.

Each question names what it blocks. Questions Q1–Q7 come from the plan for the simulation and hardware-integration work (2026-12). The others were found while writing this manual or are carried over from the knowledge base (KB). [Discrepancies](Discrepancies.md) has the evidence for the DX items named below.

```mermaid
flowchart LR
    classDef blocked fill:#fff4e0,stroke:#b26a00,color:#4a2c00
    classDef proposed fill:#f4f4f4,stroke:#777,stroke-dasharray: 4 3,color:#333
    classDef hw fill:#e3eefc,stroke:#1c4fa0,stroke-width:2px,color:#0d2a5c
    Q1["Q1 which device"]:::blocked --> WP3["WP3 hwlink, twin sync,<br/>bridge"]:::proposed
    Q2["Q2 command path"]:::blocked --> WP3
    Q3["Q3 real-time sources<br/>(Dobot 30004, ONIX, Opta FW)"]:::blocked --> WP3
    Q3 --> WP4["WP4 real-device adapters,<br/>Opta v3.1 model, 3D arm view"]:::proposed
    Q4["Q4 hardware-mode host"]:::blocked --> WP3
    Q5["Q5b CI, Q5c 3D view"]:::blocked --> WP5["WP5 CI"]:::proposed
    Q5 --> WP4
    Q6["Q6 Windows"]:::blocked --> WIN["Windows validation"]:::proposed
    HW["U-01 to U-11<br/>site and hardware details"]:::blocked --> COM["Hardware commissioning<br/>(COMMISSIONING §1–§7)"]:::hw
    U19["U-19 CRA role"]:::blocked --> CRA["CRA fixes<br/>(DX-06, DX-07, DX-17)"]:::proposed
```

*Figure: Which answers unblock which work. Grey dashed boxes are proposed work that has not started; the blue box is the hardware commissioning sequence.*

## Open questions from the development plan (Q1–Q7)

The development plan asked these questions on 2026-12 before any hardware-specific work. Only Q5a has been answered, by the request to open the draft pull requests.

| ID | Question | Options in the plan (recommended first) | Blocks | State |
|---|---|---|---|---|
| Q1 | Which physical device should the twin connect to? | (a) the whole cell: robot_01 (ONIX + Nova 2) and qc_01 (Opta + SC3000); (b) the Nova 2 only; (c) another device, whose interface documents are then needed | WP3, WP4 | open |
| Q2 | How do commands reach the hardware in hardware mode? | (a) only through the existing contract: jobs to the reasoning agent and scheduler, cancel/reset/maintenance to the agents, motion only through the REAL agents; (b) also direct commands from the twin (jog, run the belt). Option (b) bypasses the robot agent's interlocks and needs the owner's safety rules | WP3 | open |
| Q3a | May a read-only client connect to the Dobot real-time port 30004? This needs the controller address, the firmware and protocol version, and whether the Docker host can reach the robot subnet | — | WP3, WP4 | open |
| Q3b | Is a second read-only client allowed on the ONIX WebSocket 7000, or should `robot_01_amr`'s `heartbeat_s` be lowered to 1 s? | Default: no second client; use heartbeats | WP3 | open |
| Q3c | Should the Opta publish belt state and S1–S3 telemetry? This is a firmware addition that someone would have to flash | Default: no; the conveyor view comes from verdicts and the QC agent status | WP4 | open |
| Q3d | Which Opta firmware runs on the real Opta now: v3.0 (`main`) or v3.1 multi-product (branch)? The client or the server TCP sketch? | — | WP4 | open |
| Q4 | Which machine and operating system runs hardware mode, and can it reach the site broker and the robot subnet? Should the Docker platform also run the REAL server role, or only observe next to the native `launch.py` deployment? | Default: observe and operate only | WP3 | open |
| Q5a | Base the work on TSA `simulation` and push a branch with a draft PR? | — | — | **answered**: [PR #5](https://github.com/raghulrajg/Task-Scheduler-Agent/pull/5) (draft, into `simulation`) and [PR #6](https://github.com/raghulrajg/Task-Scheduler-Agent/pull/6) (into `main`), both open and not merged |
| Q5b | Add a GitHub Actions workflow (Linux tests and a Compose smoke test) to TSA? | — | WP5 | open; only the VLA repository has CI |
| Q5c | Port the read-only 3D Nova 2 view (URDF/STL, about 4 MB) from manipulator-agent `digital-twin` into the fleet GUI? | — | WP4 | open |
| Q6 | Windows: which Windows version, Docker Desktop version and back end, and Ollama in Docker with a GPU or natively? Will the owner run the validation script and send its output? | — | Windows validation (`WINDOWS-UNTESTED`) | open |
| Q7 | The earlier conversations and the "previously attached" repository are not available. Do they hold anything that is not on GitHub, such as uncommitted code, measured timings or taught poses? | — | everything that needs measured values | open |

## Site and hardware details

These come from the KB's list of missing specifications (KB 05 §6) and from this analysis. The tables [Missing specifications (hardware integration)](../06_Hardware_Integration/Physical_Device_Integration.md#missing-specifications) and [Missing specifications (troubleshooting)](../10_Troubleshooting/Hardware_Troubleshooting.md#missing-specifications) show where each one is used.

| ID | Question | Where it matters | Source |
|---|---|---|---|
| U-01 | Datasheets: ONIX AMR (payload, speed, footprint, battery), Nova 2 (payload, reach), Feetech gripper (model, stroke), SC3000 (resolution, lens, field of view), ATV12 motor rating, belt length and speed, sensor part numbers | Twin geometry, timeouts, gripper limits | KB 05 §6 |
| U-02 | Real belt geometry and the S2→S3 travel time. The twin assumes 1.10 m at 0.15 m/s ([twin_layout.json L39–40](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/config/twin_layout.json#L39-L40)), and `exit_travel_s` 8 s is a placeholder margin ([qc_01_conveyor.json L15–16](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/agents/qc_01_conveyor.json#L15-L16)) | Conveyor timeouts, unloading | KB 05 §6 |
| U-03 | Taught poses of `package_area`, `waste_area` and `rest_position`. The twin uses placeholders marked `twin_placeholder: true` ([stations.json L45–59](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/config/stations.json#L45-L59)), and `launch.py check` reports them missing ([E01](../10_Troubleshooting/Common_Errors.md#errors-observed-during-this-work)) | Any job that ends at those places is rejected | KB 05 §6 |
| U-04 | Are the map stations LM1 and LM2 really `manufacturing_1` and `quality_station`? | AMR navigation | KB 05 §6 |
| U-05 | The Dobot controller's address, and whether the bus output registers work without a fieldbus. `robot_agent --check` reports `result_channel` | Arm result reporting ([AG05](../03_Agent_Documentation/Individual_Agent_Manuals/AG05_Arm_Subsystem_Agent.md)) | KB 05 §6 |
| U-06 | Can the Opta reach the site broker over Wi-Fi? Asked on 2026-10-13 and never confirmed | Opta MQTT verdicts | KB 05 §6 |
| U-07 | Hand-eye calibration, wrist camera mount and gripper TCP. The TSA Dobot driver does not use them, because the taught projects hold them. The manipulator agent and the VLA controller do use them | [AG10](../03_Agent_Documentation/Individual_Agent_Manuals/AG10_Manipulator_Agent.md), [AG11](../03_Agent_Documentation/Individual_Agent_Manuals/AG11_Nova2_VLA_Controller.md) | KB 05 §6 |
| U-08 | The GPU of the Ollama server. The CRA README gives a sizing table, not the actual GPU | Model choice and answer times | KB 05 §6 |
| U-09 | Safety wiring: the e-stop chain, the hardware interlock between arm and base, and the Opta inputs I4 (e-stop monitor), I5 (drive OK) and I6 (reset). There is no record that any of it exists | Every hardware run | KB 05 §6; [Hardware architecture](../06_Hardware_Integration/Hardware_Architecture.md) |
| U-10 | Has the multi-product firmware 3.1 ever been compiled for the Opta core? It passed the host simulation here (2026-12-21), which uses stub headers, not the Mbed OS core | Flashing v3.1 | KB 08 L57 |
| U-11 | The measured table height `robot.table_z_m` and the VLA commissioning steps (model check, camera, gripper axis). The value is `null` in `config/cell.yaml`, and no fine-tuned VLA checkpoint is configured | Any real VLA pick ([E02](../10_Troubleshooting/Common_Errors.md#errors-observed-during-this-work)) | VLA README L165 |
| U-12 | Are the differences between the two Opta deploy sketches intended? Besides the two flags they differ in network settings, a subnet mask that disagrees with its comment, Wi-Fi settings and the camera boot grace ([DX-04](Discrepancies.md#knowledge-base-vs-repositories)) | Flashing either sketch | this analysis |
| U-13 | Where is the harness that ran the 115 conveyor sequence checks ([conveyor README L234](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/README.md?plain=1#L234))? It is in neither branch ([DX-05](Discrepancies.md#knowledge-base-vs-repositories)) | Re-running the firmware checks | this analysis |
| U-14 | Are there logs of a real arrival check (0.10 m / 5°) and of a real-arm pick? The reports claim both; no repository holds a log | Hardware status claims (KB C5, C10) | KB 09 §5 |
| U-15 | Are robots and stations other than robot_01 and qc_01 planned? The fleet files list four robots and two QC stations | Fleet configuration (KB C8) | KB 09 §5 |

## Software and repositories

| ID | Question | Where it matters | Evidence |
|---|---|---|---|
| U-AMR-1 | Which program should drive robot_01's base? The options are the TSA `onix` driver under `robot_agent.py` (`robot_01_amr`), TSA `amr_tools/amr_agent.py`, or amr-agent's `scheduler` mode (`scheduler_link.py`). Two of them on the same robot at once would compete for it | AMR control | [DX-19](Discrepancies.md#within-or-across-the-code), [AG04](../03_Agent_Documentation/Individual_Agent_Manuals/AG04_AMR_Subsystem_Agent.md), [AG09](../03_Agent_Documentation/Individual_Agent_Manuals/AG09_AMR_Agent_App.md) |
| U-16 | Should the read-only plant mirror bind to 127.0.0.1 or require a password by default? | Exposure of live plant state | [DX-23](Discrepancies.md#security-and-repository-hygiene) |
| U-17 | Merge [PR #6](https://github.com/raghulrajg/Task-Scheduler-Agent/pull/6) into `main`, or make `master` the default branch? Either brings `.gitattributes` to the default branch | What a fresh clone gets | [DX-24](Discrepancies.md#security-and-repository-hygiene), [DX-26](Discrepancies.md#security-and-repository-hygiene) |
| U-18 | Have the credentials committed in the repositories been rotated? | Broker, ONIX and app security | [DX-25](Discrepancies.md#security-and-repository-hygiene), [Maintenance](../11_Developer_Reference/Maintenance_Guide.md#credentials-found-in-the-repositories) |
| U-19 | Should the Central Reasoning Agent replace the scheduler and reasoning agent (KB C2)? If yes, the fixes in Phase D of the roadmap come first: `accepted` as progress, conveyor steps, QC timeout, heartbeats, prompt key, fail-closed QC | Which orchestrator runs the plant | [DX-06](Discrepancies.md#repository-documentation-vs-code), [DX-07](Discrepancies.md#repository-documentation-vs-code), [DX-17](Discrepancies.md#within-or-across-the-code), [Future development](../11_Developer_Reference/Future_Development.md#phases-ch) |
| U-20 | Should `REQUIRE_CONFIRMATION` default to `True` in `config.py`? | The operator confirmation gate | [DX-13](Discrepancies.md#settings-defined-in-two-places), [DX-09](Discrepancies.md#repository-documentation-vs-code) |
| U-21 | Keep or remove the two inspection drivers that nothing can select (`drivers/inspection.py`)? | Code size and clarity | [DX-12](Discrepancies.md#repository-documentation-vs-code) |
| U-22 | What pull requests are open in conveyor_agent, manipulator-agent, amr-agent and robot_scheduler? This session's GitHub token got HTTP 403 for them, so their PR states could not be read. The KB mentions conveyor_agent PR #1 and robot_scheduler PR #1 | Branch and merge status in this manual | [Future development §2](../11_Developer_Reference/Future_Development.md#2-unmerged-branches-2026-12-21) |
| U-23 | Should the manipulator-agent branch `digital-twin` (10 commits ahead, last change 2026-10-30) be merged? | The 3D arm view (Q5c) | [AG10](../03_Agent_Documentation/Individual_Agent_Manuals/AG10_Manipulator_Agent.md) |

## Environment and validation

| ID | Question | Where it matters |
|---|---|---|
| U-24 | Which Flutter SDK does the owner build the operator app with? `pubspec.yaml` asks for Dart `^3.12.2`. The app was not built or tested here, and its widget test cannot compile ([DX-11](Discrepancies.md#repository-documentation-vs-code)) | [AG17](../03_Agent_Documentation/Individual_Agent_Manuals/AG17_Operator_Mobile_App.md) |
| U-25 | Is the GPU Compose overlay (`docker-compose.gpu.yml`) in use anywhere? It was not run here, because this environment has no GPU | [Docker deployment](../08_Docker_Deployment/Docker_Architecture.md) |
| U-26 | Is Windows used for anything other than the `.bat` launchers? Nothing on Windows was tested here (see Q6) | [Windows deployment](../08_Docker_Deployment/Windows_Deployment.md#4-windows-limitations) |

## About this manual

| ID | Question |
|---|---|
| U-27 | The cover leaves the author, supervisor and institution blank on purpose. Who should be named? |
