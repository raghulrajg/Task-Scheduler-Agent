# 6.2 Communication interfaces of the devices

This page lists **only what the code actually sends and expects** from each device. It is not a vendor specification: no vendor datasheet or protocol document is stored in the repositories, and anything the code does not use is unknown here. The twin emulates exactly these interfaces (see [AG12](../03_Agent_Documentation/Individual_Agent_Manuals/AG12_Digital_Twin_Engine.md)), so a pass in the twin proves agreement with this page, not with the real devices.

## ONIX AMR

Client: [`OnixAPI`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/onix.py#L77-L134) in the TSA driver; the amr-agent's `amr_client.py` uses more of the API.

| Port | Transport | Path / channel | Request (from the code) | Used for |
|---|---|---|---|---|
| 3000 | HTTP | `GET /map/live` | — | live map and its stations (`amr_stations.py pull`) |
| 4000 | WebSocket | `/nav` | `{"api_id": "4002", "free_nav": {"linear_x", "linear_y", "angular_z"}}` | drive to coordinates |
| 4000 | WebSocket | `/nav` | `{"api_id": "4003", "path_nav": {"target_node", "previous_node": "-1"}}` | drive to a map station |
| 4000 | WebSocket | `/nav` | `{"api_id": "4004", "action": "cancel"}` | cancel navigation |
| 7000 | WebSocket | `/status`, channel `7004` | `{"api_id": "7004"}`, then messages `{status: true, data}` | pose, motion, localisation (followed continuously during a move) |
| 7000 | WebSocket | `/status`, channel `7010` | `{"api_id": "7010"}` | error list |
| 4000, 8765, 8900, 2000 | WS / HTTP | `/tele_op`, mission status, sound list, web app | — | amr-agent only ([`amr_client.py` L25–29](https://github.com/raghulrajg/amr-agent/blob/51665d8b7312df199f31b1cc06a8711aaf02ce76/amr_client.py#L25-L29)) |

Every request carries an API key. The driver uses the constant `WEB_APP_API_KEY` in [`drivers/onix.py` L71](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/onix.py#L71) unless the agent config sets `api_key`; the amr-agent has its own constant `API_KEY` (L22). **Both are committed credentials; their values are not reproduced here** (see [Maintenance guide](../11_Developer_Reference/Maintenance_Guide.md#credentials-found-in-the-repositories)).

How the API was learned: from recordings of the vendor web app (`docs/AMR_API_CAPTURE.md`, `tools/har_summary.py`, `tools/api_watch.py`), not from a vendor specification. Unknown: the official API document, rate limits, behaviour on firmware updates.

**Verified arrival** (decision D9): a navigate step is `done` only when the live pose is within `xy_tol`/`yaw_tol` of the station, the robot is stopped and localised, continuously for `settle_s` ([`OnixDriver._follow`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/onix.py#L250-L324)).

## Dobot Nova 2

### TSA arm driver: DobotStudio Pro projects (decision D10)

Client: [`DobotDashboard`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/dobot.py#L88-L135), TCP 29999, one text command per line.

| Command (as sent) | When | Expected reply |
|---|---|---|
| `RequestControl()` | V4.6+ firmware, at start; accepted only while the arm is **disabled** | `0,…` |
| `RobotMode()` | before and during a project | mode number: 1 INIT, 2 BRAKE_OPEN, 3 POWEROFF, 4 DISABLED, 5 ENABLE, 6 BACKDRIVE, 7 RUNNING, 8 SINGLE_MOVE, 9 ERROR, 10 PAUSE, 11 COLLISION ([L75–76](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/dobot.py#L75-L76)) |
| `GetErrorID()` | preflight and on failure | alarm list |
| `EnableRobot(…)` | only with `auto_enable` | `0,…` |
| `GetAngle()` | travel-pose check | six joint angles |
| `SetOutputInt(addr, 0)` → `RunScript(<project>)` | start a pick or place | `0,…`; a rejection fails the step |
| `GetOutputInt(addr)` | while the project runs | **1 = success, 2 = failure** (the project's result contract) |
| `Stop()`, `StopScript()` | cancel | — |

A project counts as done only if the mode returns to ENABLE, the output register reads 1, and the arm is in `travel_joints`. The five project names expected by `agents/robot_01_arm.json` (`pick_manufacturing_1`, `place_conveyor_entry`, `pick_conveyor_exit`, `place_package_area`, `place_waste_area`) **do not exist yet** on the controller (knowledge base file 08, blocker C6).

### Manipulator agent and VLA controller: direct motion

Both send motion commands (`MovJ`, `MovL`; the VLA controller also streams `ServoJ`) on port 29999 themselves ([`DobotTCP`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/dobot_tcp.py), VLA `nova2_vla/robot/`). The VLA controller can parse the 30004 real-time feedback (1440-byte frames every 8 ms), but `config/cell.yaml` disables it. Open question: the controller IP and firmware version of the real arm (see [Unresolved questions](../13_Appendices/Unresolved_Questions.md)).

## Conveyor: Opta ↔ camera ↔ broker

Source: Opta deploy sketches (FW 3.0), [`opta_deploy_tcp_client_mqtt.ino`](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino) and the `tcp_server` variant.

| Link | Detail | Source line |
|---|---|---|
| Camera TCP | port 8000 (`CAMERA_PORT`). Client sketch: the Opta connects to the camera (SCMVS "TCP Server"). Server sketch: the camera (SCMVS "TCP Client") connects to the Opta at `<Opta address>:8000` | [L92–93](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L92-L93), [L135](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L135) |
| Trigger | `TRIGGER_NONE` (default, camera triggers itself) or `TRIGGER_TCP` (the Opta sends `CAMERA_TRIGGER_STRING`; recommended by the commissioning guide) | [L186–189](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L186-L189) |
| Camera message | `x;y;theta;result` (comma format also accepted); result `OK`/`NG`; an unknown result or malformed message counts as **NG** (`UNKNOWN_RESULT_IS_NG = true`) | [`parseCameraMessage`](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L618), L200–202 |
| Timing | debounce 20 ms, start delay 500 ms, settle 400 ms, S1→S2 15 s, result 10 s, S2→S3 15 s, motor off ≥ 300 ms | L204–213 |
| MQTT out | topic `autonomous/product/Transformation`, QoS 0, queue of 16 messages, payload `{"x","y","theta","result","valid","cycle","raw"}` | [`publishResult`](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L991) |
| MQTT in | none: the sketches subscribe to nothing | — |
| USB serial | 115200 baud; `PING`, `STATUS`, `RESET`, `START`, `STOP`, `SIM x;y;θ;result;`, `TRIG`, `RECONNECT`, `CLEAR`, `VERSION`, `HELP` | [`processCommand`](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L1151), conveyor README L35, L139 |
| Faults | `S2_TIMEOUT`, `RESULT_TIMEOUT`, `S3_TIMEOUT`, `S3_UNEXPECTED`, `ESTOP`, `DRIVE_FAULT` | [AG07](../03_Agent_Documentation/Individual_Agent_Manuals/AG07_Conveyor_Opta_Firmware.md) |

The Opta sends **no request id**, so the conveyor driver matches a verdict to a part by time: the first unused verdict after `not_before`, within `lookback_s` (30 s), with ambiguity treated as failure (decision D8).

The Wi-Fi network name and password and the broker login are **compiled into the sketches**; their values are not reproduced here.

## Gripper (manipulator agent)

[`FeetechGripper`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/gripper.py): RS-485 serial bus servo via the vendored `scservo_sdk`, 1 000 000 baud; defaults port `/dev/ttyUSB1`, servo id 21, open 2048 / closed 3052 raw counts, torque limit 300. The defaults come from another project's settings file (comment in [`gripper.py` L32–35](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/gripper.py#L32-L35)) and are `[UNVERIFIED]` for this cell. On Linux the user needs access to the serial device (usually the `dialout` group).

## Vision PC (manipulator agent)

MQTT only: `manipulator/ready` in, `manipulator/object_pose` out (a 4×4 camera-to-object transform). The RealSense camera is attached by USB to the vision PC. Hand-eye calibration values are not in the repositories in a form this manual could verify.

## Interface gaps

| Gap | Effect | Where tracked |
|---|---|---|
| No vendor API documents for ONIX, Dobot V4, SC3000 | interfaces known only from the code and recordings | [Unresolved questions](../13_Appendices/Unresolved_Questions.md) |
| Dobot output registers without a fieldbus: unconfirmed | if they do not work, the project result contract must change (the guide suggests a spare DO or Modbus) | commissioning guide §5 step 4 |
| Opta Wi-Fi reach to the broker: unconfirmed | no verdicts reach the scheduler; QC fails closed | known issue 4 |
| No request id from the Opta | verdict matching by time; an Opta outage can make the next job `ambiguous` | decision D8 |
| S3 signal not available to the arm | `pick_conveyor_exit` cannot wait safely for the part | commissioning guide §5 step 2 |
