# 3.1 Agent index

"Agent" here means any independently running program of the cell that makes decisions or speaks for a device, plus the tools needed to operate and verify them. Each has its own manual with the sections required for every agent: **A** overview, **B** source mapping with line numbers, **C** execution workflow, **D** communication, **E** commands.

## Summary

| ID | Agent | Kind | Repository · main entry point | Runs where | Status |
|---|---|---|---|---|---|
| AG01 | Reasoning Agent | planning (sentence → validated job) | TSA · `reasoning_agent.py` | central server / container `reasoning` | `IMPLEMENTED` `TESTED-SIM` |
| AG02 | Task Scheduler | orchestrator | TSA · `scheduler_service.py` | central server / container `scheduler` | `IMPLEMENTED` `TESTED-SIM` |
| AG03 | Robot Agent framework | subsystem agent runtime | TSA · `robot_agent.py` + `drivers/` | one process per subsystem | `IMPLEMENTED` `TESTED-SIM` |
| AG04 | AMR subsystem agent | subsystem agent (`onix` driver) | TSA · `agents/robot_01_amr.json` | robot PC / container `agent-amr` | `IMPLEMENTED` `NEEDS-HW-VALIDATION` |
| AG05 | Arm subsystem agent | subsystem agent (`dobot` driver) | TSA · `agents/robot_01_arm.json` | robot PC / container `agent-arm` | `IMPLEMENTED` `BLOCKED` |
| AG06 | QC conveyor subsystem agent | subsystem agent (`conveyor_inspection` driver) | TSA · `agents/qc_01_conveyor.json` | any machine / container `agent-qc` | `IMPLEMENTED` `NEEDS-HW-VALIDATION` |
| AG07 | Conveyor PLC firmware | embedded controller | conveyor_agent · Opta sketches (FW 3.0) | Arduino Opta | `IMPLEMENTED` `NEEDS-HW-VALIDATION` |
| AG08 | Central Reasoning Agent | orchestrator (alternative to AG01 + AG02) | central-reasoning-agent · `python3 -m central_agent.service` | central server / container `central` | `PARTIAL` |
| AG09 | AMR Agent application | engineering tool + alternative AMR agent | amr-agent · `amr_agent.py` | engineering PC | tool `REPORTED`; scheduler link `IMPLEMENTED` (unit-tested) |
| AG10 | Manipulator Agent | stand-alone vision-guided pick | manipulator-agent · `pick_runner.py` + `foundationpose_mqtt.py` | robot PC + GPU vision PC | `IMPLEMENTED` `NEEDS-HW-VALIDATION` |
| AG11 | Nova 2 VLA controller | stand-alone pick-and-place controller | dobot-nova2-vla-control · `python3 -m nova2_vla` | robot PC | `IMPLEMENTED` `TESTED-SIM` (dry run) |
| AG12 | Digital twin engine | simulation of all devices | TSA · `simulation/twin/engine.py` | container `twin` | `IMPLEMENTED` `TESTED-SIM` |
| AG13 | Simulation and mirror GUI | operator web interface | TSA · `simulation/gui/server.py` | container `gui` (twin) / `gui-mirror` | twin `TESTED-SIM`; mirror `NEEDS-HW-VALIDATION` |
| AG14 | Recorder and KPI report | passive observer + analysis | TSA · `simulation/recorder/recorder.py`, `simulation/tools/report.py` | container `recorder` | `IMPLEMENTED` `TESTED-SIM` |
| AG15 | Test and health tools | verification | TSA · `simulation/tools/`, `tests/` | containers `smoke`, `scenarios`; developer PC | `IMPLEMENTED` `TESTED-SIM` |
| AG16 | Launcher and operator tools | supervisor, units, CLIs | TSA · `launch.py`, `deploy/`, `tools/` | every REAL-mode machine | `IMPLEMENTED`; real roles `NEEDS-HW-VALIDATION` |
| AG17 | Operator mobile app | HMI (send-only) | robot_scheduler · `lib/main.dart` | phone / desktop | `IMPLEMENTED` `UNTESTED` |

## How the agents depend on each other

