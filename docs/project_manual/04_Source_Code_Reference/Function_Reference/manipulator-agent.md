# Function reference: manipulator-agent

> **Generated** by `tools/gen_reference.py`. Do not edit by hand; run the generator again instead.  
> Source: [`raghulrajg/manipulator-agent`](https://github.com/raghulrajg/manipulator-agent) branch `main` at commit [`ca758da`](https://github.com/raghulrajg/manipulator-agent/tree/ca758da3df78e46c3b4afb24cad7c5dca24432db) (2026-10-18).  
> 29 source files · 7,976 lines · 39 classes · 252 methods · 119 functions. Line links open the exact lines on GitHub at that commit.

How to read the tables: **Inputs** is the call signature without `self` (default values that look like secrets are shown as `…`). **Output** is the return annotation, empty when the code has none. **Calls in this repository** lists functions of the same repository that the body calls (static analysis; dynamic calls are not seen). **MQTT** lists `publish`/`subscribe` calls in the body with their topic expression. Test files are listed compactly.

## Files

- [`Helpers scripts/camera_tranformation.py`](#helpers-scriptscamera_tranformationpy) (95 lines)
- [`Helpers scripts/effective_transformation.py`](#helpers-scriptseffective_transformationpy) (100 lines)
- [`Helpers scripts/joint_mapping.py`](#helpers-scriptsjoint_mappingpy) (66 lines)
- [`Helpers scripts/nova2_control.py`](#helpers-scriptsnova2_controlpy) (179 lines)
- [`Helpers scripts/tooltip_transformation.py`](#helpers-scriptstooltip_transformationpy) (95 lines)
- [`dobot_tcp.py`](#dobot_tcppy) (287 lines)
- [`fake_dobot.py`](#fake_dobotpy) (183 lines)
- [`fk_from_joints.py`](#fk_from_jointspy) (69 lines)
- [`foundationpose_mqtt.py`](#foundationpose_mqttpy) (2102 lines)
- [`gripper.py`](#gripperpy) (211 lines)
- [`ik_from_pose.py`](#ik_from_posepy) (247 lines)
- [`manipulator_agent.py`](#manipulator_agentpy) (308 lines)
- [`manipulator_kinematics.py`](#manipulator_kinematicspy) (455 lines)
- [`mqtt_link.py`](#mqtt_linkpy) (272 lines)
- [`pick_from_pose.py`](#pick_from_posepy) (143 lines)
- [`pick_runner.py`](#pick_runnerpy) (444 lines)
- [`scservo_sdk/__init__.py`](#scservo_sdk__init__py) (8 lines)
- [`scservo_sdk/group_sync_read.py`](#scservo_sdkgroup_sync_readpy) (151 lines)
- [`scservo_sdk/group_sync_write.py`](#scservo_sdkgroup_sync_writepy) (73 lines)
- [`scservo_sdk/port_handler.py`](#scservo_sdkport_handlerpy) (115 lines)
- [`scservo_sdk/protocol_packet_handler.py`](#scservo_sdkprotocol_packet_handlerpy) (530 lines)
- [`scservo_sdk/scscl.py`](#scservo_sdkscsclpy) (104 lines)
- [`scservo_sdk/scservo_def.py`](#scservo_sdkscservo_defpy) (25 lines)
- [`scservo_sdk/sms_sts.py`](#scservo_sdksms_stspy) (111 lines)
- [`simulate_pick.py`](#simulate_pickpy) (289 lines)
- [`test_ik_random.py`](#test_ik_randompy) (333 lines)
- [`test_manipulator.py`](#test_manipulatorpy) (234 lines)
- [`test_pick_runner.py`](#test_pick_runnerpy) (464 lines)
- [`test_vision_mqtt.py`](#test_vision_mqttpy) (283 lines)

## `Helpers scripts/camera_tranformation.py`

95 lines · 0 classes, 0 methods, 2 functions · [source at ca758da](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/Helpers%20scripts/camera_tranformation.py) · agents: [AG10](../../03_Agent_Documentation/Individual_Agent_Manuals/AG10_Manipulator_Agent.md) · status: Implemented · no automated test


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `dh_transform` | [4–24](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/Helpers%20scripts/camera_tranformation.py#L4-L24) | `(alpha, a, d, theta)` |  | Computes the 4x4 Homogeneous Transformation Matrix for a single joint given standard Denavit-Hartenberg parameters: - alpha : link twist (radians) - a     : link length (meters) -… |  |  |
| `forward_kinematics_6dof` | [27–47](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/Helpers%20scripts/camera_tranformation.py#L27-L47) | `(dh_table)` |  | dh_table: Nx4 numpy array where each row is [alpha, a, d, theta] | `dh_transform` |  |

## `Helpers scripts/effective_transformation.py`

100 lines · 0 classes, 0 methods, 2 functions · [source at ca758da](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/Helpers%20scripts/effective_transformation.py) · agents: [AG10](../../03_Agent_Documentation/Individual_Agent_Manuals/AG10_Manipulator_Agent.md) · status: Implemented · no automated test


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `dh_transform` | [4–24](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/Helpers%20scripts/effective_transformation.py#L4-L24) | `(alpha, a, d, theta)` |  | Computes the 4x4 Homogeneous Transformation Matrix for a single joint given standard Denavit-Hartenberg parameters: - alpha : link twist (radians) - a     : link length (meters) -… |  |  |
| `forward_kinematics_6dof` | [27–47](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/Helpers%20scripts/effective_transformation.py#L27-L47) | `(dh_table)` |  | dh_table: Nx4 numpy array where each row is [alpha, a, d, theta] | `dh_transform` |  |

## `Helpers scripts/joint_mapping.py`

66 lines · 1 classes, 3 methods, 1 functions · [source at ca758da](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/Helpers%20scripts/joint_mapping.py) · agents: [AG10](../../03_Agent_Documentation/Individual_Agent_Manuals/AG10_Manipulator_Agent.md) · status: Implemented · no automated test


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| **class `JointMap`** | [4–32](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/Helpers%20scripts/joint_mapping.py#L4-L32) |  |  | Maps real servo angles (what the Dobot reports) &lt;-&gt; visual/model angles (what goes into the DH table). |  |  |
| `JointMap.__init__` | [17–22](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/Helpers%20scripts/joint_mapping.py#L17-L22) | `(home_servo_deg, direction=(1, 1, 1, 1, 1, 1))` |  |  |  |  |
| `JointMap.servo_to_visual` | [24–27](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/Helpers%20scripts/joint_mapping.py#L24-L27) | `(servo_deg)` |  | servo angles [deg] -&gt; visual angles [rad] for the DH table |  |  |
| `JointMap.visual_to_servo` | [29–32](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/Helpers%20scripts/joint_mapping.py#L29-L32) | `(visual_rad)` |  | visual angles [rad] -&gt; servo angles [deg] to command the robot |  |  |
| `build_dh_params` | [44–57](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/Helpers%20scripts/joint_mapping.py#L44-L57) | `(q)` |  | q: 6 visual angles in radians (output of joint_map.servo_to_visual). |  |  |

## `Helpers scripts/nova2_control.py`

179 lines · 2 classes, 19 methods, 0 functions · [source at ca758da](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/Helpers%20scripts/nova2_control.py) · agents: [AG10](../../03_Agent_Documentation/Individual_Agent_Manuals/AG10_Manipulator_Agent.md) · status: Implemented · no automated test


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| **class `NovaError`** | [25–26](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/Helpers%20scripts/nova2_control.py#L25-L26) | bases: RuntimeError |  |  |  |  |
| **class `NovaClient`** | [29–154](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/Helpers%20scripts/nova2_control.py#L29-L154) |  |  |  |  |  |
| `NovaClient.__init__` | [30–35](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/Helpers%20scripts/nova2_control.py#L30-L35) | `(ip='x.x.x.x', port=29999, jmap=joint_map, limits_deg=NOVA2_LIMITS_DEG, timeout=5.0)` |  |  |  |  |
| `NovaClient.connect` | [38–41](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/Helpers%20scripts/nova2_control.py#L38-L41) | `()` |  |  |  |  |
| `NovaClient.close` | [43–46](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/Helpers%20scripts/nova2_control.py#L43-L46) | `()` |  |  |  |  |
| `NovaClient.__enter__` | [48–49](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/Helpers%20scripts/nova2_control.py#L48-L49) | `()` |  |  | `NovaClient.connect` |  |
| `NovaClient.__exit__` | [51–52](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/Helpers%20scripts/nova2_control.py#L51-L52) | `(*exc)` |  |  | `NovaClient.close` |  |
| `NovaClient._send` | [54–72](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/Helpers%20scripts/nova2_control.py#L54-L72) | `(cmd)` |  | Send one command, return the list of values inside {...} as strings. | `NovaError` |  |
| `NovaClient.request_control` | [75–76](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/Helpers%20scripts/nova2_control.py#L75-L76) | `()` |  |  | `NovaClient._send` |  |
| `NovaClient.clear_error` | [78–79](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/Helpers%20scripts/nova2_control.py#L78-L79) | `()` |  |  | `NovaClient._send` |  |
| `NovaClient.enable` | [81–84](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/Helpers%20scripts/nova2_control.py#L81-L84) | `(wait=15.0)` |  |  | `NovaClient.clear_error`, `NovaClient._send`, `NovaClient.wait_mode` |  |
| `NovaClient.disable` | [86–87](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/Helpers%20scripts/nova2_control.py#L86-L87) | `()` |  |  | `NovaClient._send` |  |
| `NovaClient.robot_mode` | [89–90](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/Helpers%20scripts/nova2_control.py#L89-L90) | `()` |  |  | `NovaClient._send` |  |
| `NovaClient.wait_mode` | [92–98](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/Helpers%20scripts/nova2_control.py#L92-L98) | `(mode, timeout)` |  |  | `NovaClient.robot_mode`, `NovaError` |  |
| `NovaClient.get_servo_angles` | [101–103](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/Helpers%20scripts/nova2_control.py#L101-L103) | `()` |  | Raw joint angles as the robot reports them [deg]. | `NovaClient._send` |  |
| `NovaClient.get_q` | [105–107](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/Helpers%20scripts/nova2_control.py#L105-L107) | `()` |  | Current joint angles in YOUR virtual-zero frame [rad]. | `NovaClient.get_servo_angles` |  |
| `NovaClient._check_limits` | [109–115](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/Helpers%20scripts/nova2_control.py#L109-L115) | `(servo_deg)` |  |  | `NovaError` |  |
| `NovaClient.move_to_q` | [118–129](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/Helpers%20scripts/nova2_control.py#L118-L129) | `(q_rad, speed=10, accel=10, wait=True, tol_deg=0.3, timeout=60.0)` |  | Joint move (MovJ) to q = [q1..q6] in radians, virtual-zero frame. | `NovaClient._check_limits`, `NovaClient._send`, `NovaClient.wait_reached` |  |
| `NovaClient.move_home` | [131–133](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/Helpers%20scripts/nova2_control.py#L131-L133) | `(**kw)` |  | Go to visual zero (= your servo home pose). | `NovaClient.move_to_q` |  |
| `NovaClient.servo_j` | [135–143](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/Helpers%20scripts/nova2_control.py#L135-L143) | `(q_rad, t=0.1, aheadtime=50, gain=500)` |  | Streaming target (ServoJ), for online control. | `NovaClient._check_limits`, `NovaClient._send` |  |
| `NovaClient.wait_reached` | [145–154](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/Helpers%20scripts/nova2_control.py#L145-L154) | `(servo_target, tol_deg=0.3, timeout=60.0)` |  |  | `NovaClient.robot_mode`, `NovaError`, `NovaClient.get_servo_angles` |  |

## `Helpers scripts/tooltip_transformation.py`

95 lines · 0 classes, 0 methods, 2 functions · [source at ca758da](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/Helpers%20scripts/tooltip_transformation.py) · agents: [AG10](../../03_Agent_Documentation/Individual_Agent_Manuals/AG10_Manipulator_Agent.md) · status: Implemented · no automated test


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `dh_transform` | [4–24](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/Helpers%20scripts/tooltip_transformation.py#L4-L24) | `(alpha, a, d, theta)` |  | Computes the 4x4 Homogeneous Transformation Matrix for a single joint given standard Denavit-Hartenberg parameters: - alpha : link twist (radians) - a     : link length (meters) -… |  |  |
| `forward_kinematics_6dof` | [27–47](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/Helpers%20scripts/tooltip_transformation.py#L27-L47) | `(dh_table)` |  | dh_table: Nx4 numpy array where each row is [alpha, a, d, theta] | `dh_transform` |  |

## `dobot_tcp.py`

287 lines · 2 classes, 24 methods, 3 functions · [source at ca758da](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/dobot_tcp.py) · agents: [AG10](../../03_Agent_Documentation/Individual_Agent_Manuals/AG10_Manipulator_Agent.md) · status: Implemented · needs hardware validation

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

## `fake_dobot.py`

183 lines · 1 classes, 8 methods, 1 functions · [source at ca758da](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/fake_dobot.py) · agents: [AG10](../../03_Agent_Documentation/Individual_Agent_Manuals/AG10_Manipulator_Agent.md) · status: Tool · implemented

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

## `fk_from_joints.py`

69 lines · 0 classes, 0 methods, 3 functions · [source at ca758da](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/fk_from_joints.py) · agents: [AG10](../../03_Agent_Documentation/Individual_Agent_Manuals/AG10_Manipulator_Agent.md) · status: Implemented · needs hardware validation

> Joint angles (servo degrees, as the controller reports them) -&gt; forward kinematics: the flange, tool tip and camera poses in the robot base frame.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `forward_kinematics` | [29–33](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/fk_from_joints.py#L29-L33) | `(servo_deg)` |  | Servo angles [deg] -&gt; {"flange", "tool", "camera"}: 4x4 poses in the base frame, meters. | `manipulator_kinematics.py:fk` |  |
| `show` | [36–48](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/fk_from_joints.py#L36-L48) | `(servo_deg, steps=False)` |  |  | `manipulator_kinematics.py:forward_kinematics_6dof`, `manipulator_kinematics.py:build_dh_params`, `forward_kinematics` |  |
| `main` | [51–65](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/fk_from_joints.py#L51-L65) | `()` |  |  | `show` |  |

## `foundationpose_mqtt.py`

2102 lines · 1 classes, 3 methods, 9 functions · [source at ca758da](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/foundationpose_mqtt.py) · agents: [AG10](../../03_Agent_Documentation/Individual_Agent_Manuals/AG10_Manipulator_Agent.md) · status: Implemented · needs hardware validation

> Tomato 6D pose (RealSense + YOLO + SAM + FoundationPose) for the arm, over MQTT. The vision pipeline is yours unchanged; MQTT decides when it runs:


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `load_and_clean_mesh` | [121–215](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/foundationpose_mqtt.py#L121-L215) | `(mesh_path)` |  |  |  |  |
| `setup_foundation_pose` | [218–288](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/foundationpose_mqtt.py#L218-L288) | `(mesh_path)` |  |  | `load_and_clean_mesh` |  |
| `validate_mask_depth` | [295–342](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/foundationpose_mqtt.py#L295-L342) | `(mask, depth)` |  |  |  |  |
| **class `PoseSmoother`** | [370–415](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/foundationpose_mqtt.py#L370-L415) |  |  |  |  |  |
| `PoseSmoother.__init__` | [372–373](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/foundationpose_mqtt.py#L372-L373) | `()` |  |  |  |  |
| `PoseSmoother.reset` | [375–376](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/foundationpose_mqtt.py#L375-L376) | `()` |  |  |  |  |
| `PoseSmoother.update` | [378–415](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/foundationpose_mqtt.py#L378-L415) | `(pose_matrix)` |  |  |  |  |
| `depth_hole_ratio` | [418–439](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/foundationpose_mqtt.py#L418-L439) | `(pose_matrix, depth, K, diameter)` |  | Fraction of missing depth pixels around the tracked tomato. |  |  |
| `reanchor_to_bbox` | [442–508](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/foundationpose_mqtt.py#L442-L508) | `(est, pose_matrix, bbox, depth, K)` |  | Check whether the tracked center still lies inside the YOLO box. |  |  |
| `bbox_iou` | [511–569](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/foundationpose_mqtt.py#L511-L569) | `(box_a, box_b)` |  |  |  |  |
| `foundation_pose_to_6d` | [576–691](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/foundationpose_mqtt.py#L576-L691) | `(pose_matrix)` |  |  |  |  |
| `print_6d_pose` | [698–820](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/foundationpose_mqtt.py#L698-L820) | `(pose_data)` |  |  |  |  |
| `main` | [827–2093](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/foundationpose_mqtt.py#L827-L2093) | `()` |  |  | `mqtt_link.py:MqttLink`, `mqtt_link.py:PoseGate`, `setup_foundation_pose`, `PoseSmoother`, `mqtt_link.py:parse_ready`, `bbox_iou`, `validate_mask_depth`, `foundation_pose_to_6d` (+4) | `publish POSE_TOPIC`<br>`subscribe READY_TOPIC` |

## `gripper.py`

211 lines · 4 classes, 17 methods, 1 functions · [source at ca758da](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/gripper.py) · agents: [AG10](../../03_Agent_Documentation/Individual_Agent_Manuals/AG10_Manipulator_Agent.md) · status: Implemented · needs hardware validation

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

## `ik_from_pose.py`

247 lines · 0 classes, 0 methods, 10 functions · [source at ca758da](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/ik_from_pose.py) · agents: [AG10](../../03_Agent_Documentation/Individual_Agent_Manuals/AG10_Manipulator_Agent.md) · status: Implemented · needs hardware validation

> Pose of the tool tip, the flange or the camera -- in the robot base frame or relative to an object -&gt; the tool tip pose in the base frame and the joint angles to send to the robot.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `to_tool_pose` | [51–55](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/ik_from_pose.py#L51-L55) | `(T_base_frame, frame='tool')` |  | Pose of `frame` (tool / flange / camera) in the base frame -&gt; the tool tip pose that puts that frame there. |  |  |
| `object_in_base` | [58–65](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/ik_from_pose.py#L58-L65) | `(T_object, object_in='camera', q_detect_servo_deg=None)` |  | T_base_object from an object pose given in the camera frame (FoundationPose, taken at joints q_detect, default home) or already in the base frame. | `manipulator_kinematics.py:fk` |  |
| `solve_frame` | [68–74](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/ik_from_pose.py#L68-L74) | `(T_base_frame, frame='tool', current_servo_deg=None, table=None)` |  | Target pose of `frame` in the base frame -&gt; (T_base_tool, joint solutions in servo deg, nearest the current joints first: send [0]). | `to_tool_pose`, `manipulator_kinematics.py:ik_solutions` |  |
| `down_pose` | [77–80](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/ik_from_pose.py#L77-L80) | `(frame, x, y, z, yaw_deg=0.0)` |  | `frame` at (x, y, z) in the base frame with its home orientation (pointing straight down), turned yaw_deg about the vertical. | `manipulator_kinematics.py:pose`, `manipulator_kinematics.py:rot_z`, `manipulator_kinematics.py:fk` |  |
| `facing_pose` | [83–89](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/ik_from_pose.py#L83-L89) | `(x, y, z, yaw_deg=0.0)` |  | A frame at (x, y, z) in the OBJECT frame with its z axis along the object's -z -- parallel to it, so it looks at the object's origin only when x = y = 0 and z &gt; 0 -- and its x axi… | `manipulator_kinematics.py:pose`, `manipulator_kinematics.py:rot_z`, `manipulator_kinematics.py:rot_x` |  |
| `fk_errors` | [92–95](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/ik_from_pose.py#L92-L95) | `(T_target, frame, servo_deg)` |  | (position [m], max rotation-matrix element) error of FK of `frame`. | `manipulator_kinematics.py:fk` |  |
| `show` | [98–126](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/ik_from_pose.py#L98-L126) | `(title, T_base_frame, frame, current_servo_deg=None, table=None, T_base_object=None)` |  | Solve one target and print everything. | `to_tool_pose`, `solve_frame`, `fk_errors` |  |
| `random_points` | [129–153](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/ik_from_pose.py#L129-L153) | `(n, seed, frame, yaw_deg, current_servo_deg=None, table=None)` |  | n random positions of `frame` (pointing down) -&gt; joint angles. | `down_pose`, `solve_frame`, `fk_errors` |  |
| `load_matrix` | [156–185](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/ik_from_pose.py#L156-L185) | `(path)` |  | 4x4 transform from a .npy, or a text file of 16 numbers: np.savetxt output, or a matrix pasted the way numpy prints it ([[...]], commas ok). |  |  |
| `main` | [188–243](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/ik_from_pose.py#L188-L243) | `()` |  |  | `manipulator_kinematics.py:TableConstraint`, `object_in_base`, `load_matrix`, `facing_pose`, `down_pose`, `show`, `manipulator_kinematics.py:fk`, `solve_frame` (+1) |  |

## `manipulator_agent.py`

308 lines · 3 classes, 8 methods, 4 functions · [source at ca758da](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/manipulator_agent.py) · agents: [AG10](../../03_Agent_Documentation/Individual_Agent_Manuals/AG10_Manipulator_Agent.md) · status: Implemented · needs hardware validation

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

## `manipulator_kinematics.py`

455 lines · 3 classes, 6 methods, 14 functions · [source at ca758da](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/manipulator_kinematics.py) · agents: [AG10](../../03_Agent_Documentation/Individual_Agent_Manuals/AG10_Manipulator_Agent.md) · status: Implemented · needs hardware validation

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

## `mqtt_link.py`

272 lines · 4 classes, 18 methods, 5 functions · [source at ca758da](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/mqtt_link.py) · agents: [AG10](../../03_Agent_Documentation/Individual_Agent_Manuals/AG10_Manipulator_Agent.md) · status: Implemented · needs hardware validation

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

## `pick_from_pose.py`

143 lines · 0 classes, 0 methods, 4 functions · [source at ca758da](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/pick_from_pose.py) · agents: [AG10](../../03_Agent_Documentation/Individual_Agent_Manuals/AG10_Manipulator_Agent.md) · status: Implemented · needs hardware validation

> Full 6-DoF object pose (4x4 from FoundationPose, position AND orientation) -&gt; joint angles for an approach and a grasp along the object's own axes.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `check_move` | [51–58](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/pick_from_pose.py#L51-L58) | `(table, q_from_servo, q_to_servo)` |  | Raise IKError if the joint move between two servo states dips below the table (no-op without a table). | `manipulator_kinematics.py:IKError` |  |
| `plan_from_pose` | [61–101](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/pick_from_pose.py#L61-L101) | `(T_camera_object, q_detect_servo_deg=None, q_current_servo_deg=None, table_z=None, gras...)` |  | FoundationPose 4x4 (camera frame) -&gt; dict with T_base_object, the grasp pose and joint waypoints [(name, T_base_tool, servo_deg)] from pre-grasp down to grasp. | `manipulator_kinematics.py:fk`, `manipulator_kinematics.py:TableConstraint`, `manipulator_kinematics.py:pose`, `manipulator_kinematics.py:rot_z`, `manipulator_kinematics.py:ik_solutions`, `check_move`, `manipulator_kinematics.py:IKError` |  |
| `load_pose` | [104–110](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/pick_from_pose.py#L104-L110) | `(path)` |  |  |  |  |
| `main` | [113–139](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/pick_from_pose.py#L113-L139) | `()` |  |  | `load_pose`, `manipulator_kinematics.py:pose`, `manipulator_kinematics.py:rot_z`, `manipulator_kinematics.py:rot_x`, `plan_from_pose`, `manipulator_kinematics.py:fk` |  |

## `pick_runner.py`

444 lines · 3 classes, 10 methods, 6 functions · [source at ca758da](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/pick_runner.py) · agents: [AG10](../../03_Agent_Documentation/Individual_Agent_Manuals/AG10_Manipulator_Agent.md) · status: Implemented · needs hardware validation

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

## `scservo_sdk/__init__.py`

8 lines · 0 classes, 0 methods, 0 functions · [source at ca758da](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/__init__.py) · agents: [AG10](../../03_Agent_Documentation/Individual_Agent_Manuals/AG10_Manipulator_Agent.md) · status: Vendored third-party library


*No functions or classes (module-level code only).*

## `scservo_sdk/group_sync_read.py`

151 lines · 1 classes, 11 methods, 0 functions · [source at ca758da](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/group_sync_read.py) · agents: [AG10](../../03_Agent_Documentation/Individual_Agent_Manuals/AG10_Manipulator_Agent.md) · status: Vendored third-party library


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| **class `GroupSyncRead`** | [5–151](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/group_sync_read.py#L5-L151) |  |  |  |  |  |
| `GroupSyncRead.__init__` | [6–16](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/group_sync_read.py#L6-L16) | `(ph, start_address, data_length)` |  |  | `GroupSyncRead.clearParam` |  |
| `GroupSyncRead.makeParam` | [18–25](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/group_sync_read.py#L18-L25) | `()` |  |  |  |  |
| `GroupSyncRead.addParam` | [27–34](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/group_sync_read.py#L27-L34) | `(scs_id)` |  |  |  |  |
| `GroupSyncRead.removeParam` | [36–42](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/group_sync_read.py#L36-L42) | `(scs_id)` |  |  |  |  |
| `GroupSyncRead.clearParam` | [44–45](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/group_sync_read.py#L44-L45) | `()` |  |  |  |  |
| `GroupSyncRead.txPacket` | [47–55](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/group_sync_read.py#L47-L55) | `()` |  |  | `GroupSyncRead.makeParam` |  |
| `GroupSyncRead.rxPacket` | [57–76](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/group_sync_read.py#L57-L76) | `()` |  |  | `GroupSyncRead.readRx` |  |
| `GroupSyncRead.txRxPacket` | [78–83](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/group_sync_read.py#L78-L83) | `()` |  |  | `GroupSyncRead.txPacket`, `GroupSyncRead.rxPacket` |  |
| `GroupSyncRead.readRx` | [85–124](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/group_sync_read.py#L85-L124) | `(rxpacket, scs_id, data_length)` |  |  |  |  |
| `GroupSyncRead.isAvailable` | [126–137](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/group_sync_read.py#L126-L137) | `(scs_id, address, data_length)` |  |  |  |  |
| `GroupSyncRead.getData` | [139–151](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/group_sync_read.py#L139-L151) | `(scs_id, address, data_length)` |  |  |  |  |

## `scservo_sdk/group_sync_write.py`

73 lines · 1 classes, 7 methods, 0 functions · [source at ca758da](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/group_sync_write.py) · agents: [AG10](../../03_Agent_Documentation/Individual_Agent_Manuals/AG10_Manipulator_Agent.md) · status: Vendored third-party library


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| **class `GroupSyncWrite`** | [5–73](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/group_sync_write.py#L5-L73) |  |  |  |  |  |
| `GroupSyncWrite.__init__` | [6–15](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/group_sync_write.py#L6-L15) | `(ph, start_address, data_length)` |  |  | `GroupSyncWrite.clearParam` |  |
| `GroupSyncWrite.makeParam` | [17–28](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/group_sync_write.py#L17-L28) | `()` |  |  |  |  |
| `GroupSyncWrite.addParam` | [30–40](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/group_sync_write.py#L30-L40) | `(scs_id, data)` |  |  |  |  |
| `GroupSyncWrite.removeParam` | [42–48](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/group_sync_write.py#L42-L48) | `(scs_id)` |  |  |  |  |
| `GroupSyncWrite.changeParam` | [50–60](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/group_sync_write.py#L50-L60) | `(scs_id, data)` |  |  |  |  |
| `GroupSyncWrite.clearParam` | [62–63](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/group_sync_write.py#L62-L63) | `()` |  |  |  |  |
| `GroupSyncWrite.txPacket` | [65–73](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/group_sync_write.py#L65-L73) | `()` |  |  | `GroupSyncWrite.makeParam` |  |

## `scservo_sdk/port_handler.py`

115 lines · 1 classes, 18 methods, 0 functions · [source at ca758da](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/port_handler.py) · agents: [AG10](../../03_Agent_Documentation/Individual_Agent_Manuals/AG10_Manipulator_Agent.md) · status: Vendored third-party library


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| **class `PortHandler`** | [11–115](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/port_handler.py#L11-L115) | bases: object |  |  |  |  |
| `PortHandler.__init__` | [12–21](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/port_handler.py#L12-L21) | `(port_name)` |  |  |  |  |
| `PortHandler.openPort` | [23–24](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/port_handler.py#L23-L24) | `()` |  |  | `PortHandler.setBaudRate` |  |
| `PortHandler.closePort` | [26–28](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/port_handler.py#L26-L28) | `()` |  |  |  |  |
| `PortHandler.clearPort` | [30–31](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/port_handler.py#L30-L31) | `()` |  |  |  |  |
| `PortHandler.setPortName` | [33–34](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/port_handler.py#L33-L34) | `(port_name)` |  |  |  |  |
| `PortHandler.getPortName` | [36–37](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/port_handler.py#L36-L37) | `()` |  |  |  |  |
| `PortHandler.setBaudRate` | [39–48](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/port_handler.py#L39-L48) | `(baudrate)` |  |  | `PortHandler.getCFlagBaud`, `PortHandler.setupPort` |  |
| `PortHandler.getBaudRate` | [50–51](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/port_handler.py#L50-L51) | `()` |  |  |  |  |
| `PortHandler.getBytesAvailable` | [53–54](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/port_handler.py#L53-L54) | `()` |  |  |  |  |
| `PortHandler.readPort` | [56–60](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/port_handler.py#L56-L60) | `(length)` |  |  |  |  |
| `PortHandler.writePort` | [62–63](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/port_handler.py#L62-L63) | `(packet)` |  |  |  |  |
| `PortHandler.setPacketTimeout` | [65–67](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/port_handler.py#L65-L67) | `(packet_length)` |  |  | `PortHandler.getCurrentTime` |  |
| `PortHandler.setPacketTimeoutMillis` | [69–71](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/port_handler.py#L69-L71) | `(msec)` |  |  | `PortHandler.getCurrentTime` |  |
| `PortHandler.isPacketTimeout` | [73–78](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/port_handler.py#L73-L78) | `()` |  |  | `PortHandler.getTimeSinceStart` |  |
| `PortHandler.getCurrentTime` | [80–81](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/port_handler.py#L80-L81) | `()` |  |  |  |  |
| `PortHandler.getTimeSinceStart` | [83–88](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/port_handler.py#L83-L88) | `()` |  |  | `PortHandler.getCurrentTime` |  |
| `PortHandler.setupPort` | [90–109](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/port_handler.py#L90-L109) | `(cflag_baud)` |  |  | `PortHandler.closePort` |  |
| `PortHandler.getCFlagBaud` | [111–115](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/port_handler.py#L111-L115) | `(baudrate)` |  |  |  |  |

## `scservo_sdk/protocol_packet_handler.py`

530 lines · 1 classes, 44 methods, 0 functions · [source at ca758da](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/protocol_packet_handler.py) · agents: [AG10](../../03_Agent_Documentation/Individual_Agent_Manuals/AG10_Manipulator_Agent.md) · status: Vendored third-party library


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| **class `protocol_packet_handler`** | [25–530](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/protocol_packet_handler.py#L25-L530) | bases: object |  |  |  |  |
| `protocol_packet_handler.__init__` | [26–29](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/protocol_packet_handler.py#L26-L29) | `(portHandler, protocol_end)` |  |  |  |  |
| `protocol_packet_handler.scs_getend` | [31–32](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/protocol_packet_handler.py#L31-L32) | `()` |  |  |  |  |
| `protocol_packet_handler.scs_setend` | [34–35](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/protocol_packet_handler.py#L34-L35) | `(e)` |  |  |  |  |
| `protocol_packet_handler.scs_tohost` | [37–41](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/protocol_packet_handler.py#L37-L41) | `(a, b)` |  |  |  |  |
| `protocol_packet_handler.scs_toscs` | [43–47](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/protocol_packet_handler.py#L43-L47) | `(a, b)` |  |  |  |  |
| `protocol_packet_handler.scs_makeword` | [49–53](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/protocol_packet_handler.py#L49-L53) | `(a, b)` |  |  |  |  |
| `protocol_packet_handler.scs_makedword` | [55–56](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/protocol_packet_handler.py#L55-L56) | `(a, b)` |  |  |  |  |
| `protocol_packet_handler.scs_loword` | [58–59](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/protocol_packet_handler.py#L58-L59) | `(l)` |  |  |  |  |
| `protocol_packet_handler.scs_hiword` | [61–62](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/protocol_packet_handler.py#L61-L62) | `(h)` |  |  |  |  |
| `protocol_packet_handler.scs_lobyte` | [64–68](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/protocol_packet_handler.py#L64-L68) | `(w)` |  |  |  |  |
| `protocol_packet_handler.scs_hibyte` | [70–74](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/protocol_packet_handler.py#L70-L74) | `(w)` |  |  |  |  |
| `protocol_packet_handler.getProtocolVersion` | [76–77](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/protocol_packet_handler.py#L76-L77) | `()` |  |  |  |  |
| `protocol_packet_handler.getTxRxResult` | [79–99](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/protocol_packet_handler.py#L79-L99) | `(result)` |  |  |  |  |
| `protocol_packet_handler.getRxPacketError` | [101–117](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/protocol_packet_handler.py#L101-L117) | `(error)` |  |  |  |  |
| `protocol_packet_handler.txPacket` | [119–151](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/protocol_packet_handler.py#L119-L151) | `(txpacket)` |  |  |  |  |
| `protocol_packet_handler.rxPacket` | [153–222](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/protocol_packet_handler.py#L153-L222) | `()` |  |  |  |  |
| `protocol_packet_handler.txRxPacket` | [224–253](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/protocol_packet_handler.py#L224-L253) | `(txpacket)` |  |  | `protocol_packet_handler.txPacket`, `protocol_packet_handler.rxPacket` |  |
| `protocol_packet_handler.ping` | [255–275](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/protocol_packet_handler.py#L255-L275) | `(scs_id)` |  |  | `protocol_packet_handler.txRxPacket`, `protocol_packet_handler.readTxRx`, `protocol_packet_handler.scs_makeword` |  |
| `protocol_packet_handler.action` | [277–286](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/protocol_packet_handler.py#L277-L286) | `(scs_id)` |  |  | `protocol_packet_handler.txRxPacket` |  |
| `protocol_packet_handler.readTx` | [288–307](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/protocol_packet_handler.py#L288-L307) | `(scs_id, address, length)` |  |  | `protocol_packet_handler.txPacket` |  |
| `protocol_packet_handler.readRx` | [309–327](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/protocol_packet_handler.py#L309-L327) | `(scs_id, length)` |  |  | `protocol_packet_handler.rxPacket` |  |
| `protocol_packet_handler.readTxRx` | [329–348](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/protocol_packet_handler.py#L329-L348) | `(scs_id, address, length)` |  |  | `protocol_packet_handler.txRxPacket` |  |
| `protocol_packet_handler.read1ByteTx` | [350–351](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/protocol_packet_handler.py#L350-L351) | `(scs_id, address)` |  |  | `protocol_packet_handler.readTx` |  |
| `protocol_packet_handler.read1ByteRx` | [353–356](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/protocol_packet_handler.py#L353-L356) | `(scs_id)` |  |  | `protocol_packet_handler.readRx` |  |
| `protocol_packet_handler.read1ByteTxRx` | [358–361](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/protocol_packet_handler.py#L358-L361) | `(scs_id, address)` |  |  | `protocol_packet_handler.readTxRx` |  |
| `protocol_packet_handler.read2ByteTx` | [363–364](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/protocol_packet_handler.py#L363-L364) | `(scs_id, address)` |  |  | `protocol_packet_handler.readTx` |  |
| `protocol_packet_handler.read2ByteRx` | [366–369](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/protocol_packet_handler.py#L366-L369) | `(scs_id)` |  |  | `protocol_packet_handler.readRx`, `protocol_packet_handler.scs_makeword` |  |
| `protocol_packet_handler.read2ByteTxRx` | [371–374](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/protocol_packet_handler.py#L371-L374) | `(scs_id, address)` |  |  | `protocol_packet_handler.readTxRx`, `protocol_packet_handler.scs_makeword` |  |
| `protocol_packet_handler.read4ByteTx` | [376–377](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/protocol_packet_handler.py#L376-L377) | `(scs_id, address)` |  |  | `protocol_packet_handler.readTx` |  |
| `protocol_packet_handler.read4ByteRx` | [379–383](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/protocol_packet_handler.py#L379-L383) | `(scs_id)` |  |  | `protocol_packet_handler.readRx`, `protocol_packet_handler.scs_makedword`, `protocol_packet_handler.scs_makeword` |  |
| `protocol_packet_handler.read4ByteTxRx` | [385–389](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/protocol_packet_handler.py#L385-L389) | `(scs_id, address)` |  |  | `protocol_packet_handler.readTxRx`, `protocol_packet_handler.scs_makedword`, `protocol_packet_handler.scs_makeword` |  |
| `protocol_packet_handler.writeTxOnly` | [391–404](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/protocol_packet_handler.py#L391-L404) | `(scs_id, address, length, data)` |  |  | `protocol_packet_handler.txPacket` |  |
| `protocol_packet_handler.writeTxRx` | [406–417](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/protocol_packet_handler.py#L406-L417) | `(scs_id, address, length, data)` |  |  | `protocol_packet_handler.txRxPacket` |  |
| `protocol_packet_handler.write1ByteTxOnly` | [419–421](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/protocol_packet_handler.py#L419-L421) | `(scs_id, address, data)` |  |  | `protocol_packet_handler.writeTxOnly` |  |
| `protocol_packet_handler.write1ByteTxRx` | [423–425](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/protocol_packet_handler.py#L423-L425) | `(scs_id, address, data)` |  |  | `protocol_packet_handler.writeTxRx` |  |
| `protocol_packet_handler.write2ByteTxOnly` | [427–429](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/protocol_packet_handler.py#L427-L429) | `(scs_id, address, data)` |  |  | `protocol_packet_handler.scs_lobyte`, `protocol_packet_handler.scs_hibyte`, `protocol_packet_handler.writeTxOnly` |  |
| `protocol_packet_handler.write2ByteTxRx` | [431–433](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/protocol_packet_handler.py#L431-L433) | `(scs_id, address, data)` |  |  | `protocol_packet_handler.scs_lobyte`, `protocol_packet_handler.scs_hibyte`, `protocol_packet_handler.writeTxRx` |  |
| `protocol_packet_handler.write4ByteTxOnly` | [435–440](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/protocol_packet_handler.py#L435-L440) | `(scs_id, address, data)` |  |  | `protocol_packet_handler.scs_lobyte`, `protocol_packet_handler.scs_loword`, `protocol_packet_handler.scs_hibyte`, `protocol_packet_handler.scs_hiword`, `protocol_packet_handler.writeTxOnly` |  |
| `protocol_packet_handler.write4ByteTxRx` | [442–447](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/protocol_packet_handler.py#L442-L447) | `(scs_id, address, data)` |  |  | `protocol_packet_handler.scs_lobyte`, `protocol_packet_handler.scs_loword`, `protocol_packet_handler.scs_hibyte`, `protocol_packet_handler.scs_hiword`, `protocol_packet_handler.writeTxRx` |  |
| `protocol_packet_handler.regWriteTxOnly` | [449–462](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/protocol_packet_handler.py#L449-L462) | `(scs_id, address, length, data)` |  |  | `protocol_packet_handler.txPacket` |  |
| `protocol_packet_handler.regWriteTxRx` | [464–476](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/protocol_packet_handler.py#L464-L476) | `(scs_id, address, length, data)` |  |  | `protocol_packet_handler.txRxPacket` |  |
| `protocol_packet_handler.syncReadTx` | [478–492](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/protocol_packet_handler.py#L478-L492) | `(start_address, data_length, param, param_length)` |  |  | `protocol_packet_handler.txPacket` |  |
| `protocol_packet_handler.syncReadRx` | [494–514](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/protocol_packet_handler.py#L494-L514) | `(data_length, param_length)` |  |  |  |  |
| `protocol_packet_handler.syncWriteTxOnly` | [516–530](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/protocol_packet_handler.py#L516-L530) | `(start_address, data_length, param, param_length)` |  |  | `protocol_packet_handler.txRxPacket` |  |

## `scservo_sdk/scscl.py`

104 lines · 1 classes, 13 methods, 0 functions · [source at ca758da](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/scscl.py) · agents: [AG10](../../03_Agent_Documentation/Individual_Agent_Manuals/AG10_Manipulator_Agent.md) · status: Vendored third-party library


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| **class `scscl`** | [55–104](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/scscl.py#L55-L104) | bases: protocol_packet_handler |  |  |  |  |
| `scscl.__init__` | [56–58](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/scscl.py#L56-L58) | `(portHandler)` |  |  |  |  |
| `scscl.WritePos` | [60–62](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/scscl.py#L60-L62) | `(scs_id, position, time, speed)` |  |  |  |  |
| `scscl.ReadPos` | [64–66](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/scscl.py#L64-L66) | `(scs_id)` |  |  |  |  |
| `scscl.ReadSpeed` | [68–70](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/scscl.py#L68-L70) | `(scs_id)` |  |  |  |  |
| `scscl.ReadPosSpeed` | [72–76](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/scscl.py#L72-L76) | `(scs_id)` |  |  |  |  |
| `scscl.ReadMoving` | [78–80](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/scscl.py#L78-L80) | `(scs_id)` |  |  |  |  |
| `scscl.SyncWritePos` | [82–84](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/scscl.py#L82-L84) | `(scs_id, position, time, speed)` |  |  |  |  |
| `scscl.RegWritePos` | [86–88](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/scscl.py#L86-L88) | `(scs_id, position, time, speed)` |  |  |  |  |
| `scscl.RegAction` | [90–91](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/scscl.py#L90-L91) | `()` |  |  |  |  |
| `scscl.PWMMode` | [93–95](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/scscl.py#L93-L95) | `(scs_id)` |  |  |  |  |
| `scscl.WritePWM` | [97–98](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/scscl.py#L97-L98) | `(scs_id, time)` |  |  |  |  |
| `scscl.LockEprom` | [100–101](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/scscl.py#L100-L101) | `(scs_id)` |  |  |  |  |
| `scscl.unLockEprom` | [103–104](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/scscl.py#L103-L104) | `(scs_id)` |  |  |  |  |

## `scservo_sdk/scservo_def.py`

25 lines · 0 classes, 0 methods, 0 functions · [source at ca758da](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/scservo_def.py) · agents: [AG10](../../03_Agent_Documentation/Individual_Agent_Manuals/AG10_Manipulator_Agent.md) · status: Vendored third-party library


*No functions or classes (module-level code only).*

## `scservo_sdk/sms_sts.py`

111 lines · 1 classes, 13 methods, 0 functions · [source at ca758da](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/sms_sts.py) · agents: [AG10](../../03_Agent_Documentation/Individual_Agent_Manuals/AG10_Manipulator_Agent.md) · status: Vendored third-party library


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| **class `sms_sts`** | [60–110](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/sms_sts.py#L60-L110) | bases: protocol_packet_handler |  |  |  |  |
| `sms_sts.__init__` | [61–63](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/sms_sts.py#L61-L63) | `(portHandler)` |  |  |  |  |
| `sms_sts.WritePosEx` | [65–67](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/sms_sts.py#L65-L67) | `(scs_id, position, speed, acc)` |  |  |  |  |
| `sms_sts.ReadPos` | [69–71](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/sms_sts.py#L69-L71) | `(scs_id)` |  |  |  |  |
| `sms_sts.ReadSpeed` | [73–75](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/sms_sts.py#L73-L75) | `(scs_id)` |  |  |  |  |
| `sms_sts.ReadPosSpeed` | [77–81](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/sms_sts.py#L77-L81) | `(scs_id)` |  |  |  |  |
| `sms_sts.ReadMoving` | [83–85](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/sms_sts.py#L83-L85) | `(scs_id)` |  |  |  |  |
| `sms_sts.SyncWritePosEx` | [87–89](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/sms_sts.py#L87-L89) | `(scs_id, position, speed, acc)` |  |  |  |  |
| `sms_sts.RegWritePosEx` | [91–93](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/sms_sts.py#L91-L93) | `(scs_id, position, speed, acc)` |  |  |  |  |
| `sms_sts.RegAction` | [95–96](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/sms_sts.py#L95-L96) | `()` |  |  |  |  |
| `sms_sts.WheelMode` | [98–99](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/sms_sts.py#L98-L99) | `(scs_id)` |  |  |  |  |
| `sms_sts.WriteSpec` | [101–104](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/sms_sts.py#L101-L104) | `(scs_id, speed, acc)` |  |  |  |  |
| `sms_sts.LockEprom` | [106–107](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/sms_sts.py#L106-L107) | `(scs_id)` |  |  |  |  |
| `sms_sts.unLockEprom` | [109–110](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/scservo_sdk/sms_sts.py#L109-L110) | `(scs_id)` |  |  |  |  |

## `simulate_pick.py`

289 lines · 0 classes, 0 methods, 7 functions · [source at ca758da](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/simulate_pick.py) · agents: [AG10](../../03_Agent_Documentation/Individual_Agent_Manuals/AG10_Manipulator_Agent.md) · status: Tool · implemented

> 3D simulation of the arm picking up the object and placing it somewhere else, built on the same kinematics, IK and pick planner the robot uses (numpy + matplotlib, no physics engine).


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `arm_points` | [50–55](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/simulate_pick.py#L50-L55) | `(servo_deg)` |  | Base, joint origins 1-6 (flange last), tool tip and camera, base frame. | `manipulator_kinematics.py:forward_kinematics_6dof`, `manipulator_kinematics.py:build_dh_params`, `manipulator_kinematics.py:fk` |  |
| `box_corners` | [58–61](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/simulate_pick.py#L58-L61) | `(T_base_object, size=OBJECT_SIZE)` |  |  |  |  |
| `box_edges` | [64–66](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/simulate_pick.py#L64-L66) | `(T_base_object, size=OBJECT_SIZE)` |  |  | `box_corners` |  |
| `rotation_angle_deg` | [69–72](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/simulate_pick.py#L69-L72) | `(R_a, R_b)` |  |  |  |  |
| `plan` | [75–152](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/simulate_pick.py#L75-L152) | `(T_base_object, T_base_place, table_z)` |  | Pick at T_base_object, place at T_base_place (same orientation, so the grasp carries over). | `manipulator_agent.py:ManipulatorAgent`, `manipulator_kinematics.py:fk`, `manipulator_agent.py:plan_place`, `manipulator_kinematics.py:IKError`, `box_corners`, `rotation_angle_deg` |  |
| `animate` | [155–216](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/simulate_pick.py#L155-L216) | `(frames, table, T_base_place, out, show, fps)` |  |  | `arm_points`, `box_corners`, `box_edges` |  |
| `main` | [219–285](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/simulate_pick.py#L219-L285) | `()` |  |  | `manipulator_kinematics.py:fk`, `pick_from_pose.py:load_pose`, `manipulator_kinematics.py:pose`, `manipulator_kinematics.py:rot_z`, `plan`, `animate` |  |

## `test_ik_random.py`

333 lines · 0 classes, 0 methods, 20 functions · [source at ca758da](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/test_ik_random.py) · agents: — · status: Test code

> Random joint angles -&gt; forward kinematics -&gt; inverse kinematics -&gt; joint angles, compared with the angles we started from.


20 test functions and helpers: [`rotation_error_deg`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/test_ik_random.py#L66), [`wrap180`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/test_ik_random.py#L75), [`conditioning`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/test_ik_random.py#L79), [`round_trip`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/test_ik_random.py#L88), [`pose_ok`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/test_ik_random.py#L124), [`joints_ok`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/test_ik_random.py#L131), [`describe_failure`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/test_ik_random.py#L140), [`show`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/test_ik_random.py#L148), [`summarize`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/test_ik_random.py#L170), [`random_state`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/test_ik_random.py#L198), [`random_round_trips`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/test_ik_random.py#L202), [`limit_round_trips`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/test_ik_random.py#L213), [`shoulder_singular_state`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/test_ik_random.py#L226), [`th5_state`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/test_ik_random.py#L240), [`near_limit_wrist_singular_state`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/test_ik_random.py#L249), [`singular_round_trips`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/test_ik_random.py#L258), [`test_random_round_trip`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/test_ik_random.py#L304), [`test_joint_limit_round_trip`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/test_ik_random.py#L308), [`test_singular_round_trip`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/test_ik_random.py#L312), [`main`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/test_ik_random.py#L316)

## `test_manipulator.py`

234 lines · 0 classes, 0 methods, 9 functions · [source at ca758da](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/test_manipulator.py) · agents: — · status: Test code

> Checks the manipulator code with no robot or camera: FK against Dobot's official Nova 2 model and against the DH tables, the closed-form IK, the table constraint, and a full detect -&gt; plan pick.


9 test functions and helpers: [`nova2_urdf_fk`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/test_manipulator.py#L40), [`table_fk`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/test_manipulator.py#L50), [`random_servo_within_limits`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/test_manipulator.py#L55), [`test_fk_matches_dobot_nova2_and_dh_tables`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/test_manipulator.py#L59), [`test_ik_round_trip`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/test_manipulator.py#L91), [`test_table_constraint_filters_ik`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/test_manipulator.py#L114), [`test_pick_from_camera_detection`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/test_manipulator.py#L146), [`test_pick_refuses_to_go_below_table`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/test_manipulator.py#L197), [`test_detection_formats`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/test_manipulator.py#L213)

## `test_pick_runner.py`

464 lines · 1 classes, 6 methods, 11 functions · [source at ca758da](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/test_pick_runner.py) · agents: — · status: Test code

> Checks the real-time side with no robot, gripper, camera or broker:


17 test functions and helpers: [`connected`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/test_pick_runner.py#L45), [`names`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/test_pick_runner.py#L52), [`test_dobot_client`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/test_pick_runner.py#L60), [`test_dobot_faults`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/test_pick_runner.py#L102), [`FakeServo.__init__`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/test_pick_runner.py#L187), [`FakeServo.WritePosEx`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/test_pick_runner.py#L190), [`FakeServo.ReadPos`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/test_pick_runner.py#L194), [`FakeServo.ReadMoving`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/test_pick_runner.py#L202), [`FakeServo.read2ByteTxRx`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/test_pick_runner.py#L205), [`FakeServo.scs_tohost`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/test_pick_runner.py#L208), [`test_gripper`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/test_pick_runner.py#L212), [`test_messages_and_gate`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/test_pick_runner.py#L239), [`run_pick`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/test_pick_runner.py#L289), [`test_pick_and_place`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/test_pick_runner.py#L322), [`test_pick_failures`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/test_pick_runner.py#L358), [`test_command_line`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/test_pick_runner.py#L401), [`test_real_broker`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/test_pick_runner.py#L434)

## `test_vision_mqtt.py`

283 lines · 8 classes, 24 methods, 5 functions · [source at ca758da](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/test_vision_mqtt.py) · agents: — · status: Test code

> Runs foundationpose_mqtt.py's real main loop with the camera, YOLO, SAM, FoundationPose, OpenCV and the broker replaced by small fakes (no GPU, no camera), and checks the MQTT behaviour:


29 test functions and helpers: [`World.__init__`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/test_vision_mqtt.py#L39), [`Rot.__init__`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/test_vision_mqtt.py#L55), [`Rot.from_matrix`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/test_vision_mqtt.py#L59), [`Rot.from_rotvec`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/test_vision_mqtt.py#L63), [`Rot.inv`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/test_vision_mqtt.py#L72), [`Rot.__mul__`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/test_vision_mqtt.py#L75), [`Rot.as_matrix`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/test_vision_mqtt.py#L78), [`Rot.as_rotvec`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/test_vision_mqtt.py#L81), [`Rot.as_quat`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/test_vision_mqtt.py#L88), [`Rot.as_euler`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/test_vision_mqtt.py#L94), [`FakeCamera.__init__`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/test_vision_mqtt.py#L101), [`FakeCamera.get_frames`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/test_vision_mqtt.py#L104), [`FakeCamera.stop`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/test_vision_mqtt.py#L113), [`tomato_bbox`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/test_vision_mqtt.py#L117), [`Detector.__init__`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/test_vision_mqtt.py#L125), [`Detector.set_prompt`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/test_vision_mqtt.py#L128), [`Detector.detect`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/test_vision_mqtt.py#L131), [`Segmenter.__init__`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/test_vision_mqtt.py#L137), [`Segmenter.segment`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/test_vision_mqtt.py#L140), [`Pose6D.__init__`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/test_vision_mqtt.py#L148), [`FakeEstimator.__init__`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/test_vision_mqtt.py#L155), [`FakeEstimator._pose`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/test_vision_mqtt.py#L158), [`FakeEstimator.register`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/test_vision_mqtt.py#L164), [`FakeEstimator.track_one`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/test_vision_mqtt.py#L168), [`FakeLink.__init__`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/test_vision_mqtt.py#L175), [`load_vision_module`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/test_vision_mqtt.py#L180), [`run`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/test_vision_mqtt.py#L211), [`ready`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/test_vision_mqtt.py#L224), [`test_ready_settle_publish`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/test_vision_mqtt.py#L228)
