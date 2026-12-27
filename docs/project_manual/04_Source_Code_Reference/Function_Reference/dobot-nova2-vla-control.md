# Function reference: dobot-nova2-vla-control

> **Generated** by `tools/gen_reference.py`. Do not edit by hand; run the generator again instead.  
> Source: [`raghulrajg/dobot-nova2-vla-control`](https://github.com/raghulrajg/dobot-nova2-vla-control) branch `main` at commit [`a30bb13`](https://github.com/raghulrajg/dobot-nova2-vla-control/tree/a30bb13ab8dd86e1f9c1139fec31265a93ab4830) (2026-12-20).  
> 34 source files · 5,145 lines · 67 classes · 191 methods · 129 functions. Line links open the exact lines on GitHub at that commit.

How to read the tables: **Inputs** is the call signature without `self` (default values that look like secrets are shown as `…`). **Output** is the return annotation, empty when the code has none. **Calls in this repository** lists functions of the same repository that the body calls (static analysis; dynamic calls are not seen). **MQTT** lists `publish`/`subscribe` calls in the body with their topic expression. Test files are listed compactly.

## Files

- [`nova2_vla/__init__.py`](#nova2_vla__init__py) (5 lines)
- [`nova2_vla/__main__.py`](#nova2_vla__main__py) (5 lines)
- [`nova2_vla/cli.py`](#nova2_vlaclipy) (562 lines)
- [`nova2_vla/collect.py`](#nova2_vlacollectpy) (91 lines)
- [`nova2_vla/config.py`](#nova2_vlaconfigpy) (242 lines)
- [`nova2_vla/data/__init__.py`](#nova2_vladata__init__py) (3 lines)
- [`nova2_vla/data/recorder.py`](#nova2_vladatarecorderpy) (154 lines)
- [`nova2_vla/geometry.py`](#nova2_vlageometrypy) (38 lines)
- [`nova2_vla/jog.py`](#nova2_vlajogpy) (176 lines)
- [`nova2_vla/perception/__init__.py`](#nova2_vlaperception__init__py) (10 lines)
- [`nova2_vla/perception/cameras.py`](#nova2_vlaperceptioncameraspy) (218 lines)
- [`nova2_vla/perception/grounding.py`](#nova2_vlaperceptiongroundingpy) (322 lines)
- [`nova2_vla/perception/localize.py`](#nova2_vlaperceptionlocalizepy) (120 lines)
- [`nova2_vla/pipeline.py`](#nova2_vlapipelinepy) (578 lines)
- [`nova2_vla/policy/__init__.py`](#nova2_vlapolicy__init__py) (10 lines)
- [`nova2_vla/policy/base.py`](#nova2_vlapolicybasepy) (32 lines)
- [`nova2_vla/policy/lerobot_policy.py`](#nova2_vlapolicylerobot_policypy) (104 lines)
- [`nova2_vla/robot/__init__.py`](#nova2_vlarobot__init__py) (7 lines)
- [`nova2_vla/robot/fake.py`](#nova2_vlarobotfakepy) (159 lines)
- [`nova2_vla/robot/feedback.py`](#nova2_vlarobotfeedbackpy) (122 lines)
- [`nova2_vla/robot/gripper.py`](#nova2_vlarobotgripperpy) (50 lines)
- [`nova2_vla/robot/nova2.py`](#nova2_vlarobotnova2py) (237 lines)
- [`nova2_vla/robot/safety.py`](#nova2_vlarobotsafetypy) (120 lines)
- [`nova2_vla/robot/servo.py`](#nova2_vlarobotservopy) (112 lines)
- [`nova2_vla/sim.py`](#nova2_vlasimpy) (238 lines)
- [`nova2_vla/task.py`](#nova2_vlataskpy) (249 lines)
- [`nova2_vla/teach.py`](#nova2_vlateachpy) (124 lines)
- [`nova2_vla/train.py`](#nova2_vlatrainpy) (87 lines)
- [`nova2_vla/twin.py`](#nova2_vlatwinpy) (44 lines)
- [`tests/test_perception.py`](#teststest_perceptionpy) (87 lines)
- [`tests/test_pipeline.py`](#teststest_pipelinepy) (302 lines)
- [`tests/test_robot.py`](#teststest_robotpy) (251 lines)
- [`tests/test_task.py`](#teststest_taskpy) (117 lines)
- [`tests/test_teach.py`](#teststest_teachpy) (169 lines)

## `nova2_vla/__init__.py`

5 lines · 0 classes, 0 methods, 0 functions · [source at a30bb13](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/__init__.py) · agents: [AG11](../../03_Agent_Documentation/Individual_Agent_Manuals/AG11_Nova2_VLA_Controller.md) · status: Implemented · needs hardware validation

> VLA-driven pick and place for the Dobot Nova 2: reference-image object grounding, a LeRobot VLA for the grasp, and the digital twin's table-safe IK for everything else.


*No functions or classes (module-level code only).*

## `nova2_vla/__main__.py`

5 lines · 0 classes, 0 methods, 0 functions · [source at a30bb13](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/__main__.py) · agents: [AG11](../../03_Agent_Documentation/Individual_Agent_Manuals/AG11_Nova2_VLA_Controller.md) · status: Implemented · needs hardware validation


*No functions or classes (module-level code only).*

## `nova2_vla/cli.py`

562 lines · 2 classes, 2 methods, 17 functions · [source at a30bb13](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/cli.py) · agents: [AG11](../../03_Agent_Documentation/Individual_Agent_Manuals/AG11_Nova2_VLA_Controller.md) · status: Implemented · needs hardware validation

> Command line.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| **class `Cell`** | [36–49](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/cli.py#L36-L49) |  |  | Everything a session holds open; close() releases it all. |  |  |
| `Cell.__init__` | [39–42](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/cli.py#L39-L42) | `()` |  |  |  |  |
| `Cell.close` | [44–49](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/cli.py#L44-L49) | `()` |  |  |  |  |
| `build` | [52–123](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/cli.py#L52-L123) | `(cfg, args, log=print)` | `Cell` |  | `Cell`, `nova2_vla/robot/fake.py:FakeNova2Controller`, `nova2_vla/robot/nova2.py:Nova2`, `nova2_vla/sim.py:SimWorld`, `nova2_vla/robot/gripper.py:Gripper`, `nova2_vla/sim.py:SimGripper`, `nova2_vla/perception/cameras.py:CameraRig`, `nova2_vla/sim.py:SimCamera` (+13) |  |
| `_session` | [126–147](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/cli.py#L126-L147) | `(cfg, args, body)` |  | Open the cell, run body(cell), stop the robot on anything unexpected. | `build`, `_stop` |  |
| `_stop` | [150–155](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/cli.py#L150-L155) | `(s)` |  |  |  |  |
| `_print_result` | [158–160](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/cli.py#L158-L160) | `(r)` |  |  |  |  |
| `cmd_run` | [165–166](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/cli.py#L165-L166) | `(cfg, args)` |  |  | `_session`, `_print_result` |  |
| `cmd_shell` | [169–189](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/cli.py#L169-L189) | `(cfg, args)` |  |  | `_print_result`, `_session` |  |
| `cmd_list` | [192–205](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/cli.py#L192-L205) | `(cfg, args)` |  |  | `nova2_vla/task.py:ObjectLibrary` |  |
| **class `_CheckStop`** | [208–209](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/cli.py#L208-L209) | bases: Exception |  | The robot is in a state where reading it further isn't allowed. |  |  |
| `cmd_check` | [212–295](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/cli.py#L212-L295) | `(cfg, args)` |  |  | `nova2_vla/pipeline.py:PickPlaceCell`, `nova2_vla/robot/nova2.py:Nova2`, `nova2_vla/twin.py:fk` |  |
| `cmd_capture_refs` | [298–327](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/cli.py#L298-L327) | `(cfg, args)` |  |  | `nova2_vla/perception/grounding.py:SceneContext`, `nova2_vla/perception/grounding.py:crop`, `_session` |  |
| `cmd_collect` | [330–340](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/cli.py#L330-L340) | `(cfg, args)` |  |  | `nova2_vla/collect.py:collect`, `_session` |  |
| `cmd_train` | [343–346](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/cli.py#L343-L346) | `(cfg, args)` |  |  | `nova2_vla/train.py:run` |  |
| `_jog_session` | [349–416](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/cli.py#L349-L416) | `(cfg, args, body, table_tip_clearance=-0.003)` |  | One connection to the robot for the whole command: enable it, give body(robot, jogger) a Jogger (keys / drag mode) over that connection, stop the robot on anything unexpected. | `nova2_vla/robot/fake.py:FakeNova2Controller`, `nova2_vla/robot/nova2.py:Nova2`, `nova2_vla/robot/gripper.py:Gripper`, `nova2_vla/twin.py:FakeGripper`, `nova2_vla/robot/gripper.py:make_gripper`, `nova2_vla/twin.py:TableConstraint`, `nova2_vla/jog.py:KeyReader`, `nova2_vla/jog.py:Jogger` (+1) |  |
| `_stop_robot` | [419–423](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/cli.py#L419-L423) | `(robot)` |  |  |  |  |
| `cmd_jog` | [426–437](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/cli.py#L426-L437) | `(cfg, args)` |  |  | `_jog_session` |  |
| `cmd_measure_table` | [440–459](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/cli.py#L440-L459) | `(cfg, args)` |  |  | `nova2_vla/teach.py:measure_table`, `nova2_vla/teach.py:write_table_z`, `_jog_session` |  |
| `cmd_teach_location` | [462–485](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/cli.py#L462-L485) | `(cfg, args)` |  |  | `nova2_vla/teach.py:teach_location`, `_jog_session`, `nova2_vla/pipeline.py:PickPlaceCell` |  |
| `main` | [488–558](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/cli.py#L488-L558) | `(argv=None)` |  |  | `nova2_vla/config.py:load_config` |  |

## `nova2_vla/collect.py`

91 lines · 0 classes, 0 methods, 4 functions · [source at a30bb13](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/collect.py) · agents: [AG11](../../03_Agent_Documentation/Individual_Agent_Manuals/AG11_Nova2_VLA_Controller.md) · status: Implemented · needs hardware validation

> Collecting grasp demonstrations for fine-tuning the VLA, with the cell resetting itself: every episode picks the product from wherever it lies and puts it down at a random free spot on the table, ready for the next one.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `default_area` | [23–27](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/collect.py#L23-L27) | `(cell, margin=0.12)` |  | Table area under the wrist camera at home, +-margin around its axis. |  |  |
| `object_centers` | [30–41](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/collect.py#L30-L41) | `(cell)` |  | xy of everything on the table, seen from home. | `nova2_vla/perception/grounding.py:SceneContext`, `nova2_vla/perception/localize.py:localize` |  |
| `free_spot` | [44–61](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/collect.py#L44-L61) | `(cell, area, min_dist=0.08, tries=300, rng=None)` | `Location` |  | `object_centers`, `nova2_vla/task.py:Location`, `nova2_vla/task.py:TaskError` |  |
| `collect` | [64–91](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/collect.py#L64-L91) | `(cell, spec, episodes, mode='scripted', area=None, max_failures_in_row=5, log=print)` |  |  | `nova2_vla/task.py:TaskError`, `default_area`, `free_spot` |  |

## `nova2_vla/config.py`

242 lines · 10 classes, 2 methods, 3 functions · [source at a30bb13](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/config.py) · agents: [AG11](../../03_Agent_Documentation/Individual_Agent_Manuals/AG11_Nova2_VLA_Controller.md) · status: Implemented · needs hardware validation

> Cell configuration: one YAML file (config/cell.yaml) describing the robot, gripper, cameras, perception, VLA policy, pick strategy and safety limits. Every key has a default here; the YAML only overrides what differs. Unknown keys are an error, so a typo can't silently fall back to a default.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| **class `ConfigError`** | [16–17](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/config.py#L16-L17) | bases: ValueError |  |  |  |  |
| **class `RobotConfig`** `@dataclass` | [21–35](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/config.py#L21-L35) |  |  |  |  |  |
| **class `GripperConfig`** `@dataclass` | [40–45](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/config.py#L40-L45) |  |  |  |  |  |
| **class `CameraConfig`** `@dataclass` | [49–58](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/config.py#L49-L58) |  |  |  |  |  |
| **class `PerceptionConfig`** `@dataclass` | [62–72](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/config.py#L62-L72) |  |  |  |  |  |
| **class `VLAConfig`** `@dataclass` | [76–87](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/config.py#L76-L87) |  |  |  |  |  |
| **class `PickConfig`** `@dataclass` | [91–98](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/config.py#L91-L98) |  |  |  |  |  |
| **class `SafetyConfig`** `@dataclass` | [102–114](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/config.py#L102-L114) |  |  |  |  |  |
| **class `PathsConfig`** `@dataclass` | [118–123](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/config.py#L118-L123) |  |  |  |  |  |
| **class `CellConfig`** `@dataclass` | [127–147](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/config.py#L127-L147) |  |  |  |  |  |
| `CellConfig.path` | [138–140](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/config.py#L138-L140) | `(p)` |  |  |  |  |
| `CellConfig.wrist_camera` `@property` | [143–147](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/config.py#L143-L147) | `()` | `str` |  | `ConfigError` |  |
| `_build` | [150–166](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/config.py#L150-L166) | `(data, where)` |  |  | `ConfigError` |  |
| `load_config` | [169–200](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/config.py#L169-L200) | `(path=None, overrides: Optional[dict]=None)` | `CellConfig` | Read a cell YAML (None = all defaults); `overrides` is a nested dict applied on top (used by the command line). | `ConfigError`, `_build`, `CellConfig`, `validate` |  |
| `validate` | [203–242](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/config.py#L203-L242) | `(cfg: CellConfig)` |  |  | `ConfigError` |  |

## `nova2_vla/data/__init__.py`

3 lines · 0 classes, 0 methods, 0 functions · [source at a30bb13](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/data/__init__.py) · agents: [AG11](../../03_Agent_Documentation/Individual_Agent_Manuals/AG11_Nova2_VLA_Controller.md) · status: Implemented · needs hardware validation


*No functions or classes (module-level code only).*

## `nova2_vla/data/recorder.py`

154 lines · 2 classes, 10 methods, 1 functions · [source at a30bb13](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/data/recorder.py) · agents: [AG11](../../03_Agent_Documentation/Individual_Agent_Manuals/AG11_Nova2_VLA_Controller.md) · status: Implemented · needs hardware validation

> Recording grasp episodes as a LeRobot dataset (v3 format), ready for `lerobot-train`.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `dataset_features` | [27–36](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/data/recorder.py#L27-L36) | `(camera_shapes: Dict[str, tuple], use_videos=True)` |  |  |  |  |
| **class `EpisodeRecorder`** | [39–105](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/data/recorder.py#L39-L105) |  |  | Streams frames into a LeRobotDataset; each frame is written once the next one (its action) is known, so memory stays constant. |  |  |
| `EpisodeRecorder.__init__` | [43–68](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/data/recorder.py#L43-L68) | `(root, repo_id, fps, camera_shapes, use_videos=True, min_frames=10, dataset=None)` |  |  | `dataset_features` |  |
| `EpisodeRecorder.begin` | [70–72](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/data/recorder.py#L70-L72) | `(task: str)` |  |  |  |  |
| `EpisodeRecorder.add` | [74–80](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/data/recorder.py#L74-L80) | `(images: Dict[str, np.ndarray], state, gripper_command: float)` |  |  | `EpisodeRecorder._write` |  |
| `EpisodeRecorder.end` | [82–95](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/data/recorder.py#L82-L95) | `(keep: bool)` | `bool` | Close the episode; returns True if it was saved. | `EpisodeRecorder._write` |  |
| `EpisodeRecorder.close` | [97–98](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/data/recorder.py#L97-L98) | `()` |  |  |  |  |
| `EpisodeRecorder._write` | [100–105](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/data/recorder.py#L100-L105) | `(images, state, action)` |  |  |  |  |
| **class `Sampler`** | [108–154](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/data/recorder.py#L108-L154) |  |  | Background thread feeding the recorder at its fps from the cameras, the robot's joints and the gripper. |  |  |
| `Sampler.__init__` | [112–116](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/data/recorder.py#L112-L116) | `(recorder: EpisodeRecorder, rig, robot, gripper, log=print)` |  |  |  |  |
| `Sampler.start` | [118–124](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/data/recorder.py#L118-L124) | `(task)` |  |  |  |  |
| `Sampler.finish` | [126–136](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/data/recorder.py#L126-L136) | `(keep: bool)` | `bool` |  |  |  |
| `Sampler._run` | [138–154](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/data/recorder.py#L138-L154) | `()` |  |  |  |  |

## `nova2_vla/geometry.py`

38 lines · 0 classes, 0 methods, 6 functions · [source at a30bb13](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/geometry.py) · agents: [AG11](../../03_Agent_Documentation/Individual_Agent_Manuals/AG11_Nova2_VLA_Controller.md) · status: Implemented · needs hardware validation

> Small pose helpers on top of the twin's kinematics (metres, radians unless a name says _deg; joint vectors are servo degrees).


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `tool_pose` | [11–13](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/geometry.py#L11-L13) | `(q_servo_deg)` |  | Tool tip pose in the base frame at these servo angles. | `nova2_vla/twin.py:fk` |  |
| `camera_pose` | [16–18](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/geometry.py#L16-L18) | `(q_servo_deg)` |  | Wrist camera pose (optical frame: z = view axis) in the base frame. | `nova2_vla/twin.py:fk` |  |
| `tool_down` | [21–24](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/geometry.py#L21-L24) | `(x, y, z, yaw_rad)` |  | Tool tip at (x, y, z) pointing straight down, tool x turned yaw_rad about the base z. | `nova2_vla/twin.py:pose`, `nova2_vla/twin.py:rot_z`, `nova2_vla/twin.py:rot_x` |  |
| `yaw_of` | [27–29](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/geometry.py#L27-L29) | `(T)` |  | Heading of a frame's x axis about the base z [rad]. |  |  |
| `tilt_deg` | [32–34](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/geometry.py#L32-L34) | `(T)` |  | Angle between the frame's z axis and straight down [deg]. |  |  |
| `home_servo_deg` | [37–38](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/geometry.py#L37-L38) | `()` |  |  |  |  |

## `nova2_vla/jog.py`

176 lines · 3 classes, 14 methods, 0 functions · [source at a30bb13](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/jog.py) · agents: [AG11](../../03_Agent_Documentation/Individual_Agent_Manuals/AG11_Nova2_VLA_Controller.md) · status: Implemented · needs hardware validation

> Moving the arm without a teach pendant, over the cell's single TCP connection: key presses move the gripper tip in small steps through the digital twin's IK (each step a MovJ to the IK joints -- the command your nova2_control.py uses), or drag mode lets you guide the arm by hand. Used by `jog`, `measure-table` and `teach-location`.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| **class `JogAborted`** | [26–27](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/jog.py#L26-L27) | bases: Exception |  |  |  |  |
| **class `KeyReader`** | [30–60](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/jog.py#L30-L60) |  |  | Single key presses from the terminal (no Enter needed); falls back to reading lines when stdin is not a terminal (an empty line = Enter). |  |  |
| `KeyReader.__init__` | [34–37](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/jog.py#L34-L37) | `(stream=None)` |  |  |  |  |
| `KeyReader.__enter__` | [39–45](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/jog.py#L39-L45) | `()` |  |  |  |  |
| `KeyReader.__exit__` | [47–50](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/jog.py#L47-L50) | `(*exc)` |  |  |  |  |
| `KeyReader.get` | [52–60](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/jog.py#L52-L60) | `()` |  |  |  |  |
| **class `Jogger`** | [63–176](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/jog.py#L63-L176) |  |  |  |  |  |
| `Jogger.__init__` | [64–71](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/jog.py#L64-L71) | `(robot, keys, gripper=None, table=None, home=None, speed=10, log=print)` |  | table: a TableConstraint every step is checked against (None = unchecked: go down in 1 mm steps near the table). |  |  |
| `Jogger.tip` | [73–75](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/jog.py#L73-L75) | `()` |  |  | `nova2_vla/geometry.py:tool_pose` |  |
| `Jogger.show` | [77–83](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/jog.py#L77-L83) | `()` |  |  | `Jogger.tip`, `nova2_vla/geometry.py:yaw_of`, `nova2_vla/geometry.py:tilt_deg` |  |
| `Jogger.position` | [85–112](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/jog.py#L85-L112) | `(prompt, show_help=True)` |  | Let the operator move the arm until they press Enter. | `Jogger.show`, `JogAborted`, `Jogger.move`, `Jogger.drag`, `Jogger.grip`, `Jogger.go_home` |  |
| `Jogger.move` | [114–138](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/jog.py#L114-L138) | `(dx, dy, dz, dyaw, lin=None, ang=None)` |  | One step of the tool tip in the base frame (and a turn about the vertical through the tip), as a joint move to the IK solution. | `Jogger.tip`, `nova2_vla/twin.py:pose`, `nova2_vla/twin.py:rot_z`, `nova2_vla/twin.py:solve_ik`, `Jogger.show` |  |
| `Jogger.up` | [140–142](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/jog.py#L140-L142) | `(metres)` |  | Straight up (e.g. | `Jogger.move` |  |
| `Jogger.drag` | [144–151](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/jog.py#L144-L151) | `(on)` |  |  |  |  |
| `Jogger.grip` | [153–162](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/jog.py#L153-L162) | `(close)` |  |  |  |  |
| `Jogger.go_home` | [164–172](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/jog.py#L164-L172) | `()` |  |  | `Jogger.show` |  |
| `Jogger.close` | [174–176](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/jog.py#L174-L176) | `()` |  |  | `Jogger.drag` |  |

## `nova2_vla/perception/__init__.py`

10 lines · 0 classes, 0 methods, 0 functions · [source at a30bb13](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/perception/__init__.py) · agents: [AG11](../../03_Agent_Documentation/Individual_Agent_Manuals/AG11_Nova2_VLA_Controller.md) · status: Implemented · needs hardware validation


*No functions or classes (module-level code only).*

## `nova2_vla/perception/cameras.py`

218 lines · 6 classes, 22 methods, 1 functions · [source at a30bb13](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/perception/cameras.py) · agents: [AG11](../../03_Agent_Documentation/Individual_Agent_Manuals/AG11_Nova2_VLA_Controller.md) · status: Implemented · needs hardware validation

> Cameras. Each runs a grabber thread and keeps only its newest frame, so the control loop never reads a stale, buffered image.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| **class `CameraError`** | [25–26](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/perception/cameras.py#L25-L26) | bases: RuntimeError |  |  |  |  |
| **class `Frame`** `@dataclass` | [30–34](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/perception/cameras.py#L30-L34) |  |  |  |  |  |
| **class `ThreadedCamera`** | [37–95](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/perception/cameras.py#L37-L95) |  |  |  |  |  |
| `ThreadedCamera.__init__` | [38–44](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/perception/cameras.py#L38-L44) | `(name, cfg)` |  |  |  |  |
| `ThreadedCamera.start` | [46–51](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/perception/cameras.py#L46-L51) | `()` |  |  | `ThreadedCamera._open`, `ThreadedCamera.read` |  |
| `ThreadedCamera._loop` | [53–64](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/perception/cameras.py#L53-L64) | `()` |  |  | `ThreadedCamera._grab` |  |
| `ThreadedCamera.read` | [66–80](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/perception/cameras.py#L66-L80) | `(newer_than: float=None, timeout=2.0)` | `Frame` | Newest frame; with newer_than, wait for one taken after that time.monotonic() stamp (e.g. | `CameraError` |  |
| `ThreadedCamera.stop` | [82–86](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/perception/cameras.py#L82-L86) | `()` |  |  | `ThreadedCamera._close` |  |
| `ThreadedCamera._open` | [88–89](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/perception/cameras.py#L88-L89) | `()` |  |  |  |  |
| `ThreadedCamera._grab` | [91–92](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/perception/cameras.py#L91-L92) | `()` | `Frame` |  |  |  |
| `ThreadedCamera._close` | [94–95](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/perception/cameras.py#L94-L95) | `()` |  |  |  |  |
| **class `RealSenseCamera`** | [98–137](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/perception/cameras.py#L98-L137) | bases: ThreadedCamera |  |  |  |  |
| `RealSenseCamera._open` | [99–119](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/perception/cameras.py#L99-L119) | `()` |  |  | `CameraError` |  |
| `RealSenseCamera._grab` | [121–131](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/perception/cameras.py#L121-L131) | `()` |  |  | `Frame` |  |
| `RealSenseCamera._close` | [133–137](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/perception/cameras.py#L133-L137) | `()` |  |  |  |  |
| **class `OpenCVCamera`** | [140–163](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/perception/cameras.py#L140-L163) | bases: ThreadedCamera |  |  |  |  |
| `OpenCVCamera._open` | [141–151](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/perception/cameras.py#L141-L151) | `()` |  |  | `CameraError` |  |
| `OpenCVCamera._grab` | [153–160](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/perception/cameras.py#L153-L160) | `()` |  |  | `CameraError`, `Frame` |  |
| `OpenCVCamera._close` | [162–163](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/perception/cameras.py#L162-L163) | `()` |  |  |  |  |
| `intrinsics_from_fov` | [166–168](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/perception/cameras.py#L166-L168) | `(width, height, hfov_deg=69.0)` |  |  |  |  |
| **class `CameraRig`** | [171–218](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/perception/cameras.py#L171-L218) |  |  | All cameras of the cell, by name. |  |  |
| `CameraRig.__init__` | [174–176](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/perception/cameras.py#L174-L176) | `(cameras: Dict[str, object], configs)` |  |  |  |  |
| `CameraRig.from_config` `@classmethod` | [179–190](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/perception/cameras.py#L179-L190) | `(cfg, sim=None)` |  |  | `RealSenseCamera`, `OpenCVCamera`, `CameraError` |  |
| `CameraRig.start` | [192–195](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/perception/cameras.py#L192-L195) | `()` |  |  |  |  |
| `CameraRig.stop` | [197–199](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/perception/cameras.py#L197-L199) | `()` |  |  |  |  |
| `CameraRig.read` | [201–202](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/perception/cameras.py#L201-L202) | `(name, newer_than=None)` | `Frame` |  |  |  |
| `CameraRig.read_all` | [204–205](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/perception/cameras.py#L204-L205) | `(names=None, newer_than=None)` | `Dict[str, Frame]` |  | `CameraRig.read` |  |
| `CameraRig.shapes` | [207–208](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/perception/cameras.py#L207-L208) | `(names=None)` |  |  |  |  |
| `CameraRig.T_base_camera` | [210–218](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/perception/cameras.py#L210-L218) | `(name, q_servo_deg)` |  | Pose of a wrist camera's optical frame at these joints. | `CameraError`, `nova2_vla/geometry.py:camera_pose`, `nova2_vla/twin.py:pose`, `nova2_vla/twin.py:rot_z` |  |

## `nova2_vla/perception/grounding.py`

322 lines · 8 classes, 14 methods, 6 functions · [source at a30bb13](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/perception/grounding.py) · agents: [AG11](../../03_Agent_Documentation/Individual_Agent_Manuals/AG11_Nova2_VLA_Controller.md) · status: Implemented · needs hardware validation

> Find "the object named X" in the wrist camera image using only the reference photos in objects/X/ -- no training per product.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| **class `SceneContext`** `@dataclass` | [38–42](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/perception/grounding.py#L38-L42) |  |  | What the depth proposer needs to know about the camera. |  |  |
| **class `Candidate`** `@dataclass(eq=False)` | [46–51](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/perception/grounding.py#L46-L51) |  |  |  |  |  |
| **class `FindResult`** `@dataclass` | [55–59](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/perception/grounding.py#L55-L59) |  |  |  |  |  |
| `box_iou` | [62–67](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/perception/grounding.py#L62-L67) | `(a, b)` |  |  |  |  |
| `merge_candidates` | [70–78](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/perception/grounding.py#L70-L78) | `(cands: List[Candidate], iou=0.5)` | `List[Candidate]` | Non-maximum suppression across proposers; a box with a mask wins over one without, then the higher proposal score. | `box_iou` |  |
| `square_pad` | [81–90](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/perception/grounding.py#L81-L90) | `(rgb, value=BACKGROUND)` |  | Letterbox to a square so encoders that centre-crop keep the whole object. |  |  |
| `crop` | [93–110](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/perception/grounding.py#L93-L110) | `(rgb, box, pad=0.1, min_size=16, mask=None)` |  | The box (plus pad) cut from rgb. |  |  |
| **class `DepthProposer`** | [115–139](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/perception/grounding.py#L115-L139) |  |  |  |  |  |
| `DepthProposer.__init__` | [118–119](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/perception/grounding.py#L118-L119) | `(min_height=0.006, min_area_px=150, max_area_frac=0.5)` |  |  |  |  |
| `DepthProposer.propose` | [121–139](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/perception/grounding.py#L121-L139) | `(frame, ctx: SceneContext)` | `List[Candidate]` |  | `nova2_vla/perception/localize.py:height_map`, `Candidate` |  |
| **class `Owlv2Proposer`** | [142–183](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/perception/grounding.py#L142-L183) |  |  |  |  |  |
| `Owlv2Proposer.__init__` | [146–150](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/perception/grounding.py#L146-L150) | `(model='google/owlv2-base-patch1..., device='cuda', top_k=25, min_score=0.1, max_area_f...)` |  |  |  |  |
| `Owlv2Proposer._load` | [152–158](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/perception/grounding.py#L152-L158) | `()` |  |  |  |  |
| `Owlv2Proposer.propose` | [160–183](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/perception/grounding.py#L160-L183) | `(frame, ctx: SceneContext, description: str=None)` | `List[Candidate]` |  | `Owlv2Proposer._load`, `Candidate`, `merge_candidates` |  |
| **class `Dinov2Embedder`** | [188–216](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/perception/grounding.py#L188-L216) |  |  |  |  |  |
| `Dinov2Embedder.__init__` | [191–193](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/perception/grounding.py#L191-L193) | `(model='facebook/dinov2-base', device='cuda', batch=32)` |  |  |  |  |
| `Dinov2Embedder._load` | [195–201](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/perception/grounding.py#L195-L201) | `()` |  |  |  |  |
| `Dinov2Embedder.embed` | [203–216](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/perception/grounding.py#L203-L216) | `(images: List[np.ndarray])` | `np.ndarray` |  | `Dinov2Embedder._load` |  |
| **class `ColorHistEmbedder`** | [219–236](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/perception/grounding.py#L219-L236) |  |  | Hue-saturation histogram. |  |  |
| `ColorHistEmbedder.__init__` | [224–225](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/perception/grounding.py#L224-L225) | `(bins=(18, 8))` |  |  |  |  |
| `ColorHistEmbedder.embed` | [227–236](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/perception/grounding.py#L227-L236) | `(images: List[np.ndarray])` | `np.ndarray` |  |  |  |
| **class `ReferenceObjectFinder`** | [241–296](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/perception/grounding.py#L241-L296) |  |  |  |  |  |
| `ReferenceObjectFinder.__init__` | [242–248](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/perception/grounding.py#L242-L248) | `(proposers, embedder, min_similarity=0.55, ambiguity_margin=0.03, crop_pad=0.1)` |  |  |  |  |
| `ReferenceObjectFinder.reference_embeddings` | [250–261](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/perception/grounding.py#L250-L261) | `(spec)` | `np.ndarray` |  | `square_pad` |  |
| `ReferenceObjectFinder.propose` | [263–273](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/perception/grounding.py#L263-L273) | `(frame, ctx, description=None)` | `List[Candidate]` |  | `merge_candidates` |  |
| `ReferenceObjectFinder.find` | [275–296](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/perception/grounding.py#L275-L296) | `(spec, frame, ctx: SceneContext)` | `FindResult` |  | `ReferenceObjectFinder.propose`, `FindResult`, `ReferenceObjectFinder.reference_embeddings`, `square_pad`, `crop` |  |
| `make_finder` | [299–308](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/perception/grounding.py#L299-L308) | `(pcfg)` | `ReferenceObjectFinder` |  | `DepthProposer`, `Owlv2Proposer`, `Dinov2Embedder`, `ColorHistEmbedder`, `ReferenceObjectFinder` |  |
| `annotate` | [311–322](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/perception/grounding.py#L311-L322) | `(rgb, result: FindResult, path=None)` |  | Draw the candidates (grey), the target (green) and their scores. |  |  |

## `nova2_vla/perception/localize.py`

120 lines · 2 classes, 2 methods, 3 functions · [source at a30bb13](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/perception/localize.py) · agents: [AG11](../../03_Agent_Documentation/Individual_Agent_Manuals/AG11_Nova2_VLA_Controller.md) · status: Implemented · needs hardware validation

> From a 2D detection to the object's 3D pose in the robot base frame, using the wrist camera's aligned depth and the twin's camera FK:


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| **class `LocalizationError`** | [27–28](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/perception/localize.py#L27-L28) | bases: RuntimeError |  |  |  |  |
| **class `ObjectPose`** `@dataclass` | [32–45](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/perception/localize.py#L32-L45) |  |  |  |  |  |
| `ObjectPose.top_z` `@property` | [40–41](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/perception/localize.py#L40-L41) | `()` |  |  |  |  |
| `ObjectPose.xy` `@property` | [44–45](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/perception/localize.py#L44-L45) | `()` |  |  |  |  |
| `backproject` | [48–64](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/perception/localize.py#L48-L64) | `(depth, K, T_base_camera, region=None)` |  | Base-frame points (N, 3) and their pixel (v, u) for valid depth pixels; region = (x0, y0, x1, y1) limits it to a box. |  |  |
| `height_map` | [67–73](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/perception/localize.py#L67-L73) | `(depth, K, T_base_camera, table_z)` |  | Height of every pixel above the table [m] (NaN where no depth). | `backproject` |  |
| `localize` | [76–120](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/perception/localize.py#L76-L120) | `(box, depth, K, T_base_camera, table_z, mask=None, min_height=0.006, min_points=30)` |  | ObjectPose of the object in box (x0, y0, x1, y1), optionally limited to mask (HxW bool). | `LocalizationError`, `backproject`, `nova2_vla/twin.py:pose`, `ObjectPose` |  |

## `nova2_vla/pipeline.py`

578 lines · 5 classes, 28 methods, 1 functions · [source at a30bb13](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/pipeline.py) · agents: [AG11](../../03_Agent_Documentation/Individual_Agent_Manuals/AG11_Nova2_VLA_Controller.md) · status: Implemented · needs hardware validation

> PickPlaceCell: "pick the object 'X' place the 'Y'" from start to finish.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| **class `GraspFailed`** | [51–52](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/pipeline.py#L51-L52) | bases: RuntimeError |  |  |  |  |
| **class `ObjectNotFound`** | [55–56](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/pipeline.py#L55-L56) | bases: TaskError |  |  |  |  |
| **class `TaskResult`** `@dataclass` | [60–70](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/pipeline.py#L60-L70) |  |  |  |  |  |
| **class `GraspOutcome`** `@dataclass` | [74–78](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/pipeline.py#L74-L78) |  |  |  |  |  |
| `tool_error` | [81–85](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/pipeline.py#L81-L85) | `(q, T_target)` |  |  | `nova2_vla/geometry.py:tool_pose` |  |
| **class `PickPlaceCell`** | [88–578](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/pipeline.py#L88-L578) |  |  |  |  |  |
| `PickPlaceCell.__init__` | [89–110](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/pipeline.py#L89-L110) | `(cfg, robot, gripper, rig, finder, objects, locations, policy=None, recorder=None, reco...)` |  |  | `nova2_vla/geometry.py:home_servo_deg`, `nova2_vla/task.py:TaskError`, `nova2_vla/twin.py:TableConstraint` |  |
| `PickPlaceCell.log` | [112–114](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/pipeline.py#L112-L114) | `(msg)` |  |  |  |  |
| `PickPlaceCell.startup` | [117–129](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/pipeline.py#L117-L129) | `()` |  |  | `PickPlaceCell.log`, `PickPlaceCell.check_model`, `PickPlaceCell.go_home` |  |
| `PickPlaceCell.check_model` | [131–142](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/pipeline.py#L131-L142) | `()` |  | The controller's flange (GetPose, tool 0) must match the twin's FK of its joints, or every IK target would be off. | `nova2_vla/twin.py:fk`, `PickPlaceCell.log`, `nova2_vla/twin.py:DobotError` |  |
| `PickPlaceCell.move_j` | [144–152](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/pipeline.py#L144-L152) | `(q, what='MovJ', table=None)` |  | Joint move after checking its whole path against the table. | `nova2_vla/twin.py:IKError` |  |
| `PickPlaceCell.move_l` | [154–161](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/pipeline.py#L154-L161) | `(q, T_tool, what='MovL')` |  |  | `tool_error` |  |
| `PickPlaceCell.at_target` | [163–173](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/pipeline.py#L163-L173) | `(T_tool, what)` |  | Measure before using the gripper: joints (FK) and the controller's own flange position must both be at the target. | `tool_error`, `nova2_vla/twin.py:DobotError` |  |
| `PickPlaceCell.go_home` | [175–178](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/pipeline.py#L175-L178) | `()` |  |  | `PickPlaceCell.move_j` |  |
| `PickPlaceCell.straight_up` | [180–190](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/pipeline.py#L180-L190) | `(z_min, what='lift', table=None)` |  | MovL straight up from where the tool is to at least z_min. | `nova2_vla/geometry.py:tool_pose`, `nova2_vla/twin.py:solve_ik`, `PickPlaceCell.move_l` |  |
| `PickPlaceCell.run` | [193–199](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/pipeline.py#L193-L199) | `(text: str)` | `TaskResult` |  | `nova2_vla/task.py:parse_command`, `TaskResult`, `PickPlaceCell.pick_and_place` |  |
| `PickPlaceCell.pick_and_place` | [201–225](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/pipeline.py#L201-L225) | `(spec: ObjectSpec, loc: Location, strategy: str=None)` | `TaskResult` | strategy: None = pick.strategy from the config; also "human" (hand-guided grasp in drag mode, for recording demos). | `PickPlaceCell._run_dir`, `TaskResult`, `PickPlaceCell._pick_and_place`, `PickPlaceCell._save`, `PickPlaceCell.log`, `PickPlaceCell._recover` |  |
| `PickPlaceCell._pick_and_place` | [227–267](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/pipeline.py#L227-L267) | `(spec, loc, run_dir, result, strategy)` |  |  | `PickPlaceCell.log`, `PickPlaceCell.precheck_location`, `nova2_vla/task.py:TaskError`, `PickPlaceCell.vla_grasp`, `PickPlaceCell.scripted_grasp`, `PickPlaceCell.human_grasp`, `PickPlaceCell.go_home`, `PickPlaceCell.detect_and_plan` (+5) |  |
| `PickPlaceCell.lift_and_place` | [269–292](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/pipeline.py#L269-L292) | `(spec, loc, tip_z, result)` |  | Holding the object gripped at tool tip height tip_z: straight up, carry, lower onto loc, open, back up, home. | `nova2_vla/twin.py:TableConstraint`, `PickPlaceCell.straight_up`, `GraspFailed`, `PickPlaceCell.log`, `PickPlaceCell.plan_place`, `nova2_vla/twin.py:IKError`, `PickPlaceCell.move_j`, `PickPlaceCell.move_l` (+2) |  |
| `PickPlaceCell.precheck_location` | [295–317](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/pipeline.py#L295-L317) | `(loc: Location)` |  | Reachable at all? | `nova2_vla/task.py:TaskError`, `PickPlaceCell._place_yaws`, `nova2_vla/twin.py:plan_place`, `PickPlaceCell._place_agent`, `nova2_vla/geometry.py:tool_down` |  |
| `PickPlaceCell._place_yaws` | [319–320](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/pipeline.py#L319-L320) | `(loc)` |  |  |  |  |
| `PickPlaceCell._agent` | [322–327](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/pipeline.py#L322-L327) | `(**kw)` |  |  | `nova2_vla/twin.py:ManipulatorAgent` |  |
| `PickPlaceCell._place_agent` | [329–332](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/pipeline.py#L329-L332) | `()` |  |  | `PickPlaceCell._agent` |  |
| `PickPlaceCell.detect_and_plan` | [334–367](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/pipeline.py#L334-L367) | `(spec, run_dir, tag='detect')` |  |  | `nova2_vla/twin.py:DobotError`, `nova2_vla/perception/grounding.py:SceneContext`, `nova2_vla/perception/grounding.py:annotate`, `PickPlaceCell.log`, `ObjectNotFound`, `nova2_vla/perception/localize.py:localize`, `nova2_vla/geometry.py:yaw_of`, `nova2_vla/task.py:TaskError` (+1) |  |
| `PickPlaceCell.move_to_hover` | [369–381](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/pipeline.py#L369-L381) | `(hover)` |  |  | `nova2_vla/geometry.py:yaw_of`, `nova2_vla/geometry.py:tool_down`, `nova2_vla/twin.py:solve_ik`, `PickPlaceCell.move_j` |  |
| `PickPlaceCell.scripted_grasp` | [383–405](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/pipeline.py#L383-L405) | `(spec, plan)` | `GraspOutcome` |  | `PickPlaceCell._start_recording`, `PickPlaceCell.move_l`, `PickPlaceCell.at_target`, `GraspOutcome` |  |
| `PickPlaceCell.vla_grasp` | [407–486](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/pipeline.py#L407-L486) | `(spec, obj, hover)` | `GraspOutcome` |  | `nova2_vla/robot/safety.py:SafetyFilter`, `nova2_vla/robot/safety.py:PickZone`, `PickPlaceCell.log`, `PickPlaceCell._start_recording`, `nova2_vla/robot/servo.py:ServoStreamer`, `GraspOutcome`, `nova2_vla/policy/base.py:PolicyError`, `nova2_vla/geometry.py:tool_pose` |  |
| `PickPlaceCell.human_grasp` | [488–515](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/pipeline.py#L488-L515) | `(spec)` | `GraspOutcome` | A demonstration: the operator hand-guides the arm (drag mode) from the hover pose onto the object and back up, closing the gripper from the keyboard, while the recorder samples ca… | `PickPlaceCell._start_recording`, `nova2_vla/geometry.py:tool_pose`, `PickPlaceCell.log`, `GraspOutcome` |  |
| `PickPlaceCell.retreat` | [517–525](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/pipeline.py#L517-L525) | `(hover)` |  | After a failed grasp: open, straight up to the hover height, home. | `PickPlaceCell.straight_up`, `PickPlaceCell.log`, `PickPlaceCell.move_j`, `PickPlaceCell.go_home` |  |
| `PickPlaceCell.plan_place` | [527–546](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/pipeline.py#L527-L546) | `(loc, h_tip, q_lift, carry)` |  |  | `PickPlaceCell._place_agent`, `PickPlaceCell._place_yaws`, `nova2_vla/geometry.py:tool_down`, `nova2_vla/twin.py:plan_place`, `PickPlaceCell.log`, `nova2_vla/twin.py:IKError` |  |
| `PickPlaceCell._start_recording` | [548–551](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/pipeline.py#L548-L551) | `(spec)` |  |  |  |  |
| `PickPlaceCell._recover` | [553–567](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/pipeline.py#L553-L567) | `()` |  | After a failed task: gripper open unless holding, arm home. | `nova2_vla/geometry.py:tool_pose`, `PickPlaceCell.straight_up`, `PickPlaceCell.go_home`, `PickPlaceCell.log` |  |
| `PickPlaceCell._run_dir` | [570–574](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/pipeline.py#L570-L574) | `(obj, loc)` |  |  |  |  |
| `PickPlaceCell._save` `@staticmethod` | [577–578](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/pipeline.py#L577-L578) | `(run_dir: Path, result: TaskResult)` |  |  |  |  |

## `nova2_vla/policy/__init__.py`

10 lines · 0 classes, 0 methods, 1 functions · [source at a30bb13](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/policy/__init__.py) · agents: [AG11](../../03_Agent_Documentation/Individual_Agent_Manuals/AG11_Nova2_VLA_Controller.md) · status: Implemented · needs hardware validation


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `load_policy` | [4–7](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/policy/__init__.py#L4-L7) | `(path, device='cuda', cameras=None)` |  | A LeRobot checkpoint (local dir or Hub id) as a GraspPolicy. | `nova2_vla/policy/lerobot_policy.py:LeRobotVLA` |  |

## `nova2_vla/policy/base.py`

32 lines · 2 classes, 2 methods, 0 functions · [source at a30bb13](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/policy/base.py) · agents: [AG11](../../03_Agent_Documentation/Individual_Agent_Manuals/AG11_Nova2_VLA_Controller.md) · status: Implemented · needs hardware validation

> The contract between the cell and any grasp policy.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| **class `GraspPolicy`** | [23–28](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/policy/base.py#L23-L28) | bases: Protocol |  |  |  |  |
| `GraspPolicy.reset` | [24](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/policy/base.py#L24) | `()` | `None` |  |  |  |
| `GraspPolicy.predict_chunk` | [26–28](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/policy/base.py#L26-L28) | `(images: Dict[str, np.ndarray], state: np.ndarray, task: str)` | `np.ndarray` | (H, 7) actions for the next H control steps. |  |  |
| **class `PolicyError`** | [31–32](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/policy/base.py#L31-L32) | bases: RuntimeError |  |  |  |  |

## `nova2_vla/policy/lerobot_policy.py`

104 lines · 1 classes, 4 methods, 0 functions · [source at a30bb13](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/policy/lerobot_policy.py) · agents: [AG11](../../03_Agent_Documentation/Individual_Agent_Manuals/AG11_Nova2_VLA_Controller.md) · status: Implemented · needs hardware validation

> Any LeRobot policy checkpoint as a GraspPolicy -- SmolVLA (fine-tuned from lerobot/smolvla_base) is the default for a 16 GB RTX 5080; pi0.5 / pi0 / GR00T / X-VLA checkpoints load the same way (LeRobot picks the class from the checkpoint's config.json).


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| **class `LeRobotVLA`** | [25–104](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/policy/lerobot_policy.py#L25-L104) |  |  |  |  |  |
| `LeRobotVLA.__init__` | [26–60](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/policy/lerobot_policy.py#L26-L60) | `(path, device='cuda', cameras=None)` |  |  | `nova2_vla/policy/base.py:PolicyError` |  |
| `LeRobotVLA.reset` | [62–66](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/policy/lerobot_policy.py#L62-L66) | `()` |  |  |  |  |
| `LeRobotVLA._observation` | [68–88](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/policy/lerobot_policy.py#L68-L88) | `(images, state)` |  |  | `nova2_vla/train.py:camera_rename_map`, `nova2_vla/policy/base.py:PolicyError` |  |
| `LeRobotVLA.predict_chunk` | [90–104](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/policy/lerobot_policy.py#L90-L104) | `(images, state, task)` |  |  | `LeRobotVLA._observation`, `nova2_vla/policy/base.py:PolicyError` |  |

## `nova2_vla/robot/__init__.py`

7 lines · 0 classes, 0 methods, 0 functions · [source at a30bb13](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/__init__.py) · agents: [AG11](../../03_Agent_Documentation/Individual_Agent_Manuals/AG11_Nova2_VLA_Controller.md) · status: Implemented · needs hardware validation


*No functions or classes (module-level code only).*

## `nova2_vla/robot/fake.py`

159 lines · 1 classes, 9 methods, 0 functions · [source at a30bb13](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/fake.py) · agents: [AG11](../../03_Agent_Documentation/Individual_Agent_Manuals/AG11_Nova2_VLA_Controller.md) · status: Tool · implemented

> FakeNova2Controller: the twin's fake controller (fake_dobot.py: dashboard commands, queue IDs, RobotMode, MovJ / MovL in a background thread) plus ServoJ, StartDrag / StopDrag and a real-time feedback port that pushes 1440-byte packets every 8 ms -- enough for dry runs and tests of the whole VLA loop with no robot.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| **class `FakeNova2Controller`** | [30–159](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/fake.py#L30-L159) | bases: FakeDobot |  |  |  |  |
| `FakeNova2Controller.__init__` | [31–51](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/fake.py#L31-L51) | `(joints=None, servo_deg_per_s=180.0, get_pose_style='keyword', selected_tool=0, frame_c...)` |  | get_pose_style: which GetPose forms this firmware accepts -- "keyword" (all), "positional" (GetPose(0,0) and GetPose()), "bare" (only GetPose(), in the selected tool: 0 = flange,… |  |  |
| `FakeNova2Controller.start` | [53–56](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/fake.py#L53-L56) | `()` |  |  |  |  |
| `FakeNova2Controller.stop` | [58–60](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/fake.py#L58-L60) | `()` |  |  |  |  |
| `FakeNova2Controller._accept_feedback` | [63–69](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/fake.py#L63-L69) | `()` |  |  |  |  |
| `FakeNova2Controller._serve` | [71–73](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/fake.py#L71-L73) | `(conn)` |  |  |  |  |
| `FakeNova2Controller._push_feedback` | [75–87](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/fake.py#L75-L87) | `(conn)` |  |  | `nova2_vla/twin.py:fk`, `nova2_vla/robot/feedback.py:build_packet` |  |
| `FakeNova2Controller._run` | [90–147](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/fake.py#L90-L147) | `(name, args)` |  |  | `nova2_vla/twin.py:fk` |  |
| `FakeNova2Controller._powered` | [149–152](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/fake.py#L149-L152) | `()` |  |  |  |  |
| `FakeNova2Controller.drag_to` | [154–159](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/fake.py#L154-L159) | `(joints)` |  | Tests: move the arm as a hand would in drag mode. |  |  |

## `nova2_vla/robot/feedback.py`

122 lines · 2 classes, 5 methods, 2 functions · [source at a30bb13](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/feedback.py) · agents: [AG11](../../03_Agent_Documentation/Individual_Agent_Manuals/AG11_Nova2_VLA_Controller.md) · status: Implemented · needs hardware validation

> Real-time feedback from the Nova 2 controller: port 30004 pushes a 1440-byte little-endian packet every 8 ms (TCP/IP guide V4, chapter 3). Only the fields used here are decoded.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| **class `Feedback`** `@dataclass` | [29–36](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/feedback.py#L29-L36) |  |  |  |  |  |
| `parse_packet` | [39–53](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/feedback.py#L39-L53) | `(buf: bytes)` | `Feedback` |  | `Feedback` |  |
| `build_packet` | [56–66](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/feedback.py#L56-L66) | `(q_actual, robot_mode=5, stamp_ms=0, tool_vector=(0,) * 6, q_target=None)` |  | A valid packet (for tests and the fake controller). |  |  |
| **class `RealtimeFeedback`** | [69–122](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/feedback.py#L69-L122) |  |  | Background reader of port 30004; .latest is the newest Feedback. |  |  |
| `RealtimeFeedback.__init__` | [72–78](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/feedback.py#L72-L78) | `(ip, port=30004, timeout=2.0)` |  |  |  |  |
| `RealtimeFeedback.start` | [80–85](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/feedback.py#L80-L85) | `()` |  |  |  |  |
| `RealtimeFeedback.stop` | [87–95](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/feedback.py#L87-L95) | `()` |  |  |  |  |
| `RealtimeFeedback.fresh` | [97–101](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/feedback.py#L97-L101) | `(max_age_s=0.1)` | `Optional[Feedback]` |  |  |  |
| `RealtimeFeedback._run` | [103–122](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/feedback.py#L103-L122) | `()` |  |  | `parse_packet` |  |

## `nova2_vla/robot/gripper.py`

50 lines · 1 classes, 6 methods, 1 functions · [source at a30bb13](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/gripper.py) · agents: [AG11](../../03_Agent_Documentation/Individual_Agent_Manuals/AG11_Nova2_VLA_Controller.md) · status: Implemented · needs hardware validation

> Gripper factory and a thin wrapper that also tracks the commanded state (0 = open, 1 = closed) for the policy's observation and for recording.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| **class `Gripper`** | [9–44](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/gripper.py#L9-L44) |  |  |  |  |  |
| `Gripper.__init__` | [10–14](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/gripper.py#L10-L14) | `(device, closed_position=255)` |  |  |  |  |
| `Gripper.open` | [16–19](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/gripper.py#L16-L19) | `(**kw)` |  |  |  |  |
| `Gripper.close` | [21–24](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/gripper.py#L21-L24) | `(**kw)` | `GripResult` |  |  |  |
| `Gripper.state` `@property` | [27–32](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/gripper.py#L27-L32) | `()` | `float` | Finger closure 0 (open) .. |  |  |
| `Gripper.set_torque` | [34–41](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/gripper.py#L34-L41) | `(limit: int)` |  | Squeeze for the next grip (Feetech 0..1000), e.g. |  |  |
| `Gripper.disconnect` | [43–44](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/gripper.py#L43-L44) | `()` |  |  |  |  |
| `make_gripper` | [47–50](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/gripper.py#L47-L50) | `(cfg)` | `Gripper` |  | `Gripper`, `nova2_vla/twin.py:FakeGripper`, `nova2_vla/twin.py:FeetechGripper` |  |

## `nova2_vla/robot/nova2.py`

237 lines · 1 classes, 16 methods, 2 functions · [source at a30bb13](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/nova2.py) · agents: [AG11](../../03_Agent_Documentation/Individual_Agent_Manuals/AG11_Nova2_VLA_Controller.md) · status: Implemented · needs hardware validation

> Nova 2 client for closed-loop control: the twin's DobotTCP (dashboard port 29999: enable, MovJ / MovL with reach checks, GetAngle, GetPose, alarms) plus what a learned policy needs:


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `_is_format_error` | [33–37](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/nova2.py#L33-L37) | `(e)` |  | ErrorIDs that mean "this firmware wants other parameters" (unknown command, parameter count, type or range). |  |  |
| `check_joints` | [40–47](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/nova2.py#L40-L47) | `(servo_deg)` |  |  | `nova2_vla/twin.py:DobotError` |  |
| **class `Nova2`** | [50–237](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/nova2.py#L50-L237) | bases: DobotTCP |  |  |  |  |
| `Nova2.__init__` | [51–58](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/nova2.py#L51-L58) | `(ip='x.x.x.x', port=29999, feedback_port=30004, realtime_feedback=False, **kw)` |  |  |  |  |
| `Nova2.connect` | [60–77](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/nova2.py#L60-L77) | `()` |  | Dashboard port 29999 -- and, only if realtime_feedback is on, port 30004 as a second connection. | `nova2_vla/twin.py:DobotError`, `nova2_vla/robot/feedback.py:RealtimeFeedback` |  |
| `Nova2.close` | [79–83](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/nova2.py#L79-L83) | `()` |  |  |  |  |
| `Nova2.joints` | [86–90](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/nova2.py#L86-L90) | `()` |  | Current joint angles [deg]: from port 30004 when it is fresh, else GetAngle. |  |  |
| `Nova2.get_pose` | [92–113](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/nova2.py#L92-L113) | `()` |  | Flange pose (user 0, tool 0): x y z [mm], rx ry rz [deg]. | `_is_format_error`, `Nova2._select_base_frames`, `nova2_vla/twin.py:DobotError` |  |
| `Nova2._select_base_frames` | [115–126](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/nova2.py#L115-L126) | `()` |  | The bare GetPose() reports in the global user / tool frames: make them the base frame and the bare flange (both are also the controller's defaults). |  |  |
| `Nova2.pose_hint` `@property` | [129–135](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/nova2.py#L129-L135) | `()` |  | Added to pose-mismatch errors when the controller can only report the pose in its global frames. |  |  |
| `Nova2.enable` | [137–166](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/nova2.py#L137-L166) | `(timeout=20.0, payload_kg=None, payload_center_mm=None, power_on_timeout=40.0)` |  | Power on (if needed) and enable, as the TCP/IP guide V4.6 orders it: RequestControl (caller) -&gt; PowerOn -&gt; ClearError -&gt; EnableRobot. | `nova2_vla/twin.py:DobotError`, `Nova2._enable_robot` |  |
| `Nova2._enable_robot` | [168–180](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/nova2.py#L168-L180) | `(payload_kg, payload_center_mm)` |  |  | `_is_format_error` |  |
| `Nova2.set_collision_level` | [182–191](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/nova2.py#L182-L191) | `(level)` |  | SetCollisionLevel(1..5): a queue command, so send it while idle. | `nova2_vla/twin.py:DobotError`, `_is_format_error` |  |
| `Nova2.mode_fast` | [193–195](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/nova2.py#L193-L195) | `()` |  |  |  |  |
| `Nova2.check_ok` | [197–206](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/nova2.py#L197-L206) | `(what='robot', allowed=None)` |  | Raise on alarm, collision, disable or power-off; with `allowed`, on any other mode outside it too (e.g. | `Nova2.mode_fast`, `nova2_vla/twin.py:DobotError` |  |
| `Nova2.wait_idle` | [208–219](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/nova2.py#L208-L219) | `(timeout=5.0, what='settle')` |  | Wait until the motion queue is empty (RobotMode 5). | `Nova2.check_ok`, `nova2_vla/twin.py:DobotError` |  |
| `Nova2.servo_j` | [222–230](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/nova2.py#L222-L230) | `(servo_deg, t=0.03, aheadtime=50.0, gain=500.0)` |  | One ServoJ set-point; the controller reaches it in t seconds. | `check_joints`, `nova2_vla/twin.py:DobotError` |  |
| `Nova2.start_drag` | [233–234](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/nova2.py#L233-L234) | `()` |  |  |  |  |
| `Nova2.stop_drag` | [236–237](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/nova2.py#L236-L237) | `()` |  |  |  |  |

## `nova2_vla/robot/safety.py`

120 lines · 3 classes, 5 methods, 0 functions · [source at a30bb13](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/safety.py) · agents: [AG11](../../03_Agent_Documentation/Individual_Agent_Manuals/AG11_Nova2_VLA_Controller.md) · status: Implemented · needs hardware validation

> SafetyFilter: every joint target a learned policy proposes passes through here before it reaches the robot. A VLA can output anything, so nothing it says is trusted:


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| **class `PickZone`** `@dataclass` | [36–39](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/safety.py#L36-L39) |  |  |  |  |  |
| **class `SafeTarget`** `@dataclass` | [43–50](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/safety.py#L43-L50) |  |  |  |  |  |
| `SafeTarget.rejected` `@property` | [49–50](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/safety.py#L49-L50) | `()` |  |  |  |  |
| **class `SafetyFilter`** | [53–120](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/safety.py#L53-L120) |  |  |  |  |  |
| `SafetyFilter.__init__` | [54–64](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/safety.py#L54-L64) | `(table: TableConstraint, max_step_deg=2.0, max_tilt_deg=45.0, workspace_x=(-0.65, 0.65)...)` |  |  |  |  |
| `SafetyFilter.set_zone` | [66–67](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/safety.py#L66-L67) | `(zone: Optional[PickZone])` |  |  |  |  |
| `SafetyFilter.problems` | [69–86](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/safety.py#L69-L86) | `(q)` | `List[str]` | Why joint target q (servo deg) is unsafe; [] = safe. | `nova2_vla/geometry.py:tool_pose`, `nova2_vla/geometry.py:tilt_deg` |  |
| `SafetyFilter.filter` | [88–120](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/safety.py#L88-L120) | `(q_ref, q_target)` | `SafeTarget` | q_ref: the last target that was sent (safe); q_target: the policy's proposal. | `SafeTarget`, `SafetyFilter.problems` |  |

## `nova2_vla/robot/servo.py`

112 lines · 1 classes, 9 methods, 0 functions · [source at a30bb13](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/servo.py) · agents: [AG11](../../03_Agent_Documentation/Individual_Agent_Manuals/AG11_Nova2_VLA_Controller.md) · status: Implemented · needs hardware validation

> ServoStreamer: sends ServoJ every `period` seconds, walking its set-point towards the latest goal at no more than `max_speed_deg_s` per joint. The policy loop only sets goals (at its own, slower rate); this thread turns them into a smooth, rate-limited stream and holds still when no new goal comes. Any controller error stops the stream and is re-raised to the caller on its next set_goal() / check().


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| **class `ServoStreamer`** | [18–112](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/servo.py#L18-L112) |  |  |  |  |  |
| `ServoStreamer.__init__` | [19–32](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/servo.py#L19-L32) | `(robot, period=0.03, max_speed_deg_s=45.0, aheadtime=50.0, gain=500.0, mode_check_every...)` |  |  |  |  |
| `ServoStreamer.start` | [35–43](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/servo.py#L35-L43) | `(q_start)` |  |  |  |  |
| `ServoStreamer.stop` | [45–49](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/servo.py#L45-L49) | `()` |  |  |  |  |
| `ServoStreamer.set_goal` | [51–57](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/servo.py#L51-L57) | `(q)` |  |  | `ServoStreamer.check` |  |
| `ServoStreamer.goal` `@property` | [60–62](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/servo.py#L60-L62) | `()` |  |  |  |  |
| `ServoStreamer.setpoint` `@property` | [65–67](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/servo.py#L65-L67) | `()` |  |  |  |  |
| `ServoStreamer.check` | [69–71](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/servo.py#L69-L71) | `()` |  |  |  |  |
| `ServoStreamer.settle` | [73–83](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/servo.py#L73-L83) | `(tol_deg=0.2, timeout=3.0)` |  | Wait until the set-point has reached the goal and the arm has followed it within tol_deg. | `ServoStreamer.check` |  |
| `ServoStreamer._run` | [86–112](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/servo.py#L86-L112) | `()` |  |  | `nova2_vla/twin.py:DobotError` |  |

## `nova2_vla/sim.py`

238 lines · 5 classes, 17 methods, 1 functions · [source at a30bb13](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/sim.py) · agents: [AG11](../../03_Agent_Documentation/Individual_Agent_Manuals/AG11_Nova2_VLA_Controller.md) · status: Tool · implemented

> A simulated cell for --dry-run and the tests: boxes on a table, a wrist camera rendered (RGB + depth) from the fake controller's joints through the twin's camera FK, a gripper that holds a box when its fingers close around one, and a stand-in for a trained VLA.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| **class `SimBox`** `@dataclass` | [24–37](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/sim.py#L24-L37) |  |  |  |  |  |
| `SimBox.T` | [36–37](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/sim.py#L36-L37) | `()` |  |  | `nova2_vla/twin.py:pose`, `nova2_vla/twin.py:rot_z` |  |
| **class `SimWorld`** `@dataclass` | [48–117](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/sim.py#L48-L117) |  |  |  |  |  |
| `SimWorld.__post_init__` | [53–55](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/sim.py#L53-L55) | `()` |  |  |  |  |
| `SimWorld.box` | [57–58](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/sim.py#L57-L58) | `(name)` |  |  |  |  |
| `SimWorld.update_held` | [60–66](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/sim.py#L60-L66) | `()` |  |  | `nova2_vla/geometry.py:tool_pose`, `nova2_vla/geometry.py:yaw_of` |  |
| `SimWorld.render` | [69–103](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/sim.py#L69-L103) | `(T_base_camera, K, width, height, rng=None)` |  |  | `SimWorld.update_held` |  |
| `SimWorld.reference_image` | [105–117](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/sim.py#L105-L117) | `(box: SimBox, size=160)` |  | A top-down picture of one box alone, for its objects/&lt;name&gt;/ folder. |  |  |
| **class `SimCamera`** | [120–140](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/sim.py#L120-L140) |  |  | Renders on every read (no thread): what the wrist camera would see now. |  |  |
| `SimCamera.__init__` | [123–126](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/sim.py#L123-L126) | `(name, cfg, world: SimWorld)` |  |  | `nova2_vla/perception/cameras.py:intrinsics_from_fov` |  |
| `SimCamera.start` | [128–129](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/sim.py#L128-L129) | `()` |  |  |  |  |
| `SimCamera.stop` | [131–132](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/sim.py#L131-L132) | `()` |  |  |  |  |
| `SimCamera.read` | [134–140](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/sim.py#L134-L140) | `(newer_than=None, timeout=2.0)` |  |  | `nova2_vla/geometry.py:camera_pose`, `nova2_vla/twin.py:pose`, `nova2_vla/perception/cameras.py:Frame` |  |
| **class `SimGripper`** | [143–179](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/sim.py#L143-L179) |  |  | Feetech-like gripper in the sim world: closing around a box holds it. |  |  |
| `SimGripper.__init__` | [146–149](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/sim.py#L146-L149) | `(world: SimWorld, max_opening=0.08)` |  |  |  |  |
| `SimGripper.open` | [151–157](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/sim.py#L151-L157) | `(speed=100, wait=True)` |  |  |  |  |
| `SimGripper.close` | [159–176](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/sim.py#L159-L176) | `(speed=50)` |  |  | `nova2_vla/geometry.py:tool_pose`, `nova2_vla/geometry.py:yaw_of`, `nova2_vla/twin.py:GripResult` |  |
| `SimGripper.disconnect` | [178–179](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/sim.py#L178-L179) | `()` |  |  |  |  |
| **class `MockGraspPolicy`** | [182–223](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/sim.py#L182-L223) |  |  | Stands in for a trained VLA in dry runs. |  |  |
| `MockGraspPolicy.__init__` | [189–190](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/sim.py#L189-L190) | `(world: SimWorld, horizon=15, step_m=0.01)` |  |  |  |  |
| `MockGraspPolicy.reset` | [192–193](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/sim.py#L192-L193) | `()` |  |  |  |  |
| `MockGraspPolicy.predict_chunk` | [195–223](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/sim.py#L195-L223) | `(images, state, task)` |  |  | `nova2_vla/geometry.py:tool_pose`, `nova2_vla/geometry.py:yaw_of`, `nova2_vla/twin.py:solve_ik`, `nova2_vla/geometry.py:tool_down` |  |
| `write_demo_objects` | [226–238](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/sim.py#L226-L238) | `(objects_dir, world: SimWorld)` |  | objects/&lt;box&gt;/ref_*.png reference pictures (taken from above, turned) for the sim boxes, as an operator would add a new product. |  |  |

## `nova2_vla/task.py`

249 lines · 6 classes, 13 methods, 3 functions · [source at a30bb13](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/task.py) · agents: [AG11](../../03_Agent_Documentation/Individual_Agent_Manuals/AG11_Nova2_VLA_Controller.md) · status: Implemented · needs hardware validation

> The operator's request and what it refers to.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| **class `TaskError`** | [39–40](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/task.py#L39-L40) | bases: ValueError |  |  |  |  |
| **class `Command`** `@dataclass` | [56–58](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/task.py#L56-L58) |  |  |  |  |  |
| `parse_command` | [61–67](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/task.py#L61-L67) | `(text: str)` | `Command` | 'pick the object 'x' place the 'y'' (and looser variants such as 'pick x and place it in y') -&gt; Command(x, y). | `TaskError`, `Command` |  |
| `_key` | [70–71](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/task.py#L70-L71) | `(name: str)` | `str` |  |  |  |
| `_lookup` | [74–82](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/task.py#L74-L82) | `(name, table: dict, what)` |  |  | `_key`, `TaskError` |  |
| **class `ObjectSpec`** `@dataclass` | [88–112](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/task.py#L88-L112) |  |  |  |  |  |
| `ObjectSpec.instruction` | [95–96](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/task.py#L95-L96) | `(template: str)` | `str` |  |  |  |
| `ObjectSpec.load_images` | [98–106](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/task.py#L98-L106) | `()` |  | Reference images as RGB uint8 arrays. |  |  |
| `ObjectSpec.stamp` `@property` | [109–112](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/task.py#L109-L112) | `()` |  | Changes whenever a reference image or object.json changes (cache key). |  |  |
| **class `ObjectLibrary`** | [115–144](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/task.py#L115-L144) |  |  |  |  |  |
| `ObjectLibrary.__init__` | [116–119](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/task.py#L116-L119) | `(root)` |  |  | `TaskError` |  |
| `ObjectLibrary.names` | [121–122](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/task.py#L121-L122) | `()` | `List[str]` |  | `ObjectLibrary._images` |  |
| `ObjectLibrary._images` `@staticmethod` | [125–126](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/task.py#L125-L126) | `(folder: Path)` |  |  |  |  |
| `ObjectLibrary.get` | [128–144](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/task.py#L128-L144) | `(name: str)` | `ObjectSpec` |  | `_lookup`, `ObjectLibrary._images`, `TaskError`, `ObjectSpec` |  |
| **class `Location`** `@dataclass` | [150–160](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/task.py#L150-L160) |  |  |  |  |  |
| `Location.xyz` `@property` | [159–160](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/task.py#L159-L160) | `()` |  |  |  |  |
| **class `LocationLibrary`** | [166–249](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/task.py#L166-L249) |  |  |  |  |  |
| `LocationLibrary.__init__` | [167–169](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/task.py#L167-L169) | `(locations: Dict[str, Location], source='(inline)')` |  |  |  |  |
| `LocationLibrary.names` | [171–172](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/task.py#L171-L172) | `()` |  |  |  |  |
| `LocationLibrary.get` | [174–175](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/task.py#L174-L175) | `(name: str)` | `Location` |  | `_lookup` |  |
| `LocationLibrary.load` `@classmethod` | [178–187](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/task.py#L178-L187) | `(path, table_z=None)` | `'LocationLibrary'` | table_z: the table height [m], for locations with "z": "table". | `TaskError`, `LocationLibrary.parse` |  |
| `LocationLibrary.parse` `@staticmethod` | [190–249](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/task.py#L190-L249) | `(data, source='locations', table_z=None)` | `Dict[str, Location]` |  | `TaskError`, `Location` |  |

## `nova2_vla/teach.py`

124 lines · 2 classes, 0 methods, 5 functions · [source at a30bb13](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/teach.py) · agents: [AG11](../../03_Agent_Documentation/Individual_Agent_Manuals/AG11_Nova2_VLA_Controller.md) · status: Implemented · needs hardware validation

> Teaching by touching: read where the gripper tip is straight from the robot's joints (twin FK), so no arithmetic (tool vs flange, fingertips, mm vs m) can go wrong.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| **class `TipReading`** `@dataclass` | [33–38](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/teach.py#L33-L38) |  |  |  |  |  |
| `read_tip` | [41–47](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/teach.py#L41-L47) | `(robot)` | `TipReading` |  | `nova2_vla/geometry.py:tool_pose`, `nova2_vla/twin.py:fk`, `TipReading`, `nova2_vla/geometry.py:yaw_of`, `nova2_vla/geometry.py:tilt_deg` |  |
| `_check_reading` | [50–56](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/teach.py#L50-L56) | `(r: TipReading, model_tol_mm, log)` |  |  | `nova2_vla/task.py:TaskError` |  |
| **class `TableMeasurement`** `@dataclass` | [60–64](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/teach.py#L60-L64) |  |  |  |  |  |
| `measure_table` | [67–83](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/teach.py#L67-L83) | `(robot, points=3, ask=input, log=print, model_tol_mm=3.0)` | `TableMeasurement` |  | `read_tip`, `_check_reading`, `TableMeasurement` |  |
| `write_table_z` | [86–93](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/teach.py#L86-L93) | `(config_path, z)` |  | Set robot.table_z_m in the cell YAML, keeping its comments. | `nova2_vla/task.py:TaskError` |  |
| `teach_location` | [96–124](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/teach.py#L96-L124) | `(robot, locations_file, name, z_reference='surface', table_z=None, ask=input, log=print...)` |  | Store where the tip is now as location `name`. | `read_tip`, `_check_reading` |  |

## `nova2_vla/train.py`

87 lines · 0 classes, 0 methods, 5 functions · [source at a30bb13](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/train.py) · agents: [AG11](../../03_Agent_Documentation/Individual_Agent_Manuals/AG11_Nova2_VLA_Controller.md) · status: Implemented · needs hardware validation

> Fine-tune a pretrained VLA on the demos recorded in this cell, through LeRobot's own trainer (`lerobot-train`).


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `dataset_cameras` | [24–26](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/train.py#L24-L26) | `(root)` |  |  |  |  |
| `camera_rename_map` | [29–43](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/train.py#L29-L43) | `(ours, expected)` |  | Our image keys -&gt; the base model's, in order, for the ones that don't already match. |  |  |
| `base_visual_keys` | [46–50](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/train.py#L46-L50) | `(base)` |  |  |  |  |
| `build_command` | [53–70](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/train.py#L53-L70) | `(cfg, base, steps, batch, output_dir, save_freq, extra=())` |  |  | `dataset_cameras`, `camera_rename_map`, `base_visual_keys` |  |
| `run` | [73–87](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/train.py#L73-L87) | `(cfg, base='lerobot/smolvla_base', steps=20000, batch=32, output_dir='outputs/train/nov...)` |  |  | `build_command` |  |

## `nova2_vla/twin.py`

44 lines · 0 classes, 0 methods, 0 functions · [source at a30bb13](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/twin.py) · agents: [AG11](../../03_Agent_Documentation/Individual_Agent_Manuals/AG11_Nova2_VLA_Controller.md) · status: Implemented · needs hardware validation

> Bridge to the Nova 2 digital twin (github.com/raghulrajg/manipulator-agent).


*No functions or classes (module-level code only).*

## `tests/test_perception.py`

87 lines · 0 classes, 0 methods, 7 functions · [source at a30bb13](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_perception.py) · agents: — · status: Test code


7 test functions and helpers: [`scene`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_perception.py#L20), [`_yaw_diff_mod180`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_perception.py#L30), [`test_find_and_localize_each_object`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_perception.py#L35), [`test_unknown_object_is_not_found`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_perception.py#L56), [`test_empty_table`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_perception.py#L65), [`test_localize_needs_depth`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_perception.py#L73), [`test_merge_prefers_masks`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_perception.py#L81)

## `tests/test_pipeline.py`

302 lines · 3 classes, 9 methods, 17 functions · [source at a30bb13](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_pipeline.py) · agents: — · status: Test code

> End-to-end dry runs: the real cell code over the fake Nova 2 controller (TCP), the rendered wrist camera and the simulated gripper.


26 test functions and helpers: [`make_cell`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_pipeline.py#L28), [`_at_home`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_pipeline.py#L48), [`_placed_at`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_pipeline.py#L52), [`test_vla_pick_and_place`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_pipeline.py#L58), [`test_scripted_pick_and_place_with_turned_place`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_pipeline.py#L69), [`StubbornPolicy.reset`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_pipeline.py#L83), [`StubbornPolicy.predict_chunk`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_pipeline.py#L86), [`ReckessPolicy.reset`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_pipeline.py#L93), [`ReckessPolicy.predict_chunk`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_pipeline.py#L96), [`test_vla_failure_falls_back_to_scripted`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_pipeline.py#L103), [`test_reckless_policy_never_breaks_the_table`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_pipeline.py#L113), [`test_object_not_found`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_pipeline.py#L129), [`_motions`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_pipeline.py#L139), [`test_unreachable_location_is_refused_before_moving`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_pipeline.py#L143), [`test_unknown_names_are_rejected`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_pipeline.py#L152), [`FakeDataset.__init__`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_pipeline.py#L161), [`FakeDataset.add_frame`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_pipeline.py#L164), [`FakeDataset.save_episode`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_pipeline.py#L167), [`FakeDataset.clear_episode_buffer`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_pipeline.py#L171), [`FakeDataset.finalize`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_pipeline.py#L175), [`test_recording_a_scripted_demo`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_pipeline.py#L179), [`test_recorder_drops_failed_and_short_episodes`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_pipeline.py#L201), [`test_hand_guided_demo`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_pipeline.py#L220), [`test_collect_resets_itself`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_pipeline.py#L261), [`test_cli_dry_run`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_pipeline.py#L280), [`test_place_below_the_table_is_explained`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_pipeline.py#L292)

## `tests/test_robot.py`

251 lines · 0 classes, 0 methods, 18 functions · [source at a30bb13](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_robot.py) · agents: — · status: Test code


18 test functions and helpers: [`test_feedback_packet_roundtrip`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_robot.py#L22), [`test_feedback_reader_resyncs_after_garbage`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_robot.py#L31), [`robot`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_robot.py#L58), [`test_servo_streamer_rate_limits_and_reaches_goal`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_robot.py#L67), [`test_servo_streamer_reports_collision`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_robot.py#L81), [`test_servoj_refuses_joint_limits`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_robot.py#L92), [`test_drag_mode`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_robot.py#L100), [`_q`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_robot.py#L113), [`test_safety_passes_small_safe_steps`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_robot.py#L117), [`test_safety_rejects_nan_and_shortens_big_steps`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_robot.py#L125), [`test_safety_never_goes_below_the_table`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_robot.py#L133), [`test_safety_pick_zone_and_tilt`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_robot.py#L143), [`test_get_pose_finds_the_firmware_form`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_robot.py#L159), [`test_bare_get_pose_selects_the_base_frames`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_robot.py#L179), [`test_enable_powers_on_a_powered_off_arm`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_robot.py#L203), [`test_enable_clears_an_alarm_and_reports_one_that_stays`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_robot.py#L221), [`test_streaming_stops_when_the_robot_leaves_idle_or_running`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_robot.py#L233), [`test_payload_config_is_checked`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_robot.py#L244)

## `tests/test_task.py`

117 lines · 0 classes, 0 methods, 10 functions · [source at a30bb13](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_task.py) · agents: — · status: Test code


10 test functions and helpers: [`test_parse_command`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_task.py#L18), [`test_parse_command_rejects`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_task.py#L24), [`_image`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_task.py#L29), [`test_object_library`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_task.py#L33), [`test_object_without_meta_uses_folder_name`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_task.py#L53), [`test_locations_mm_and_formats`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_task.py#L59), [`test_locations_flat_file_in_metres`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_task.py#L73), [`test_location_errors`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_task.py#L90), [`test_camera_rename_map`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_task.py#L95), [`test_location_on_the_table`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_task.py#L107)

## `tests/test_teach.py`

169 lines · 1 classes, 2 methods, 15 functions · [source at a30bb13](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_teach.py) · agents: — · status: Test code


17 test functions and helpers: [`ctrl`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_teach.py#L21), [`robot`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_teach.py#L28), [`_jog`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_teach.py#L34), [`test_measure_table_level`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_teach.py#L42), [`test_measure_table_uneven_uses_highest`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_teach.py#L48), [`test_measure_table_warns_on_tilt`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_teach.py#L56), [`test_write_table_z_keeps_comments`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_teach.py#L62), [`test_teach_location`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_teach.py#L75), [`test_teach_location_new_file`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_teach.py#L99), [`test_one_connection_for_all_readings`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_teach.py#L105), [`test_busy_controller_message`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_teach.py#L111), [`Keys.__init__`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_teach.py#L127), [`Keys.get`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_teach.py#L130), [`_jogger`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_teach.py#L134), [`test_jog_steps_the_tip`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_teach.py#L142), [`test_jog_stops_at_the_table`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_teach.py#L153), [`test_jog_x_aborts_and_drag_mode`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/tests/test_teach.py#L161)
