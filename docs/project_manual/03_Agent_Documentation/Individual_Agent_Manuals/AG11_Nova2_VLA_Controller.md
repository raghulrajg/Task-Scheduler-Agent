# AG11 — Nova 2 VLA pick-and-place controller

| Item | Value |
|---|---|
| Kind | Stand-alone cell controller for the Dobot Nova 2: a text task ("pick the object 'X' place the 'Y'") → find the product from reference photos → locate it in 3D → grasp with a vision-language-action (VLA) policy or a scripted top-down grasp → place at a taught location. |
| Repository | dobot-nova2-vla-control @ `a30bb13` (main). Package `nova2_vla/` (CLI, pipeline, perception, policy, robot, data, training), `config/cell.yaml`, `config/locations.json`, `objects/`, `tests/`, `docs/CONTROL.md`. |
| Uses | [manipulator-agent (AG10)](AG10_Manipulator_Agent.md) as git submodule `third_party/manipulator-agent` @ `ca758da` for the DH model, IK, table check, Dobot TCP client and gripper driver ([twin.py](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/twin.py#L1-L25); [README L18–20](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/README.md?plain=1#L18-L20)). |
| Runs on | An Ubuntu PC with a GPU (the README targets an RTX 5080, driver ≥ 570, CUDA ≥ 12.8, Python 3.12 for LeRobot 0.7, [README L79–103](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/README.md?plain=1#L79-L103)). |
| Relation to the scheduler | **None.** No MQTT; it is driven from its own command line. It is not on the `robots/<id>/<sub>/*` contract. |
| Status | `IMPLEMENTED` `TESTED-SIM`: `pytest` 75 passed and the dry-run pick works here (`VERIFIED`). `NEEDS-HW-VALIDATION`: commissioning (model check, table height, camera, gripper axis) is not recorded as done, and **no fine-tuned VLA checkpoint is configured** (`vla.policy_path: null`, [cell.yaml L51](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/config/cell.yaml#L51)), so a real run uses scripted grasps only ([cli.py L249](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/cli.py#L249)). |

## A. Overview

**How it works** ([README L22–41](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/README.md?plain=1#L22-L41)):

```mermaid
flowchart TD
    classDef impl fill:#e6f4ea,stroke:#1e7b34,color:#0b3d1a
    classDef partial fill:#fff4e0,stroke:#b26a00,color:#4a2c00
    classDef hw fill:#e3eefc,stroke:#1c4fa0,stroke-width:2px,color:#0d2a5c
    T["task text<br/>pick the object 'X' place the 'Y'"]:::impl --> R1["1 check Y reachable<br/>(IK + table check) — else refuse"]:::impl
    R1 --> R2["2 home: wrist RGB-D camera looks down"]:::impl
    R2 --> R3["3 FIND X: depth blobs + OWLv2 proposals,<br/>DINOv2 match against objects/X/*.png"]:::impl
    R3 --> R4["4 LOCATE X: depth + twin camera FK<br/>→ position, yaw, size"]:::impl
    R4 --> R5["5 PLAN: hover 15 cm above X,<br/>top-down grasp (twin IK, table-safe)"]:::impl
    R5 --> R6["6 GRASP: VLA 15 Hz → SafetyFilter → ServoJ 33 Hz<br/>fallback: scripted top-down grasp"]:::partial
    R6 --> R7["7 PLACE Y: up, carry (hanging part checked), lower, open, home"]:::impl
    R6 -.-> CTRL["Nova 2 controller<br/>TCP 29999 (one connection)"]:::hw
```

*Figure: VLA pick-and-place sequence. The grasp box is `PARTIAL` because no fine-tuned policy is configured.*

**Design rule.** The learned policy only moves the arm inside a small cylinder around the object; every action passes the [`SafetyFilter`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/safety.py#L53), and carry and place are planned with the twin's IK ([README L43–50](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/README.md?plain=1#L43-L50)).

**One controller connection.** Everything goes over one TCP connection to port 29999. The controller serves one client at a time, so **close manipulator-agent scripts, DobotStudio or a second `nova2_vla` first**. The 8 ms feedback port 30004 is off by default (`robot.realtime_feedback: false`, [cell.yaml L15](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/config/cell.yaml#L15)); joints are read with `GetAngle` ([README L120–127](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/README.md?plain=1#L120-L127)).

## B. Source mapping

| Element | Purpose |
|---|---|
| [`cli.main`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/cli.py#L488) | Sub-commands `run`, `shell`, `list`, `check`, `capture-refs`, `collect`, `train`, `jog`, `measure-table`, `teach-location`; global `--config`, `--dry-run` ([L491–535](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/cli.py#L491-L535)) |
| [`cli.build`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/cli.py#L52) | Assembles the cell: robot, gripper, cameras, finder, policy (mock policy in a dry run) |
| [`task.parse_command`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/task.py#L61), [`ObjectLibrary`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/task.py#L115), [`LocationLibrary`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/task.py#L166) | Command grammar, product folders, place locations |
| [`pipeline.PickPlaceCell`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/pipeline.py#L88) | The pick-and-place sequence and its failure handling |
| [`perception/grounding.py`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/perception/grounding.py): [`DepthProposer`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/perception/grounding.py#L115), [`Owlv2Proposer`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/perception/grounding.py#L142), [`Dinov2Embedder`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/perception/grounding.py#L188), [`ReferenceObjectFinder`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/perception/grounding.py#L241) | Find the product from reference photos |
| [`perception/localize.py`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/perception/localize.py) | 3D position, yaw and size from depth |
| [`policy/lerobot_policy.LeRobotVLA`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/policy/lerobot_policy.py#L25), [`load_policy`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/policy/__init__.py#L4) | LeRobot wrapper (SmolVLA by default) |
| [`robot/nova2.Nova2`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/nova2.py#L50) | Nova 2 client on top of the twin's `DobotTCP`: power-on, enable with payload, ServoJ, drag mode |
| [`robot/servo.ServoStreamer`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/servo.py#L18), [`robot/safety.SafetyFilter`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/safety.py#L53) | ServoJ stream and the safety envelope |
| [`robot/feedback.py`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/feedback.py#L1-L26) | Port 30004 parser: 1,440-byte packet every 8 ms; robot mode, timestamp, target and actual joints, tool vector |
| [`robot/fake.FakeNova2Controller`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/fake.py#L30) | Fake controller for `--dry-run` and the tests |
| [`sim.py`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/sim.py), [`collect.py`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/collect.py), [`train.py`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/train.py), [`jog.py`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/jog.py), [`teach.py`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/teach.py) | Simulated cell, demo collection, fine-tuning via `lerobot-train`, jogging, teaching |

<!-- BEGIN GENERATED: functions VLA:nova2_vla/cli.py,VLA:nova2_vla/pipeline.py,VLA:nova2_vla/task.py,VLA:nova2_vla/robot/*.py -->
#### `nova2_vla/cli.py`

562 lines · 2 classes, 2 methods, 17 functions · [source at a30bb13](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/cli.py) · agents: [AG11](AG11_Nova2_VLA_Controller.md) · status: Implemented · needs hardware validation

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

#### `nova2_vla/pipeline.py`

578 lines · 5 classes, 28 methods, 1 functions · [source at a30bb13](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/pipeline.py) · agents: [AG11](AG11_Nova2_VLA_Controller.md) · status: Implemented · needs hardware validation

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

#### `nova2_vla/task.py`

249 lines · 6 classes, 13 methods, 3 functions · [source at a30bb13](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/task.py) · agents: [AG11](AG11_Nova2_VLA_Controller.md) · status: Implemented · needs hardware validation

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

#### `nova2_vla/robot/__init__.py`

7 lines · 0 classes, 0 methods, 0 functions · [source at a30bb13](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/__init__.py) · agents: [AG11](AG11_Nova2_VLA_Controller.md) · status: Implemented · needs hardware validation


*No functions or classes (module-level code only).*

#### `nova2_vla/robot/fake.py`

159 lines · 1 classes, 9 methods, 0 functions · [source at a30bb13](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/fake.py) · agents: [AG11](AG11_Nova2_VLA_Controller.md) · status: Tool · implemented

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

#### `nova2_vla/robot/feedback.py`

122 lines · 2 classes, 5 methods, 2 functions · [source at a30bb13](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/feedback.py) · agents: [AG11](AG11_Nova2_VLA_Controller.md) · status: Implemented · needs hardware validation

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

#### `nova2_vla/robot/gripper.py`

50 lines · 1 classes, 6 methods, 1 functions · [source at a30bb13](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/gripper.py) · agents: [AG11](AG11_Nova2_VLA_Controller.md) · status: Implemented · needs hardware validation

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

#### `nova2_vla/robot/nova2.py`

237 lines · 1 classes, 16 methods, 2 functions · [source at a30bb13](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/nova2.py) · agents: [AG11](AG11_Nova2_VLA_Controller.md) · status: Implemented · needs hardware validation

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

#### `nova2_vla/robot/safety.py`

120 lines · 3 classes, 5 methods, 0 functions · [source at a30bb13](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/safety.py) · agents: [AG11](AG11_Nova2_VLA_Controller.md) · status: Implemented · needs hardware validation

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

#### `nova2_vla/robot/servo.py`

112 lines · 1 classes, 9 methods, 0 functions · [source at a30bb13](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/robot/servo.py) · agents: [AG11](AG11_Nova2_VLA_Controller.md) · status: Implemented · needs hardware validation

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
<!-- END GENERATED -->

## C. Execution workflow

1. **Configuration.** `config/cell.yaml` (every key and default in [`nova2_vla/config.py`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/config.py); unknown keys are an error, [README L326–330](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/README.md?plain=1#L326-L330)).
2. **Start of every command.** One TCP connection; the arm is powered on and enabled with the configured payload; the twin's FK is compared with the controller pose.
3. **Task.** Parse → reachability check → detection at home → localisation → plan → grasp (`pick.strategy`: `vla`, `scripted` or `vla_with_fallback`, [cell.yaml L59](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/config/cell.yaml#L59)) → place.
4. **Failures.** A failed VLA grasp backs up, goes home, looks again and tries the scripted grasp; a `vla` strategy with no policy is refused ([pipeline L236](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/pipeline.py#L236)).
5. **Logging.** Each run writes a folder under `runs/` (git-ignored), for example `runs/<date>-<time>_<object>_to_<location>`.

**Safety envelope** ([README L305–318](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/README.md?plain=1#L305-L318)): joint limits with 1° margin; ≤ 2° per joint per policy step and ≤ 45°/s in the stream; links and camera ≥ 5 cm and tip ≥ 5 mm above the table; tip within 8 cm of the object axis; tilt ≤ 45°; 15 unsafe proposals in a row stop the VLA; alarm, collision, disable or pause during streaming → `Stop()` and abort.

## D. Communication

| Interface | Details |
|---|---|
| Dobot dashboard TCP 29999 | All commands: power-on, enable, MovJ/MovL, ServoJ streaming (a set-point every 30 ms), GetAngle, GetPose, drag mode. Commands checked against the Dobot guides in [`docs/CONTROL.md`](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/docs/CONTROL.md). |
| Dobot feedback TCP 30004 | Optional and off by default; it would be a second connection. |
| Gripper | Feetech servo over USB-RS485 (needs the `dialout` group). |
| Cameras | Wrist Intel RealSense (required: depth places the object); optional fixed scene camera. |
| MQTT | **None.** |

## E. Commands

Run in the `dobot-nova2-vla-control` folder. Tags: [Command conventions](../../07_Command_Reference/Command_Conventions.md).

| Purpose | Command | Tag | Source |
|---|---|---|---|
| Clone with the submodule | `git clone --recursive https://github.com/raghulrajg/dobot-nova2-vla-control.git` (or `git submodule update --init`) | `FROM-DOCS` | [README L82–89](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/README.md?plain=1#L82-L89) |
| Install (Ubuntu, uv) | `uv venv --python 3.12 .venv`, `source .venv/bin/activate`, `uv pip install torch torchvision --index-url https://download.pytorch.org/whl/cu128`, `uv pip install -e ".[vision,realsense,vla,dev]"` | `FROM-DOCS` | [README L103–106](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/README.md?plain=1#L103-L106) |
| Environment check | `python -m nova2_vla check` (add `--robot` for a read-only controller connection) | `FROM-DOCS` (`--robot`: `NEEDS-HW`) | [README L107–115](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/README.md?plain=1#L107-L115) |
| Help | `python -m nova2_vla --help` | `VERIFIED` | run here |
| Dry-run pick (no robot, camera, gripper or GPU) | `python -m nova2_vla --dry-run run "pick the object 'red_block' place the 'bin_A'"` → `DONE … (7.6 s)` | `VERIFIED` | [README L149](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/README.md?plain=1#L149), run here |
| Dry-run interactive | `python -m nova2_vla --dry-run shell` | `FROM-DOCS` | [README L150](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/README.md?plain=1#L150) |
| Tests | `pytest -q` → 75 passed (about 110 s) | `VERIFIED` | [README L151](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/README.md?plain=1#L151), run here |
| Tests in CI | GitHub Actions runs `pip install -e ".[dev]"` and `pytest -q` on Python 3.12 for every push and pull request | `FROM-CONFIG` (workflow file; runs on GitHub, not here) | [`.github/workflows/tests.yml` L1–14](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/.github/workflows/tests.yml#L1-L14) |
| Model check / table height | `python -m nova2_vla check --robot` · `python -m nova2_vla measure-table --write` | `FROM-DOCS` `NEEDS-HW` | [README L156–167](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/README.md?plain=1#L156-L167) |
| New product photos | `python -m nova2_vla capture-refs gear_housing --views 4 --description "blue plastic gear housing"` | `FROM-DOCS` `NEEDS-HW` | [README L191](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/README.md?plain=1#L191) |
| Teach a place | `python -m nova2_vla teach-location <name>` | `FROM-DOCS` `NEEDS-HW` | [README L229](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/README.md?plain=1#L229) |
| Run, shell, list | `python -m nova2_vla run "…"` · `shell` · `list` | `FROM-DOCS` `NEEDS-HW` | [README L244–246](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/README.md?plain=1#L244-L246) |
| Demo collection / training | `python -m nova2_vla collect …` · `python -m nova2_vla train …` | `FROM-DOCS` `NEEDS-HW` (collection) · GPU (training) | [README L257–290](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/README.md?plain=1#L257-L290) |
| Jog without a pendant | `python -m nova2_vla jog` (keys in the README table) | `FROM-DOCS` `NEEDS-HW` | [README L128–143](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/README.md?plain=1#L128-L143) |

**Observed here:** `python -m nova2_vla --dry-run list` exits with code 2: *"location 'bin_A': "z": "table" needs robot.table_z_m in the cell config"*. The committed `cell.yaml` has `table_z_m: null` ([L10](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/config/cell.yaml#L10)), which is intended until the table is measured; the dry-run `run` command works because the simulated cell supplies the table height.

## Status, limitations and open points

- No fine-tuned policy and no demo dataset are in the repository; the VLA grasp is therefore unproven on the real cell. Fine-tuning needs a few hundred demos recorded by the cell itself ([README L52–56](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/README.md?plain=1#L52-L56)).
- The controller address in `cell.yaml` ([L6](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/config/cell.yaml#L6)) matches the manipulator-agent default; the site address is not confirmed.
- The local checkout was fast-forwarded in this session from `eaa1546` to `a30bb13` (+3 commits); nothing was changed on GitHub.
- The submodule is GPL-3.0 ([README L352](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/README.md?plain=1#L352)); check licence compatibility before redistribution.