```mermaid
flowchart LR
    classDef impl fill:#e6f4ea,stroke:#1e7b34,color:#0b3d1a
    classDef partial fill:#fff4e0,stroke:#b26a00,color:#4a2c00
    classDef hw fill:#e3eefc,stroke:#1c4fa0,stroke-width:2px,color:#0d2a5c
    classDef sim fill:#f1e8fb,stroke:#6b3fa0,color:#2e1452
    AG13["AG13 GUI"]:::impl --> AG01["AG01 Reasoning"]:::impl
    AG17["AG17 App"]:::impl --> AG01
    AG16["AG16 fleetctl / launch.py"]:::impl --> AG02
    AG01 --> AG02["AG02 Scheduler"]:::impl
    AG02 --> AG04["AG04 AMR agent"]:::impl
    AG02 --> AG05["AG05 Arm agent"]:::impl
    AG02 --> AG06["AG06 QC agent"]:::impl
    AG04 & AG05 & AG06 -.->|built on| AG03["AG03 framework"]:::impl
    AG06 --> AG07["AG07 Opta firmware"]:::hw
    AG13 -.->|alternative| AG08["AG08 CRA"]:::partial
    AG08 -.-> AG04 & AG05 & AG06
    AG09["AG09 AMR app / link"]:::impl -.->|replaces AG04| AMR["ONIX AMR"]:::hw
    AG04 --> AMR
    AG05 --> ARM["Dobot Nova 2"]:::hw
    AG10["AG10 Manipulator"]:::partial --> ARM
    AG11["AG11 VLA"]:::partial --> ARM
    AG12["AG12 Twin"]:::sim -.->|emulates| AMR & ARM & AG07
    AG14["AG14 Recorder"]:::impl -.->|listens to all| AG02
    AG15["AG15 Tests"]:::impl -.->|drive| AG12
```

*Figure: Dependencies between agents. Dashed: alternatives, emulation or passive observation. AG10 and AG11 are orange because they are not connected to an orchestrator.*

## Individual manuals

| ID | Manual |
|---|---|
| AG01 | [Reasoning Agent](Individual_Agent_Manuals/AG01_Reasoning_Agent.md) |
| AG02 | [Task Scheduler](Individual_Agent_Manuals/AG02_Task_Scheduler.md) |
| AG03 | [Robot Agent framework](Individual_Agent_Manuals/AG03_Robot_Agent_Framework.md) |
| AG04 | [AMR subsystem agent (ONIX)](Individual_Agent_Manuals/AG04_AMR_Subsystem_Agent.md) |
| AG05 | [Arm subsystem agent (Dobot Nova 2)](Individual_Agent_Manuals/AG05_Arm_Subsystem_Agent.md) |
| AG06 | [QC conveyor subsystem agent](Individual_Agent_Manuals/AG06_QC_Conveyor_Agent.md) |
| AG07 | [Conveyor PLC firmware (Opta)](Individual_Agent_Manuals/AG07_Conveyor_Opta_Firmware.md) |
| AG08 | [Central Reasoning Agent](Individual_Agent_Manuals/AG08_Central_Reasoning_Agent.md) |
| AG09 | [AMR Agent application](Individual_Agent_Manuals/AG09_AMR_Agent_App.md) |
| AG10 | [Manipulator Agent](Individual_Agent_Manuals/AG10_Manipulator_Agent.md) |
| AG11 | [Nova 2 VLA controller](Individual_Agent_Manuals/AG11_Nova2_VLA_Controller.md) |
| AG12 | [Digital twin engine](Individual_Agent_Manuals/AG12_Digital_Twin_Engine.md) |
| AG13 | [Simulation and mirror GUI](Individual_Agent_Manuals/AG13_Simulation_GUI.md) |
| AG14 | [Recorder and KPI report](Individual_Agent_Manuals/AG14_Recorder_and_Report.md) |
| AG15 | [Test and health tools](Individual_Agent_Manuals/AG15_Test_and_Health_Tools.md) |
| AG16 | [Launcher and operator tools](Individual_Agent_Manuals/AG16_Launcher_and_Operator_Tools.md) |
| AG17 | [Operator mobile app](Individual_Agent_Manuals/AG17_Operator_Mobile_App.md) |

## Components that are not separate agents

| Component | Where documented |
|---|---|
| Unused or variant drivers (`drivers/http_amr.py`, `drivers/inspection.py`, `drivers/mqtt_inspection.py`, `tools/scanner_bridge.py`, `agents/qc_01_scanner.json`, `agents/qc_01_stand_in.json`) | [AG03](Individual_Agent_Manuals/AG03_Robot_Agent_Framework.md), [AG06](Individual_Agent_Manuals/AG06_QC_Conveyor_Agent.md), [Module reference](../04_Source_Code_Reference/Module_Reference.md) |
| Conveyor helper scripts (`conveyor_agent/python/*`: fake camera, TCP test server, MQTT monitor) | [AG07](Individual_Agent_Manuals/AG07_Conveyor_Opta_Firmware.md) |
| ONIX simulator, simulated fleet, conveyor simulator (`tools/`) | [AG16](Individual_Agent_Manuals/AG16_Launcher_and_Operator_Tools.md), [AG15](Individual_Agent_Manuals/AG15_Test_and_Health_Tools.md) |
| Vendor code (`scservo_sdk` in the manipulator repository) | [Module reference](../04_Source_Code_Reference/Module_Reference.md) (status `VENDOR`) |
