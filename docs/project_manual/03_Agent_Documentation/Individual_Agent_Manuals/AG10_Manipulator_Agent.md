# AG10 — Manipulator Agent (vision-guided pick on the Dobot Nova 2)

| Item | Value |
|---|---|
| Kind | Stand-alone pick program in two parts: the **arm side** ([`pick_runner.py`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/pick_runner.py)) and the **vision side** ([`foundationpose_mqtt.py`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/foundationpose_mqtt.py)), linked by three MQTT topics. Plus offline kinematics, planning and simulation tools. |
| Repository | manipulator-agent @ `ca758da` (main), 29 source files, 7,976 lines; `scservo_sdk/` is Feetech's SDK, vendored unchanged. Branch `digital-twin` (+10 commits) is not merged. |
| Runs on | Arm PC (next to the Dobot controller, USB-RS485 to the gripper) and vision PC (RealSense camera, YOLO, SAM, FoundationPose; GPU). |
| Devices | Dobot Nova 2 controller, TCP/IP V4 port 29999 ([`dobot_tcp.py`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/dobot_tcp.py#L91-L92)); Feetech SMS/STS gripper servo over RS485, 1,000,000 baud default ([`gripper.py` L52](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/gripper.py#L52)); Intel RealSense camera. |
| Relation to the scheduler | **None at the moment.** It does not use `robots/<id>/<sub>/*`. The scheduler's arm agent ([AG05](AG05_Arm_Subsystem_Agent.md)) drives the same controller through stored Dobot projects. Do not run both against one controller at the same time. |
| Status | `IMPLEMENTED` `NEEDS-HW-VALIDATION`. Offline tests and the fake-hardware demo pass here (`VERIFIED`). The README's checklist before the first real pick ([README L485](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/README.md?plain=1#L485)) has not been confirmed as done. |

## A. Overview

**Purpose.** Pick an object (the tomato demonstrator) that the camera localises in 6-DoF, with every waypoint checked to stay above the table, and verify each move by measurement before the gripper acts ([README L58–100](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/README.md?plain=1#L58-L100)).

**Kinematic core.** [`manipulator_kinematics.py`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/manipulator_kinematics.py) holds three DH tables (flange, tool tip, wrist camera; three offsets corrected, [README L202](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/README.md?plain=1#L202)), the servo ↔ model joint map, forward kinematics and closed-form IK with up to 8 solutions. [`manipulator_agent.py`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/manipulator_agent.py) builds a top-down pick plan (pre-grasp → descend → grasp → lift); [`pick_from_pose.py`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/pick_from_pose.py) uses the full FoundationPose orientation.

```mermaid
flowchart LR
    classDef impl fill:#e6f4ea,stroke:#1e7b34,color:#0b3d1a
    classDef hw fill:#e3eefc,stroke:#1c4fa0,stroke-width:2px,color:#0d2a5c
    classDef ext fill:#e3eefc,stroke:#1c4fa0,color:#0d2a5c
    subgraph VPC["Vision PC"]
      CAM["RealSense"]:::hw --> FP["foundationpose_mqtt.py<br/>YOLO + SAM + FoundationPose<br/>PoseGate 2.5 s"]:::impl
    end
    subgraph APC["Arm PC"]
      PR["pick_runner.PickRunner"]:::impl --> KIN["manipulator_kinematics<br/>FK / IK / table check"]:::impl
      PR --> DT["dobot_tcp.DobotTCP"]:::impl
      PR --> GR["gripper.FeetechGripper"]:::impl
    end
    PR -->|"manipulator/ready"| BR["MQTT broker"]:::ext -->|"manipulator/ready"| FP
    FP -->|"manipulator/object_pose<br/>T_camera_object"| BR --> PR
    PR -->|"manipulator/status"| BR
    DT -->|"TCP 29999<br/>MovJ / MovL / GetAngle / GetPose"| CTRL["Dobot Nova 2 controller"]:::hw
    GR -->|"RS485 /dev/ttyUSB*"| GRIP["Feetech gripper servo"]:::hw
```

*Figure: Manipulator Agent deployment, from the README diagram ([L60–66](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/README.md?plain=1#L60-L66)).*

**Dependencies.** `numpy` (kinematics), `paho-mqtt` (MQTT), `pyserial` (gripper), `matplotlib` (simulation) ([README L31](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/README.md?plain=1#L31)). The vision side additionally needs the FoundationPose environment of the vision PC, which is not in this repository.

## B. Source mapping

| Element | Purpose |
|---|---|
| [`mqtt_link.py`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/mqtt_link.py): topics [L32–34](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/mqtt_link.py#L32-L34), `SETTLE_SECONDS` 2.5, `SETTLE_MOVE` 0.01 m, `RESEND_MAX_AGE` 10 s ([L36–38](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/mqtt_link.py#L36-L38)) | Shared by both sides |
| [`ready_message`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/mqtt_link.py#L56), [`parse_ready`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/mqtt_link.py#L63), [`pose_message`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/mqtt_link.py#L77), [`parse_pose_message`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/mqtt_link.py#L95) | Message builders and validators |
| [`PoseGate`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/mqtt_link.py#L123) | ready → found → still for 2.5 s → send once |
| [`MqttLink`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/mqtt_link.py#L186), [`LocalBus`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/mqtt_link.py#L245) | paho client; in-process bus for dry runs and tests |
| [`PickRunner`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/pick_runner.py#L141): [`check_model`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/pick_runner.py#L162), [`startup`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/pick_runner.py#L200), [`wait_pose`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/pick_runner.py#L225), [`cycle`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/pick_runner.py#L251), [`at_target`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/pick_runner.py#L175) | The real-time pick; `READY_REPEAT_S` 5 s, `ROT_TOL_DEG` 1° ([L65–66](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/pick_runner.py#L65-L66)) |
| [`plan_moves`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/pick_runner.py#L107), [`table_from_message`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/pick_runner.py#L96), [`start_fake_vision`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/pick_runner.py#L303), [`main`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/pick_runner.py#L324) | Planning, dry-run vision, CLI |
| [`DobotTCP`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/dobot_tcp.py#L91): [`send`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/dobot_tcp.py#L117), [`enable`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/dobot_tcp.py#L153), [`robot_mode`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/dobot_tcp.py#L167), [`get_angle`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/dobot_tcp.py#L174), [`get_pose`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/dobot_tcp.py#L178), [`stop`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/dobot_tcp.py#L198), [`mov_j`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/dobot_tcp.py#L203), [`mov_l`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/dobot_tcp.py#L207), [`wait_motion`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/dobot_tcp.py#L212) | Controller V4 client; robot modes [L36–49](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/dobot_tcp.py#L36-L49) (5 = enabled and idle, 9 = alarm, 11 = collision) |
| [`FeetechGripper`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/gripper.py#L50), [`FakeGripper`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/gripper.py#L158), pairs `LEFT`/`RIGHT` ([L34–35](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/gripper.py#L34-L35)) | Gripper: left arm (first controller address) ID 21 on `/dev/ttyUSB1`, right arm (second controller address) ID 22 on `/dev/ttyUSB0`; torque limit 300 |
| [`FakeDobot`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/fake_dobot.py#L39) | Fake Nova 2 controller on localhost for dry runs and tests |
| [`foundationpose_mqtt.main`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/foundationpose_mqtt.py#L827) | Vision loop: idle until ready, detect, track, wait 2.5 s still, publish once |
| [`simulate_pick.py`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/simulate_pick.py), [`fk_from_joints.py`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/fk_from_joints.py), [`ik_from_pose.py`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/ik_from_pose.py) | Offline tools (3D simulation, FK, IK) |
| `Helpers scripts/` | The owner's original scripts, kept for reference |

<!-- BEGIN GENERATED: functions MANIP:mqtt_link.py,MANIP:pick_runner.py,MANIP:dobot_tcp.py,MANIP:gripper.py,MANIP:manipulator_agent.py,MANIP:manipulator_kinematics.py,MANIP:fake_dobot.py -->
#### `mqtt_link.py`

272 lines · 4 classes, 18 methods, 5 functions · [source at ca758da](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/mqtt_link.py) · agents: [AG10](AG10_Manipulator_Agent.md) · status: Implemented · needs hardware validation

> The MQTT side of the pick, shared by the vision PC (foundationpose_mqtt.py) and the arm (pick_runner.py). Copy this file next to foundationpose_mqtt.py.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| **class `MessageError`** | [41–42](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/mqtt_link.py#L41-L42) | bases: ValueError |  |  |  |  |
| `_check_request_id` | [45–49](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/mqtt_link.py#L45-L49) | `(msg, text)` |  |  | `MessageError` |  |
| `ready_message` | [56–60](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/mqtt_link.py#L56-L60) | `(request_id, joints=None)` |  |  |  |  |
| `parse_ready` | [63–74](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/mqtt_link.py#L63-L74) | `(payload)` |  | A ready message -&gt; dict with request_id (None for a plain 'ready'). | `MessageError`, `_check_request_id` |  |
| `pose_message` | [77–92](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/mqtt_link.py#L77-L92) | `(T_camera_object, request_id=None, object_name='object', origin='center', diameter=None...)` |  | FoundationPose 4x4 (camera optical frame, meters) -&gt; JSON-ready dict. |  |  |
| `parse_pose_message` | [95–116](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/mqtt_link.py#L95-L116) | `(payload)` |  | JSON from MQTT_POSE_TOPIC -&gt; dict whose "T_camera_object" is a checked 4x4 numpy pose (rotation snapped to the nearest exact one). | `MessageError`, `_check_request_id` |  |
| **class `PoseGate`** | [123–179](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/mqtt_link.py#L123-L179) |  |  | arm(request_id) when a ready message arrives. |  |  |
| `PoseGate.__init__` | [131–136](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/mqtt_link.py#L131-L136) | `(settle_s=SETTLE_SECONDS, max_move=SETTLE_MOVE)` |  |  |  |  |
| `PoseGate.arm` | [138–148](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/mqtt_link.py#L138-L148) | `(request_id=None)` |  | Start looking for request_id. |  |  |
| `PoseGate.restart` | [150–151](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/mqtt_link.py#L150-L151) | `()` |  |  |  |  |
| `PoseGate.forget` | [153–156](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/mqtt_link.py#L153-L156) | `(request_id)` |  | Treat request_id as never answered (its pose is too old to send again), so arm() takes it for a fresh detection. |  |  |
| `PoseGate.remaining` | [158–162](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/mqtt_link.py#L158-L162) | `(now)` |  | Seconds still to wait, None while no pose is being timed. |  |  |
| `PoseGate.update` | [164–179](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/mqtt_link.py#L164-L179) | `(pose_matrix, now)` |  |  | `PoseGate.restart` |  |
| **class `MqttLink`** | [186–242](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/mqtt_link.py#L186-L242) |  |  | paho-mqtt client: subscribe(topic) gives a queue.Queue of payloads (bytes), publish(topic, dict_or_text) sends JSON. |  |  |
| `MqttLink.__init__` | [191–207](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/mqtt_link.py#L191-L207) | `(client_id, host=None, port=None, username=None, password=…)` |  |  |  |  |
| `MqttLink._on_connect` | [209–215](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/mqtt_link.py#L209-L215) | `(client, userdata, flags, rc, properties=None)` |  |  |  | `subscribe topic` |
| `MqttLink._on_message` | [217–220](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/mqtt_link.py#L217-L220) | `(client, userdata, msg)` |  |  |  |  |
| `MqttLink.connect` | [222–228](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/mqtt_link.py#L222-L228) | `(timeout=10.0)` |  |  | `MqttLink.close` |  |
| `MqttLink.subscribe` | [230–234](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/mqtt_link.py#L230-L234) | `(topic)` |  |  |  | `subscribe topic` |
| `MqttLink.publish` | [236–238](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/mqtt_link.py#L236-L238) | `(topic, payload)` |  |  |  | `publish topic` |
| `MqttLink.close` | [240–242](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/mqtt_link.py#L240-L242) | `()` |  |  |  |  |
| **class `LocalBus`** | [245–272](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/mqtt_link.py#L245-L272) |  |  | In-process stand-in for MqttLink (tests, dry runs): same subscribe / publish, delivered at once to every subscriber of the topic. |  |  |
| `LocalBus.__init__` | [249–252](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/mqtt_link.py#L249-L252) | `()` |  |  |  |  |
| `LocalBus.connect` | [254–255](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/mqtt_link.py#L254-L255) | `(timeout=None)` |  |  |  |  |
| `LocalBus.subscribe` | [257–261](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/mqtt_link.py#L257-L261) | `(topic)` |  |  |  |  |
| `LocalBus.publish` | [263–269](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/mqtt_link.py#L263-L269) | `(topic, payload)` |  |  |  |  |
| `LocalBus.close` | [271–272](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/mqtt_link.py#L271-L272) | `()` |  |  |  |  |

#### `pick_runner.py`

444 lines · 3 classes, 10 methods, 6 functions · [source at ca758da](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/pick_runner.py) · agents: [AG10](AG10_Manipulator_Agent.md) · status: Implemented · needs hardware validation

> The pick on the real arm: MQTT to the vision PC (foundationpose_mqtt.py), TCP to the Dobot controller (dobot_tcp.py), RS485 to the Feetech gripper (gripper.py). The controller plans every motion itself; this only sends the joint targets the IK chose and checks each one is reached before going on.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| **class `PickFailed`** | [69–70](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/pick_runner.py#L69-L70) | bases: RuntimeError |  | This pick did not work, but the arm is back home and safe. |  |  |
| **class `Move`** `@dataclass` | [74–79](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/pick_runner.py#L74-L79) |  |  |  |  |  |
| `tool_error` | [82–88](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/pick_runner.py#L82-L88) | `(servo_deg, T_target)` |  | (position error [m], rotation error [deg]) of the tool tip at these joints against T_target. | `manipulator_kinematics.py:fk` |  |
| `_yaw` | [91–93](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/pick_runner.py#L91-L93) | `(T)` |  | Heading of a frame's x axis about the base z [rad]. |  |  |
| `table_from_message` | [96–104](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/pick_runner.py#L96-L104) | `(msg, T_base_object)` |  | Table height from the object: it rests on the table. | `manipulator_kinematics.py:IKError` |  |
| `plan_moves` | [107–138](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/pick_runner.py#L107-L138) | `(agent, T_camera_object, q_detect, home, place_xy=None)` |  | Every move of one pick (and place), checked against the table before the arm moves. | `Move`, `manipulator_agent.py:plan_place`, `manipulator_kinematics.py:IKError`, `manipulator_kinematics.py:fk` |  |
| **class `PickRunner`** | [141–300](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/pick_runner.py#L141-L300) |  |  |  |  |  |
| `PickRunner.__init__` | [142–154](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/pick_runner.py#L142-L154) | `(robot, gripper, link, home=None, table_z=None, place_xy=None, agent_options=None, spee...)` |  |  |  | `subscribe POSE_TOPIC` |
| `PickRunner.status` | [156–159](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/pick_runner.py#L156-L159) | `(state, detail='')` |  |  |  | `publish STATUS_TOPIC` |
| `PickRunner.check_model` | [162–173](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/pick_runner.py#L162-L173) | `()` |  | The controller's flange position (GetPose, tool 0) must match the FK of its joints, or the IK would send the arm somewhere else. | `manipulator_kinematics.py:fk`, `dobot_tcp.py:DobotError` |  |
| `PickRunner.at_target` | [175–186](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/pick_runner.py#L175-L186) | `(move)` |  | Measure before using the gripper: the joints (FK) and the controller's flange position (GetPose) must both be at the target. | `tool_error`, `dobot_tcp.py:DobotError` |  |
| `PickRunner._reached` | [188–192](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/pick_runner.py#L188-L192) | `(T_target)` |  |  | `tool_error` |  |
| `PickRunner.move` | [194–197](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/pick_runner.py#L194-L197) | `(m)` |  |  | `PickRunner._reached` |  |
| `PickRunner.startup` | [200–220](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/pick_runner.py#L200-L220) | `()` |  |  | `PickRunner.check_model`, `manipulator_agent.py:ManipulatorAgent`, `PickRunner._agent_kwargs`, `manipulator_kinematics.py:IKError`, `PickRunner.move`, `Move`, `manipulator_kinematics.py:fk` |  |
| `PickRunner._agent_kwargs` | [222–223](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/pick_runner.py#L222-L223) | `()` |  |  |  |  |
| `PickRunner.wait_pose` | [225–249](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/pick_runner.py#L225-L249) | `(joints)` |  | Publish ready and wait for the pose answering it. | `mqtt_link.py:ready_message`, `PickRunner.status`, `PickFailed`, `mqtt_link.py:parse_pose_message` | `publish READY_TOPIC` |
| `PickRunner.cycle` | [251–300](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/pick_runner.py#L251-L300) | `()` |  | One detect -&gt; pick (-&gt; place) -&gt; home. | `dobot_tcp.py:DobotError`, `PickRunner.wait_pose`, `manipulator_kinematics.py:fk`, `table_from_message`, `PickRunner._agent_kwargs`, `_yaw`, `manipulator_agent.py:ManipulatorAgent`, `plan_moves` (+4) |  |
| `start_fake_vision` | [303–318](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/pick_runner.py#L303-L318) | `(bus, T_camera_object, diameter=0.06, delay=0.2)` |  | Answer every ready on the bus with this pose (for --fake-vision). | `mqtt_link.py:parse_ready`, `mqtt_link.py:pose_message` | `publish POSE_TOPIC`<br>`subscribe READY_TOPIC` |
| `main` | [324–440](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/pick_runner.py#L324-L440) | `()` |  |  | `manipulator_kinematics.py:fk`, `mqtt_link.py:LocalBus`, `start_fake_vision`, `pick_from_pose.py:load_pose`, `mqtt_link.py:MqttLink`, `fake_dobot.py:FakeDobot`, `dobot_tcp.py:DobotTCP`, `gripper.py:FakeGripper` (+2) |  |

#### `dobot_tcp.py`

287 lines · 2 classes, 24 methods, 3 functions · [source at ca758da](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/dobot_tcp.py) · agents: [AG10](AG10_Manipulator_Agent.md) · status: Implemented · needs hardware validation

> Dobot Nova 2 over TCP/IP, controller V4 ("TCP_IP Remote Control Interface Guide V4.6.0" in Docs/). Everything goes through the dashboard port 29999: each command is sent as text and answered with "ErrorID,{values},Cmd();".


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `error_text` | [65–72](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/dobot_tcp.py#L65-L72) | `(err)` |  |  |  |  |
| **class `DobotError`** | [75–78](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/dobot_tcp.py#L75-L78) | bases: RuntimeError |  |  |  |  |
| `DobotError.__init__` | [76–78](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/dobot_tcp.py#L76-L78) | `(message, error_id=None)` |  |  |  |  |
| `_joints_arg` | [81–88](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/dobot_tcp.py#L81-L88) | `(servo_deg)` |  |  | `DobotError` |  |
| **class `DobotTCP`** | [91–263](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/dobot_tcp.py#L91-L263) |  |  |  |  |  |
| `DobotTCP.__init__` | [92–97](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/dobot_tcp.py#L92-L97) | `(ip='x.x.x.x', port=29999, timeout=5.0, poll_s=0.05)` |  |  |  |  |
| `DobotTCP.connect` | [100–104](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/dobot_tcp.py#L100-L104) | `()` |  |  |  |  |
| `DobotTCP.close` | [106–109](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/dobot_tcp.py#L106-L109) | `()` |  |  |  |  |
| `DobotTCP.__enter__` | [111–112](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/dobot_tcp.py#L111-L112) | `()` |  |  | `DobotTCP.connect` |  |
| `DobotTCP.__exit__` | [114–115](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/dobot_tcp.py#L114-L115) | `(*exc)` |  |  | `DobotTCP.close` |  |
| `DobotTCP.send` | [117–137](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/dobot_tcp.py#L117-L137) | `(cmd)` |  | Send one command, return the text inside its reply's {...}. | `DobotError`, `error_text` |  |
| `DobotTCP._numbers` | [139–143](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/dobot_tcp.py#L139-L143) | `(cmd, n)` |  |  | `DobotTCP.send`, `DobotError` |  |
| `DobotTCP.request_control` | [146–148](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/dobot_tcp.py#L146-L148) | `()` |  | Switch the controller to TCP mode (only allowed while disabled). | `DobotTCP.send` |  |
| `DobotTCP.clear_error` | [150–151](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/dobot_tcp.py#L150-L151) | `()` |  |  | `DobotTCP.send` |  |
| `DobotTCP.enable` | [153–162](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/dobot_tcp.py#L153-L162) | `(timeout=20.0)` |  |  | `DobotTCP.robot_mode`, `DobotTCP.clear_error`, `DobotTCP.send`, `DobotError` |  |
| `DobotTCP.disable` | [164–165](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/dobot_tcp.py#L164-L165) | `()` |  |  | `DobotTCP.send` |  |
| `DobotTCP.robot_mode` | [167–168](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/dobot_tcp.py#L167-L168) | `()` |  |  | `DobotTCP.send` |  |
| `DobotTCP.error_ids` | [170–172](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/dobot_tcp.py#L170-L172) | `()` |  | GetErrorID: '[[controller alarms],[J1],...,[J6]]', [] = none. | `DobotTCP.send` |  |
| `DobotTCP.get_angle` | [174–176](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/dobot_tcp.py#L174-L176) | `()` |  | Joint angles [deg] as the controller reports them. | `DobotTCP._numbers` |  |
| `DobotTCP.get_pose` | [178–180](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/dobot_tcp.py#L178-L180) | `()` |  | Flange (tool 0) in the base frame (user 0): x y z [mm], rx ry rz [deg]. | `DobotTCP._numbers` |  |
| `DobotTCP.current_command_id` | [182–193](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/dobot_tcp.py#L182-L193) | `()` |  | Queue ID of the motion command running now; None if this firmware has no GetCurrentCommandID. | `DobotTCP.send` |  |
| `DobotTCP.speed_factor` | [195–196](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/dobot_tcp.py#L195-L196) | `(percent)` |  |  | `DobotTCP.send` |  |
| `DobotTCP.stop` | [198–200](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/dobot_tcp.py#L198-L200) | `()` |  | Stop the motion queue now. | `DobotTCP.send` |  |
| `DobotTCP.mov_j` | [203–205](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/dobot_tcp.py#L203-L205) | `(servo_deg, v=20, a=20)` |  | Queue a joint move, return its queue ID (does not wait). | `DobotTCP.send`, `_joints_arg` |  |
| `DobotTCP.mov_l` | [207–210](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/dobot_tcp.py#L207-L210) | `(servo_deg, v=10, a=10)` |  | Queue a straight-line move to the pose of these joints, return its queue ID (does not wait). | `DobotTCP.send`, `_joints_arg` |  |
| `DobotTCP.wait_motion` | [212–251](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/dobot_tcp.py#L212-L251) | `(cmd_id, reached, timeout=60.0, what='move', max_wait=1800.0)` |  | Poll until motion cmd_id is finished (its ID is current and the robot is idle) and reached(joints) is True; return the joints. | `DobotTCP.robot_mode`, `DobotError`, `DobotTCP.error_ids`, `DobotTCP.current_command_id`, `DobotTCP.get_angle` |  |
| `DobotTCP.move_j` | [253–257](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/dobot_tcp.py#L253-L257) | `(servo_deg, v=20, a=20, tol_deg=0.3, timeout=60.0, what='MovJ')` |  | MovJ and wait until every joint is within tol_deg of the target. | `DobotTCP.mov_j`, `DobotTCP.wait_motion` |  |
| `DobotTCP.move_l` | [259–263](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/dobot_tcp.py#L259-L263) | `(servo_deg, reached, v=10, a=10, timeout=60.0, what='MovL')` |  | MovL and wait until reached(joints) -- e.g. | `DobotTCP.mov_l`, `DobotTCP.wait_motion` |  |
| `main` | [266–283](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/dobot_tcp.py#L266-L283) | `()` |  |  | `DobotTCP`, `manipulator_kinematics.py:fk` |  |

#### `gripper.py`

211 lines · 4 classes, 17 methods, 1 functions · [source at ca758da](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/gripper.py) · agents: [AG10](AG10_Manipulator_Agent.md) · status: Implemented · needs hardware validation

> The Feetech SMS/STS servo gripper on its USB-RS485 adapter, through the scservo_sdk package (in this repo) -- the same hardware and settings as x-trainer's DobotGripper (xtrainer_utils/dobot_control/gripper):


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| **class `GripperError`** | [38–39](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/gripper.py#L38-L39) | bases: RuntimeError |  |  |  |  |
| **class `GripResult`** `@dataclass` | [43–47](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/gripper.py#L43-L47) |  |  |  |  |  |
| **class `FeetechGripper`** | [50–155](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/gripper.py#L50-L155) |  |  |  |  |  |
| `FeetechGripper.__init__` | [51–63](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/gripper.py#L51-L63) | `(port='/dev/ttyUSB1', servo_id=21, open_raw=2048, closed_raw=3052, torque_limit=300, ba...)` |  | empty_margin_raw  fingers that stop closer than this to closed_raw [servo counts] had nothing between them | `FeetechGripper.connect` |  |
| `FeetechGripper.connect` | [66–80](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/gripper.py#L66-L80) | `()` |  |  | `scservo_sdk/__init__.py:PortHandler`, `GripperError`, `scservo_sdk/__init__.py:sms_sts`, `FeetechGripper._check`, `FeetechGripper.disconnect` |  |
| `FeetechGripper.disconnect` | [82–85](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/gripper.py#L82-L85) | `()` |  |  |  |  |
| `FeetechGripper._check` | [87–91](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/gripper.py#L87-L91) | `(comm, err, what)` |  |  | `GripperError` |  |
| `FeetechGripper.to_raw` | [94–95](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/gripper.py#L94-L95) | `(position)` |  |  |  |  |
| `FeetechGripper.from_raw` | [97–98](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/gripper.py#L97-L98) | `(raw)` |  |  |  |  |
| `FeetechGripper.read_raw` | [100–103](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/gripper.py#L100-L103) | `()` |  |  | `FeetechGripper._check` |  |
| `FeetechGripper.read_load` | [105–108](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/gripper.py#L105-L108) | `()` |  |  | `FeetechGripper._check` |  |
| `FeetechGripper.is_moving` | [110–113](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/gripper.py#L110-L113) | `()` |  |  | `FeetechGripper._check` |  |
| `FeetechGripper.move` | [116–123](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/gripper.py#L116-L123) | `(position, speed=100)` |  | Go to position 0 (open) .. | `FeetechGripper.to_raw`, `FeetechGripper._check` |  |
| `FeetechGripper.wait_stopped` | [125–140](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/gripper.py#L125-L140) | `(timeout=3.0, settle_s=0.2, still_raw=3)` |  | Wait until the fingers have moved less than still_raw counts for settle_s (stalled on an object or at the goal); return the raw position. | `FeetechGripper.read_raw`, `FeetechGripper.is_moving`, `GripperError` |  |
| `FeetechGripper.open` | [142–147](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/gripper.py#L142-L147) | `(speed=100, wait=True)` |  |  | `FeetechGripper.move`, `FeetechGripper.wait_stopped`, `GripperError` |  |
| `FeetechGripper.close` | [149–155](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/gripper.py#L149-L155) | `(speed=50)` |  | Close until the fingers stop; GripResult.holding is False if they closed (nearly) all the way, i.e. | `FeetechGripper.move`, `FeetechGripper.wait_stopped`, `GripResult`, `FeetechGripper.from_raw`, `FeetechGripper.read_load` |  |
| **class `FakeGripper`** | [158–183](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/gripper.py#L158-L183) |  |  | Same interface, no hardware: closes onto object_position (0..255) if there is an object, else all the way. |  |  |
| `FakeGripper.__init__` | [163–167](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/gripper.py#L163-L167) | `(object_position=140, on_close=None)` |  |  |  |  |
| `FakeGripper.open` | [169–171](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/gripper.py#L169-L171) | `(speed=100, wait=True)` |  |  |  |  |
| `FakeGripper.close` | [173–180](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/gripper.py#L173-L180) | `(speed=50)` |  |  | `GripResult` |  |
| `FakeGripper.disconnect` | [182–183](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/gripper.py#L182-L183) | `()` |  |  |  |  |
| `main` | [186–207](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/gripper.py#L186-L207) | `()` |  |  | `FeetechGripper` |  |

#### `manipulator_agent.py`

308 lines · 3 classes, 8 methods, 4 functions · [source at ca758da](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/manipulator_agent.py) · agents: [AG10](AG10_Manipulator_Agent.md) · status: Implemented · needs hardware validation

> Pick planning for the arm: where the object is in the arm's base frame, and the joint angles that bring the tool tip down onto it from above without any part of the arm going below the table.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `pose_from_rvec_tvec` | [53–63](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/manipulator_agent.py#L53-L63) | `(rvec, tvec)` |  | OpenCV rvec (axis-angle, Rodrigues) + tvec -&gt; 4x4 pose, without needing cv2 here. | `manipulator_kinematics.py:pose` |  |
| `as_pose` | [66–74](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/manipulator_agent.py#L66-L74) | `(value)` |  | A pose from JSON: a 4x4 nested list, or {"rvec": [...], "tvec": [...]} straight from cv2.aruco / solvePnP. | `pose_from_rvec_tvec` |  |
| **class `Waypoint`** `@dataclass` | [78–82](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/manipulator_agent.py#L78-L82) |  |  |  |  |  |
| **class `PickPlan`** `@dataclass` | [86–109](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/manipulator_agent.py#L86-L109) |  |  |  |  |  |
| `PickPlan.T_object_base` `@property` | [92–93](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/manipulator_agent.py#L92-L93) | `()` |  |  |  |  |
| `PickPlan.to_dict` | [95–109](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/manipulator_agent.py#L95-L109) | `()` |  | JSON-friendly summary, e.g. |  |  |
| **class `ManipulatorAgent`** | [112–245](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/manipulator_agent.py#L112-L245) |  |  |  |  |  |
| `ManipulatorAgent.__init__` | [113–146](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/manipulator_agent.py#L113-L146) | `(table_z: Optional[float]=None, link_clearance: float=0.05, tip_clearance: float=0.005,...)` |  | table_z            table surface height in the arm base frame [m]; None = the plane the detected object sits on link_clearance     how far elbow / wrist / camera stay above it [m]… |  |  |
| `ManipulatorAgent.object_in_base` | [148–153](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/manipulator_agent.py#L148-L153) | `(T_camera_object, q_detect_servo_deg=None)` |  | T_base_object = T_base_camera(q_detect) @ T_camera_object, with q_detect the servo angles the image was taken at (default: home). | `manipulator_kinematics.py:fk` |  |
| `ManipulatorAgent.table_for` | [155–158](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/manipulator_agent.py#L155-L158) | `(T_base_object)` | `TableConstraint` |  | `manipulator_kinematics.py:TableConstraint` |  |
| `ManipulatorAgent.grasp_poses` | [160–169](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/manipulator_agent.py#L160-L169) | `(T_base_object)` |  | (T_pre_grasp, T_grasp) tool tip poses for both 180-deg-symmetric grips: tool z straight down, tool x along the object's yaw. | `manipulator_kinematics.py:rot_z`, `manipulator_kinematics.py:rot_x`, `manipulator_kinematics.py:pose` |  |
| `ManipulatorAgent.plan_pick` | [171–223](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/manipulator_agent.py#L171-L223) | `(T_camera_object, q_detect_servo_deg=None, q_start_servo_deg=None)` | `PickPlan` | Plan pre-grasp -&gt; descend -&gt; grasp -&gt; lift for an object detected at q_detect_servo_deg (default home), starting from q_start_servo_deg (default: where the detection was taken). | `ManipulatorAgent.object_in_base`, `ManipulatorAgent.table_for`, `manipulator_kinematics.py:IKError`, `ManipulatorAgent.grasp_poses`, `manipulator_kinematics.py:ik_solutions`, `ManipulatorAgent._vertical_line`, `Waypoint`, `PickPlan` |  |
| `ManipulatorAgent._vertical_line` | [225–245](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/manipulator_agent.py#L225-L245) | `(table, T_pre, T_grasp, q_grasp)` |  | [(T_base_tool, q_servo_deg)] from the pre-grasp down to the grasp, one every descent_step, solved upward from q_grasp so the whole line stays on its IK branch. | `manipulator_kinematics.py:ik_solutions`, `manipulator_kinematics.py:IKError` |  |
| `plan_place` | [248–268](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/manipulator_agent.py#L248-L268) | `(agent, table, T_place_tool, q_start)` |  | Put the object down with the grasp it is held in: tool tip at T_place_tool, approached straight down from approach_height above. | `manipulator_kinematics.py:ik_solutions`, `manipulator_kinematics.py:IKError` |  |
| `main` | [271–304](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/manipulator_agent.py#L271-L304) | `()` |  |  | `manipulator_kinematics.py:pose`, `manipulator_kinematics.py:rot_z`, `manipulator_kinematics.py:rot_x`, `ManipulatorAgent`, `manipulator_kinematics.py:fk` |  |

#### `manipulator_kinematics.py`

455 lines · 3 classes, 6 methods, 14 functions · [source at ca758da](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/manipulator_kinematics.py) · agents: [AG10](AG10_Manipulator_Agent.md) · status: Implemented · needs hardware validation

> Forward and inverse kinematics of the 6-DOF arm on each mobile manipulator, built from your three standard-DH tables. dh_transform(), forward_kinematics_6dof() and JointMap are unchanged from effective_transformation.py / joint_mapping.py; the tables are:


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `dh_transform` | [55–75](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/manipulator_kinematics.py#L55-L75) | `(alpha, a, d, theta)` |  | Computes the 4x4 Homogeneous Transformation Matrix for a single joint given standard Denavit-Hartenberg parameters: - alpha : link twist (radians) - a     : link length (meters) -… |  |  |
| `forward_kinematics_6dof` | [78–98](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/manipulator_kinematics.py#L78-L98) | `(dh_table)` |  | dh_table: Nx4 numpy array where each row is [alpha, a, d, theta] | `dh_transform` |  |
| **class `JointMap`** | [101–129](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/manipulator_kinematics.py#L101-L129) |  |  | Maps real servo angles (what the Dobot reports) &lt;-&gt; visual/model angles (what goes into the DH table). |  |  |
| `JointMap.__init__` | [114–119](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/manipulator_kinematics.py#L114-L119) | `(home_servo_deg, direction=(1, 1, 1, 1, 1, 1))` |  |  |  |  |
| `JointMap.servo_to_visual` | [121–124](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/manipulator_kinematics.py#L121-L124) | `(servo_deg)` |  | servo angles [deg] -&gt; visual angles [rad] for the DH table |  |  |
| `JointMap.visual_to_servo` | [126–129](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/manipulator_kinematics.py#L126-L129) | `(visual_rad)` |  | visual angles [rad] -&gt; servo angles [deg] to command the robot |  |  |
| `build_dh_params` | [173–181](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/manipulator_kinematics.py#L173-L181) | `(q, table='flange')` |  | q: 6 visual angles in radians (output of joint_map.servo_to_visual). |  |  |
| `_flange_to` | [184–191](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/manipulator_kinematics.py#L184-L191) | `(table)` |  | Fixed flange -&gt; end transform, read off `table` and the flange table at home. | `forward_kinematics_6dof`, `build_dh_params` |  |
| `fk` | [199–203](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/manipulator_kinematics.py#L199-L203) | `(q, frame='tool')` |  | Pose of "flange", "tool" (tip) or "camera" in the base frame at visual angles q [rad]. | `forward_kinematics_6dof`, `build_dh_params` |  |
| `pose` | [206–211](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/manipulator_kinematics.py#L206-L211) | `(R, p)` |  | 4x4 homogeneous transform from a 3x3 rotation and a position. |  |  |
| `rot_x` | [214–216](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/manipulator_kinematics.py#L214-L216) | `(angle)` |  |  |  |  |
| `rot_z` | [219–221](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/manipulator_kinematics.py#L219-L221) | `(angle)` |  |  |  |  |
| `_wrap` | [232–233](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/manipulator_kinematics.py#L232-L233) | `(angles)` |  |  |  |  |
| `_singular_th6` | [236–261](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/manipulator_kinematics.py#L236-L261) | `(p5, x6, y6, th6_ref, spread=16)` |  | Joint 6 DH angles to try at the wrist singularity, where joint 6 is free: th6_ref if it puts frame 4 within the two links' reach (else the nearest angle that does), plus `spread`… |  |  |
| `ik_flange` | [264–323](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/manipulator_kinematics.py#L264-L323) | `(T_base_flange, q6_ref=0.0)` |  | Every closed-form solution q (visual angles, rad, wrapped to [-pi, pi)) of fk(q, "flange") == T_base_flange -- up to 8, one per shoulder (j1) x wrist (j5) x elbow (j3) branch; at… | `_singular_th6`, `dh_transform`, `_wrap` |  |
| `to_servo_near` | [326–344](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/manipulator_kinematics.py#L326-L344) | `(q, ref_servo_deg, limits=SERVO_LIMITS_DEG)` |  | Visual angles [rad] -&gt; servo angles [deg], taking for each joint the 360-degree equivalent nearest ref_servo_deg that lies inside `limits`, so joints with a +-360 range never unwi… |  |  |
| **class `TableConstraint`** `@dataclass` | [348–405](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/manipulator_kinematics.py#L348-L405) |  |  | The table the object lies on: a horizontal surface at height z in the arm's base frame. |  |  |
| `TableConstraint._over_table` | [367–369](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/manipulator_kinematics.py#L367-L369) | `(p)` |  |  |  |  |
| `TableConstraint.violations` | [371–394](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/manipulator_kinematics.py#L371-L394) | `(q)` | `List[str]` | Parts of the arm that are too low at visual angles q, e.g. | `forward_kinematics_6dof`, `build_dh_params`, `TableConstraint._over_table` |  |
| `TableConstraint.path_violations` | [396–405](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/manipulator_kinematics.py#L396-L405) | `(q_from, q_to, steps=20)` | `List[str]` | The same check along the straight joint-space move q_from -&gt; q_to (visual angles), i.e. | `TableConstraint.violations` |  |
| **class `IKError`** | [408–411](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/manipulator_kinematics.py#L408-L411) | bases: Exception |  | No IK solution reaches the pose within the joint limits while keeping the arm above the table; the message says what ruled each one out. |  |  |
| `ik_solutions` | [414–448](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/manipulator_kinematics.py#L414-L448) | `(T_base_tool, ref_servo_deg, table: Optional[TableConstraint]=None, limits=SERVO_LIMITS...)` | `List[np.ndarray]` | Every usable IK solution for the tool tip pose T_base_tool, as servo angles [deg], nearest ref_servo_deg (normally the current joint state) first. | `ik_flange`, `IKError`, `to_servo_near` |  |
| `solve_ik` | [451–455](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/manipulator_kinematics.py#L451-L455) | `(T_base_tool, ref_servo_deg, table: Optional[TableConstraint]=None, limits=SERVO_LIMITS...)` | `np.ndarray` | The usable tool-tip IK solution nearest ref_servo_deg, in servo degrees (see ik_solutions). | `ik_solutions` |  |

#### `fake_dobot.py`

183 lines · 1 classes, 8 methods, 1 functions · [source at ca758da](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/fake_dobot.py) · agents: [AG10](AG10_Manipulator_Agent.md) · status: Tool · implemented

> A stand-in for the Nova 2 controller on localhost, for pick_runner.py --dry-run and the tests: it answers the V4 TCP commands dobot_tcp.py sends (same reply format, queue IDs, RobotMode values) and moves its joints in a background thread. GetPose is the flange FK of manipulator_kinematics.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `euler_xyz_deg` | [31–36](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/fake_dobot.py#L31-L36) | `(R)` |  | Rotation -&gt; Dobot rx ry rz [deg] (fixed axes, X then Y then Z). |  |  |
| **class `FakeDobot`** | [39–183](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/fake_dobot.py#L39-L183) |  |  |  |  |  |
| `FakeDobot.__init__` | [40–57](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/fake_dobot.py#L40-L57) | `(joints=None, deg_per_s=120.0, command_id=True, fault=None)` |  |  |  |  |
| `FakeDobot.start` | [59–62](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/fake_dobot.py#L59-L62) | `()` |  |  |  |  |
| `FakeDobot.stop` | [64–66](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/fake_dobot.py#L64-L66) | `()` |  |  |  |  |
| `FakeDobot._accept` | [69–75](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/fake_dobot.py#L69-L75) | `()` |  |  |  |  |
| `FakeDobot._serve` | [77–90](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/fake_dobot.py#L77-L90) | `(conn)` |  |  | `FakeDobot.handle` |  |
| `FakeDobot.handle` | [93–97](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/fake_dobot.py#L93-L97) | `(name, args)` |  |  | `FakeDobot._run` |  |
| `FakeDobot._run` | [99–145](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/fake_dobot.py#L99-L145) | `(name, args)` |  |  | `manipulator_kinematics.py:fk`, `euler_xyz_deg` |  |
| `FakeDobot._motion` | [148–183](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/fake_dobot.py#L148-L183) | `()` |  |  |  |  |
<!-- END GENERATED -->

## C. Execution workflow (one pick cycle)

From [README L71–88](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/README.md?plain=1#L71-L88) and [`PickRunner.cycle`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/pick_runner.py#L251):

```mermaid
sequenceDiagram
    autonumber
    participant R as pick_runner (arm PC)
    participant B as MQTT broker
    participant V as foundationpose_mqtt (vision PC)
    participant C as Nova 2 controller
    participant G as gripper
    R->>C: startup: GetPose vs FK(GetAngle) within 3 mm, table-checked MovJ home
    R->>C: RobotMode == 5 (enabled, idle)?
    R->>B: manipulator/ready {request_id, joints} (repeated every 5 s)
    B->>V: ready
    V->>V: detect, track, hold still 2.5 s
    V->>B: manipulator/object_pose {request_id, T_camera_object, ...}
    B->>R: pose
    R->>R: T_base_object = FK_camera(joints) · T_camera_object, then plan all moves above the table
    R->>C: MovJ pre-grasp (10 cm above), MovL down to grasp
    R->>C: measure: tool tip within 2 mm / 1°, flange within 5 mm
    R->>G: close (the fingers must stop on the object)
    R->>C: MovL up, [place], MovJ home
    R->>B: manipulator/status done
```

*Figure: One pick cycle (README steps 1–8).*

**Errors and stops.** The checks table in [README L138–150](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/README.md?plain=1#L138-L150) defines the reactions: a model mismatch at start refuses to run; a joint change while the camera looked stops; any planning failure reports `failed` without moving; an alarm, collision, disable, or stopping short stops; an empty grip opens, lifts, goes home and reports `failed`. **Ctrl+C sends `Stop()`** to the controller; the runner then publishes `stopped` (or `finished` after all cycles).

**Status states.** `waiting`, `picking`, `holding`, `placed`, `done`, `failed`, `finished`, `stopped` ([README L122](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/README.md?plain=1#L122)).

## D. Communication

| Topic (env override) | Direction | Payload | QoS |
|---|---|---|---|
| `manipulator/ready` (`MQTT_READY_TOPIC`) | arm → vision | `{"request_id", "joints": [6 servo deg], "stamp"}`; a plain `ready` also works | see [`MqttLink`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/mqtt_link.py#L186) |
| `manipulator/object_pose` (`MQTT_POSE_TOPIC`) | vision → arm | `{"request_id", "object", "origin", "symmetric", "diameter", "settle_s", "frame": "camera", "T_camera_object": 4×4, "stamp"}` | as above |
| `manipulator/status` (`MQTT_STATUS_TOPIC`) | arm → all | `{"request_id", "state", "detail", "stamp"}` | as above |

**Retries.** Ready is repeated every 5 s until a pose arrives; the vision side re-sends a pose younger than 10 s, otherwise detects again; a pose with another `request_id` is ignored ([README L129–136](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/README.md?plain=1#L129-L136)). Broker settings come only from environment variables (default `localhost:1883`); credentials belong in a git-ignored `.env` that is exported before running.

**Controller protocol.** Text commands over TCP 29999 per Dobot's *TCP/IP Remote Control Interface Guide V4.6.0* in `Docs/` (vendor document, not reproduced here). Motion is complete when the queue id is current, RobotMode is 5 and the target is reached (MovJ joints within 0.3°, MovL tool tip within 2 mm and 1°).

## E. Commands

Run in the `manipulator-agent` folder. Hardware commands **move the arm**; keep the emergency stop within reach. Tags: [Command conventions](../../07_Command_Reference/Command_Conventions.md).

| Purpose | Command | Tag | Source |
|---|---|---|---|
| Install | `pip install -r requirements.txt` | `FROM-DOCS` | [README L34](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/README.md?plain=1#L34) |
| Help | `python3 pick_runner.py --help` | `VERIFIED` | run here |
| Whole cycle with fake robot, gripper and vision | `python3 pick_runner.py --dry-run --fake-vision demo` → `[finished] 1 cycles, 0 failed` | `VERIFIED` | [README L51](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/README.md?plain=1#L51), run here |
| Robot-side tests (no hardware) | `python3 test_pick_runner.py` (add `--broker localhost` for a real broker) | `VERIFIED` (without broker) | [README L49](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/README.md?plain=1#L49) |
| Kinematics tests | `python3 test_manipulator.py` · `python3 test_ik_random.py` | `VERIFIED` | [README L44–46](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/README.md?plain=1#L44-L46) |
| Vision MQTT flow (no camera, no GPU) | `python3 test_vision_mqtt.py` | `VERIFIED` | [README L50](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/README.md?plain=1#L50) |
| Dry run with real broker and vision PC | `python3 pick_runner.py --dry-run` | `FROM-DOCS` | [README L158](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/README.md?plain=1#L158) |
| Read-only controller check | `python3 dobot_tcp.py --ip <controller-ip>` | `FROM-DOCS` `NEEDS-HW` | [README L155](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/README.md?plain=1#L155) |
| Gripper test (opens and closes) | `python3 gripper.py --arm left` | `FROM-DOCS` `NEEDS-HW` | [README L156](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/README.md?plain=1#L156) |
| First real pick (slow, ends at home holding it) | `python3 pick_runner.py --table-z <measured> --speed 10` | `FROM-DOCS` `NEEDS-HW` | [README L159](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/README.md?plain=1#L159) |
| Pick and place, forever | `python3 pick_runner.py --table-z <measured> --place -0.25 0.40 --cycles 0` | `FROM-DOCS` `NEEDS-HW` | [README L160](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/README.md?plain=1#L160) |
| Vision PC | `python3 foundationpose_mqtt.py` (add `--local-camera` for a RealSense on that PC) | `FROM-DOCS` `NEEDS-HW` | [README L99–104](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/README.md?plain=1#L99-L104) |
| Watch status | `mosquitto_sub -h <broker> -t 'manipulator/#' -v` | `FROM-CONFIG` (topics from `mqtt_link.py`; not run) | code |

`--table-z` is required on the robot and must be **measured** on site (README notes from L164). Serial access on Ubuntu needs the user in the `dialout` group ([README L92–93](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/README.md?plain=1#L92-L93)).

## Status, limitations and open points

- Not connected to the scheduler: a `pick` step from the scheduler runs a Dobot project through AG05, not this program. Integrating the two is on the roadmap, not implemented.
- The default controller address comes from the owner's `nova2_control.py`; the site address is not confirmed (see [Hardware integration](../../06_Hardware_Integration/Physical_Device_Integration.md)).
- `Helpers scripts/` are kept unchanged for reference and are not part of the runtime.
- Branch `digital-twin` (+10 commits) is not merged and is not documented here as implemented.
