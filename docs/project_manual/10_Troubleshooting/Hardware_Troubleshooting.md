# 10.4 Hardware troubleshooting

> **No physical device was available while this manual was written.** Nothing on this page has been run against hardware, so every row is `NEEDS-HW`. A fix is `FROM-DOCS` where a README or [COMMISSIONING.md](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/docs/COMMISSIONING.md) gives it, and `SUGGESTION` otherwise. Device addresses and credentials are never printed here: they are in each machine's `.env` and in the Opta sketch that is uploaded.

> **Safety.** The scheduler is not part of the safety function ([COMMISSIONING L15–18](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/docs/COMMISSIONING.md?plain=1#L15-L18)). Before any step that moves a machine, someone stands at the e-stop. The hardware interlock between arm and base and one e-stop chain for both machines are required ([L19–32](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/docs/COMMISSIONING.md?plain=1#L19-L32)). The knowledge base has no record that this wiring exists; see [Missing specifications](#missing-specifications).

## Order of checks

Narrow a hardware fault down one layer at a time, in the order of COMMISSIONING §4–§7. Each layer has to work before the next one is tried.

```mermaid
flowchart LR
    A["1. Device alone<br/>vendor tool: ONIX web app,<br/>DobotStudio Pro, Opta Serial Monitor"] --> B["2. Network and broker<br/>python3 launch.py check robot_01"]
    B --> C["3. Agent alone, read-only<br/>robot_agent.py --config ... --check"]
    C --> D["4. One action<br/>robot_agent.py --config ... --run ...<br/>(the machine moves)"]
    D --> E["5. TEST mode with --hardware"]
    E --> F["6. REAL mode,<br/>someone at the e-stop"]
    class A,D,E,F hw
    class B,C impl
    classDef hw fill:#e3eefc,stroke:#1c4fa0,stroke-width:2px,color:#0d2a5c
    classDef impl fill:#e6f4ea,stroke:#1e7b34,color:#0b3d1a
```

*Figure: Order of hardware checks, taken from [COMMISSIONING §4–§7](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/docs/COMMISSIONING.md?plain=1#L98-L262) and KB 05 §7. Blue steps need the physical device.*

| Step | Command | Where | Source |
|---|---|---|---|
| Preflight: broker, Ollama, configuration, robot state | `python3 launch.py check robot_01` | central server or robot PC | `FROM-DOCS` ([launch.py L412–413](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/launch.py#L412-L413)) |
| AMR, read-only: pose, localization, `at_location` | `venv/bin/python robot_agent.py --config agents/robot_01_amr.json --check` | robot PC | `FROM-DOCS` ([COMMISSIONING L123](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/docs/COMMISSIONING.md?plain=1#L123)) `NEEDS-HW` |
| AMR, one drive (**the robot moves**) | `venv/bin/python robot_agent.py --config agents/robot_01_amr.json --run navigate manufacturing_1` | robot PC | `FROM-DOCS` ([L127](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/docs/COMMISSIONING.md?plain=1#L127)) `NEEDS-HW` |
| Arm: mode, alarms, joints | `venv/bin/python tools/dobot_console.py --host <ip> "RobotMode()" "GetErrorID()" "GetAngle()"` | robot PC | `FROM-DOCS` ([L191](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/docs/COMMISSIONING.md?plain=1#L191)) `NEEDS-HW` |
| Arm, read-only agent check | `venv/bin/python robot_agent.py --config agents/robot_01_arm.json --check` | robot PC | `FROM-DOCS` ([L192](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/docs/COMMISSIONING.md?plain=1#L192)) `NEEDS-HW` |
| QC, one inspection (a part must run through) | `venv/bin/python robot_agent.py --config agents/qc_01_conveyor.json --run quality_check quality_station` | central server | `FROM-DOCS` ([L220–223](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/docs/COMMISSIONING.md?plain=1#L220-L223)) `NEEDS-HW` |
| Opta verdicts on the broker | `mosquitto_sub -h <broker> -u <user> -P <password> -t autonomous/product/Transformation -v` | central server | `FROM-DOCS` ([L218](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/docs/COMMISSIONING.md?plain=1#L218)) `NEEDS-HW` |

## Opta conveyor (AG07)

The deploy sketch is `arduino/opta_deploy_tcp_client_mqtt` in the conveyor repository, firmware `OPTA-CONVEYOR 3.0` ([L127](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L127)). Its state machine is drawn in [State machine diagrams](../09_Graphical_Manual/State_Machine_Diagrams.md). The conveyor README says the sketches are **not yet tested on real hardware** ([README L236](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/README.md?plain=1#L236)).

### Faults and how to clear them

The Opta keeps the **first** fault and ignores later ones until a reset ([L441–447](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L441-L447)). A fault shows as OUTPUT 2 and the red LED **steady**. Blinking means a stop or a warning: stop, camera offline, exit blocked, Ethernet link down ([README L93–97](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/README.md?plain=1#L93-L97)).

| Fault (Serial Monitor) | Detail text | Raised at | Typical cause | Clears with |
|---|---|---|---|---|
| `S3_UNEXPECTED` | `S3 active before S2 - check S2 sensor` | [L487](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L487) | S2 sensor missed the part, or a part was put in at S3 | RESET |
| `S2_TIMEOUT` | `object did not reach S2 (jam / sensor / drive)` | [L488](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L488) | jam, sensor or drive | RESET |
| `RESULT_TIMEOUT` | `camera connected but sent no result` or `camera not connected` | [L498](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L498) | no camera result within `RESULT_TIMEOUT_MS` (10 s, [README L212](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/README.md?plain=1#L212)) | RESET (it also reconnects the camera, [L454](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L454)) |
| `S3_TIMEOUT` | `object did not reach S3 (jam / sensor / drive)` | [L508](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L508) | not at S3 within `TRAVEL_TO_EXIT_TIMEOUT_MS` (15 s, [README L213](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/README.md?plain=1#L213)) | RESET |
| `ESTOP` | `E-stop input open (I4)` | [L525](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L525) | e-stop pressed, or I4 not wired while `USE_ESTOP_INPUT = true` | release the e-stop, then RESET |
| `DRIVE_FAULT` | `ATV12 fault relay open (I5) - check drive display` | [L526](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L526) | drive fault (only if `USE_DRIVE_OK_INPUT = true`; it is `false`) | clear the drive, then RESET |

RESET comes from three places:

- the **USER button**: STOP while running, RESET when stopped or faulted ([L1252–1256](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L1252-L1256));
- `RESET` or `START` typed in the Serial Monitor at 115200 baud ([L1163–1164](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L1163-L1164), [README L35](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/README.md?plain=1#L35), [L137](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/README.md?plain=1#L137));
- a push button on I6, when `USE_EXT_RESET = true` ([L1257](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L1257)).

A reset is refused with `ERR reset refused: E-stop still active` or `ERR reset refused: drive still in fault` while the input is still open ([L451–452](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L451-L452)).

> **The Opta takes no commands over MQTT in firmware 3.0.** Commands come only from USB serial, the USER button and I6 ([L1105–1107](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L1105-L1107), [L1252–1257](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L1252-L1257)); the sketch subscribes to nothing. `fleetctl reset qc_01` clears the **scheduler's** record of `qc_01`. It does not reset the Opta. After a conveyor fault, do both, in this order: clear the belt, RESET the Opta, check `STATUS` shows `mqtt=1 mqtt_queue=0`, then `python3 tools/fleetctl.py reset qc_01` ([COMMISSIONING L233–238](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/docs/COMMISSIONING.md?plain=1#L233-L238)).

### Symptoms

| Symptom | Check | Source | Fix status |
|---|---|---|---|
| Opta in `ESTOP` fault right after power-on, and RESET is refused | Is the e-stop really pressed? If not: `USE_ESTOP_INPUT = true` ([L174](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L174)) says "true only if I4 is wired", and the I4 wiring is not documented | sketch L174, L525 | `SUGGESTION`: resolve the wiring. Do not set the flag to `false` just to get past the fault; that removes the e-stop input ([Unresolved questions](../13_Appendices/Unresolved_Questions.md)) |
| `connect ... failed` repeating (client mode) | camera address and port, camera set to TCP Server in SCMVS, cable, the Opta's subnet mask | [conveyor README L220](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/README.md?plain=1#L220) | `FROM-DOCS` |
| No `connected from` (server mode) | the camera's TCP Client target is the Opta, port 8000 | [L221](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/README.md?plain=1#L221) | `FROM-DOCS` |
| `FAULT RESULT_TIMEOUT` | the camera is not sending, or its result arrived before the part settled: use `TRIGGER_TCP`. RESET also reconnects the camera link | [L222](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/README.md?plain=1#L222) | `FROM-DOCS` |
| `RESULT NG - not x;y;theta;result` | see what the camera really sends: `SNIFF_ONLY = true` in `opta_tcp_client_test` | [L223](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/README.md?plain=1#L223), [L164](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/README.md?plain=1#L164) | `FROM-DOCS` |
| `MQTT WiFi connect failed` | Wi-Fi credentials in the sketch; the Opta's Wi-Fi firmware (run the *WiFiFirmwareUpdater* example once if needed) | [L224](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/README.md?plain=1#L224) | `FROM-DOCS` |
| `MQTT connect ... failed (error -2)` | the broker is not reachable from the Wi-Fi (IP route, firewall). That the Opta's Wi-Fi reaches the plant broker has never been confirmed (KB 05 §6) | [L225](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/README.md?plain=1#L225) | `FROM-DOCS` |
| `MQTT connect ... failed (error 4 or 5)` | user name, password, broker ACL | [L226](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/README.md?plain=1#L226) | `FROM-DOCS` |
| The part stops past the camera | lower the ATV12 `dEC` (deceleration), move S2 earlier | [L227](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/README.md?plain=1#L227) | `FROM-DOCS` |
| A PC script and the Opta cannot both read the camera | the camera accepts one client only; use the Opta's MQTT data instead | [L228](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/README.md?plain=1#L228) | `FROM-DOCS` |
| The Task Scheduler reports `no conveyor result on … within 60s` | see the flowchart below | [TSA README L804](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/README.md?plain=1#L804) | `FROM-DOCS` |
| The Opta hangs and does not recover | `USE_WATCHDOG` is `false`; the README says to enable it after commissioning | [README L214](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/README.md?plain=1#L214) | `FROM-DOCS` |

```mermaid
flowchart TD
    A["TSA: no conveyor result within 60 s"] --> B{"Opta Serial Monitor:<br/>STATUS"}
    B -->|"state FAULT"| C["Read the fault name,<br/>fix the cause, RESET"]
    B -->|"mqtt=0"| D["Wi-Fi or broker:<br/>MQTT error code on the Serial Monitor"]
    B -->|"camera=0"| E["Camera link:<br/>SCMVS mode, address, cable"]
    B -->|"mqtt=1, camera=1"| F{"mosquitto_sub on the<br/>verdict topic: messages?"}
    F -->|"none"| G["Topic or broker differ:<br/>MQTT_TOPIC in the sketch vs<br/>result_topic in qc_01_conveyor.json"]
    F -->|"yes, but late"| H["Timing: timeout_s and exit_travel_s<br/>vs site.json quality_check (90 s)"]
    class A impl
    class B,C,D,E,F,G,H hw
    classDef impl fill:#e6f4ea,stroke:#1e7b34,color:#0b3d1a
    classDef hw fill:#e3eefc,stroke:#1c4fa0,stroke-width:2px,color:#0d2a5c
```

*Figure: Diagnosing a missing conveyor verdict. `STATUS` fields (`state=`, `fault=`, `camera=`, `mqtt=`, `mqtt_queue=`) from [sketch L1130–1137](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L1130-L1137); topic and timing rules from [COMMISSIONING L212–228](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/docs/COMMISSIONING.md?plain=1#L212-L228). Not run on hardware.*

## ONIX mobile base (AG04)

The driver's messages are in [Agent troubleshooting, AG04](Agent_Troubleshooting.md#ag04-amr-subsystem-agent-onix). Hardware-only points:

| Problem | Check | Source | Fix status |
|---|---|---|---|
| `cannot reach ONIX at …` | the agent PC must be on the robot's network: TCP 3000, 4000, 7000 | [COMMISSIONING L49–50](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/docs/COMMISSIONING.md?plain=1#L49-L50), [TSA README L803](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/README.md?plain=1#L803) | `FROM-DOCS` |
| Jobs rejected: `no mobile base has coordinates for […]` | three of five locations have no pose (E01) | [Common errors](Common_Errors.md) | `FROM-DOCS`: teach them with `tools/amr_stations.py teach <location>` (the robot must stand there, [COMMISSIONING L109](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/docs/COMMISSIONING.md?plain=1#L109)) |
| The arm refuses: `interlock: base 'amr' is not at '<zone>'` | the base moved, lost localization, or `stations.json` changed since it arrived | [TSA README L799](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/README.md?plain=1#L799) | `FROM-DOCS`: `python3 tools/amr_stations.py where` |
| E-stop | release on the robot, then `reset_robot` | [AG04](Agent_Troubleshooting.md#ag04-amr-subsystem-agent-onix) | `TESTED-SIM` only |

## Dobot Nova 2 arm (AG05)

| Problem | Check | Source | Fix status |
|---|---|---|---|
| The agent restarts in a loop at start-up | `travel_joints` is still the placeholder text | [agents/robot_01_arm.json](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/agents/robot_01_arm.json), [dobot.py L162–165](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/dobot.py#L162-L165) | `FROM-DOCS`: read the tucked-in pose with `GetAngle()` and fill it in |
| A project never starts | the five DobotStudio Pro projects named in the config do not exist on the controller yet (KB C6, `BLOCKED`) | [dobot.py L249–251](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/dobot.py#L249-L251) | `NEEDS-HW` |
| Results are not read | whether the bus output registers work without a fieldbus is unknown; `--check` reports `result_channel` | KB 05 §6 | `NEEDS-HW` |
| Commands refused after `RequestControl` | start the agent with the arm disabled, or switch DobotStudio Pro to TCP mode | [dobot.py L195–208](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/dobot.py#L195-L208) | `FROM-DOCS` |

## Manipulator Agent gripper (AG10)

| Problem | Check | Source | Fix status |
|---|---|---|---|
| `error: gripper: …` at start-up | the gripper's serial port exists (`ls -l /dev/ttyUSB*`) and the user is in the `dialout` group | [manipulator README L92–93](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/README.md?plain=1#L92-L93), [pick_runner.py L399](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/pick_runner.py#L399) | `FROM-DOCS` |
| `the kinematic model is … mm off the controller's own pose` | the tool offset and DH model; the limit is 3 mm | [pick_runner.py L144](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/pick_runner.py#L144), [L172](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/pick_runner.py#L172) | `NEEDS-HW` |

## Missing specifications

These are not documented anywhere in the repositories or the knowledge base (KB 05 §6). This manual does not fill them in, and nothing should be assumed about them.

| Topic | What is missing |
|---|---|
| Datasheets | ONIX AMR (payload, speed, footprint, battery), Nova 2 (payload, reach), Feetech gripper (model, stroke), SC3000 camera (resolution, lens, field of view), ATV12 motor rating, belt length and speed, sensor part numbers |
| Belt timing | Real belt geometry and S2→S3 travel time. The twin assumes 1.10 m at 0.15 m/s, and `exit_travel_s = 8` is a placeholder margin |
| Poses | `package_area`, `waste_area`, `rest_position` |
| Station identity | Whether LM1 and LM2 are really `manufacturing_1` and `quality_station` |
| Dobot | Controller address in the cell; whether the bus output registers work without a fieldbus |
| Opta network | Whether the Opta's Wi-Fi reaches the plant broker |
| Arm calibration | Hand-eye calibration, wrist-camera mount, gripper TCP for the TSA driver (DobotStudio projects hold these) |
| LLM server | GPU of the Ollama server |
| **Safety wiring** | E-stop chain, hardware interlock between arm and base, and the Opta inputs I4 (e-stop), I5 (drive OK), I6 (reset). No record that any of it exists |

All of these are listed in [Unresolved questions](../13_Appendices/Unresolved_Questions.md).
