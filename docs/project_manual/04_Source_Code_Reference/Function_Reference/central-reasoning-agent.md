# Function reference: central-reasoning-agent

> **Generated** by `tools/gen_reference.py`. Do not edit by hand; run the generator again instead.  
> Source: [`raghulrajg/central-reasoning-agent`](https://github.com/raghulrajg/central-reasoning-agent) branch `main` at commit [`4b2ae3e`](https://github.com/raghulrajg/central-reasoning-agent/tree/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015) (2026-11-09).  
> 16 source files · 2,290 lines · 17 classes · 112 methods · 30 functions. Line links open the exact lines on GitHub at that commit.

How to read the tables: **Inputs** is the call signature without `self` (default values that look like secrets are shown as `…`). **Output** is the return annotation, empty when the code has none. **Calls in this repository** lists functions of the same repository that the body calls (static analysis; dynamic calls are not seen). **MQTT** lists `publish`/`subscribe` calls in the body with their topic expression. Test files are listed compactly.

## Files

- [`central_agent/__init__.py`](#central_agent__init__py) (1 lines)
- [`central_agent/brain.py`](#central_agentbrainpy) (447 lines)
- [`central_agent/config.py`](#central_agentconfigpy) (60 lines)
- [`central_agent/conveyor.py`](#central_agentconveyorpy) (91 lines)
- [`central_agent/goal_parser.py`](#central_agentgoal_parserpy) (217 lines)
- [`central_agent/knowledge.py`](#central_agentknowledgepy) (75 lines)
- [`central_agent/learning.py`](#central_agentlearningpy) (211 lines)
- [`central_agent/models.py`](#central_agentmodelspy) (143 lines)
- [`central_agent/planner.py`](#central_agentplannerpy) (86 lines)
- [`central_agent/service.py`](#central_agentservicepy) (120 lines)
- [`central_agent/simulator.py`](#central_agentsimulatorpy) (196 lines)
- [`central_agent/situations.py`](#central_agentsituationspy) (163 lines)
- [`central_agent/world.py`](#central_agentworldpy) (155 lines)
- [`tests/__init__.py`](#tests__init__py) (1 lines)
- [`tests/test_agent.py`](#teststest_agentpy) (201 lines)
- [`train.py`](#trainpy) (123 lines)

## `central_agent/__init__.py`

1 lines · 0 classes, 0 methods, 0 functions · [source at 4b2ae3e](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/__init__.py) · agents: [AG08](../../03_Agent_Documentation/Individual_Agent_Manuals/AG08_Central_Reasoning_Agent.md) · status: Implemented · unit-tested


*No functions or classes (module-level code only).*

## `central_agent/brain.py`

447 lines · 1 classes, 25 methods, 0 functions · [source at 4b2ae3e](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py) · agents: [AG08](../../03_Agent_Documentation/Individual_Agent_Manuals/AG08_Central_Reasoning_Agent.md) · status: Partial

> CentralAgent: the single place where decisions are made.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| **class `CentralAgent`** | [46–447](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L46-L447) |  |  |  |  |  |
| `CentralAgent.__init__` | [47–83](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L47-L83) | `(fleet: Fleet, publish: Publish, clock: Callable[[], float], kb: Optional[KnowledgeBase...)` |  |  | `central_agent/knowledge.py:KnowledgeBase`, `central_agent/learning.py:RobotSkillModel`, `central_agent/situations.py:RecoveryPolicy`, `central_agent/conveyor.py:ConveyorSupervisor`, `CentralAgent._load`, `central_agent/goal_parser.py:GoalParser` |  |
| `CentralAgent.handle_prompt` | [86–99](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L86-L99) | `(text: str)` | `str` | Entry point for anything the human says. | `CentralAgent.submit_goal`, `CentralAgent._command`, `CentralAgent._report` |  |
| `CentralAgent.submit_goal` | [101–116](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L101-L116) | `(goal: Goal)` | `str` |  | `CentralAgent._decide`, `CentralAgent._release_jobs`, `CentralAgent._dispatch_ready` |  |
| `CentralAgent._command` | [118–141](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L118-L141) | `(cmd: Dict[str, Any])` | `str` |  | `CentralAgent.status_text`, `CentralAgent._check_goal_end`, `CentralAgent._decide`, `CentralAgent._dispatch_ready` |  |
| `CentralAgent.on_robot_status` | [144–164](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L144-L164) | `(robot_id: str, subsystem: str, payload: Dict[str, Any])` |  |  | `CentralAgent._step_done`, `CentralAgent._incident`, `central_agent/models.py:Incident`, `CentralAgent._release_jobs`, `CentralAgent._dispatch_ready` |  |
| `CentralAgent.on_conveyor_result` | [166–176](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L166-L176) | `(payload: Dict[str, Any])` |  |  | `CentralAgent._decide`, `CentralAgent._alert` | `publish config.CONVEYOR_COMMAND_TOPIC` |
| `CentralAgent.tick` | [178–188](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L178-L188) | `()` |  | Call periodically. | `CentralAgent._decide`, `CentralAgent._check_timeouts`, `CentralAgent._release_jobs`, `CentralAgent._dispatch_ready`, `CentralAgent._check_deadlines` |  |
| `CentralAgent._release_jobs` | [191–201](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L191-L201) | `(now: float)` |  |  | `central_agent/planner.py:goal_order`, `central_agent/planner.py:needs_more_units`, `central_agent/planner.py:build_job`, `CentralAgent._check_goal_end` |  |
| `CentralAgent._dispatch_ready` | [203–212](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L203-L212) | `(now: float)` |  |  | `CentralAgent._assign` |  |
| `CentralAgent._assign` | [214–253](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L214-L253) | `(job: Job, step: Step, now: float)` |  |  | `CentralAgent._decide`, `CentralAgent._why`, `CentralAgent._no_capable_robot` | `publish config.ROBOT_TASK_TOPIC.format(robot_id=robot_id, subsyst...` |
| `CentralAgent._no_capable_robot` | [255–260](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L255-L260) | `(job: Job, step: Step, now: float)` |  |  | `CentralAgent._alert` |  |
| `CentralAgent._step_done` | [263–280](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L263-L280) | `(job: Job, step: Step, payload: Dict[str, Any], now: float)` |  |  | `CentralAgent._finish_job` |  |
| `CentralAgent._finish_job` | [282–292](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L282-L292) | `(job: Job, outcome: str, now: float)` |  |  | `CentralAgent._check_goal_end` |  |
| `CentralAgent._check_goal_end` | [294–308](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L294-L308) | `(goal: Goal, now: float)` |  |  | `CentralAgent._report`, `CentralAgent._alert` |  |
| `CentralAgent._check_timeouts` | [310–319](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L310-L319) | `(now: float)` |  |  | `CentralAgent._incident`, `central_agent/models.py:Incident` |  |
| `CentralAgent._incident` | [322–377](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L322-L377) | `(inc: Incident, job: Job, step: Step, now: float)` |  |  | `CentralAgent._decide`, `CentralAgent._report`, `CentralAgent._finish_job`, `CentralAgent._alert` |  |
| `CentralAgent._check_deadlines` | [379–395](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L379-L395) | `(now: float)` |  |  | `central_agent/planner.py:estimate_finish`, `CentralAgent._alert` |  |
| `CentralAgent.status_text` | [398–409](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L398-L409) | `()` | `str` |  |  |  |
| `CentralAgent.robot_knowledge` | [411–418](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L411-L418) | `()` | `Dict[str, Dict[str, float]]` |  |  |  |
| `CentralAgent._why` | [420–422](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L420-L422) | `(chosen: str, scores: Dict[str, float])` | `str` |  |  |  |
| `CentralAgent._decide` | [424–428](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L424-L428) | `(kind: str, reason: str, **extra)` |  |  |  | `publish config.DECISION_TOPIC` |
| `CentralAgent._report` | [430–431](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L430-L431) | `(kind: str, data: Dict[str, Any])` |  |  |  | `publish config.REPORT_TOPIC` |
| `CentralAgent._alert` | [433–435](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L433-L435) | `(text: str)` |  |  |  | `publish config.ALERT_TOPIC` |
| `CentralAgent._load` | [438–441](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L438-L441) | `()` |  |  |  |  |
| `CentralAgent.save` | [443–447](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/brain.py#L443-L447) | `()` |  |  |  |  |

## `central_agent/config.py`

60 lines · 0 classes, 0 methods, 1 functions · [source at 4b2ae3e](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/config.py) · agents: [AG08](../../03_Agent_Documentation/Individual_Agent_Manuals/AG08_Central_Reasoning_Agent.md) · status: Implemented · unit-tested

> Deployment settings, read from environment variables (or a .env file).


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `_env` | [18–19](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/config.py#L18-L19) | `(name: str, default: str)` | `str` |  |  |  |

## `central_agent/conveyor.py`

91 lines · 1 classes, 3 methods, 1 functions · [source at 4b2ae3e](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/conveyor.py) · agents: [AG08](../../03_Agent_Documentation/Individual_Agent_Manuals/AG08_Central_Reasoning_Agent.md) · status: Partial

> Conveyor supervisor.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `_bucket` | [29–33](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/conveyor.py#L29-L33) | `(rate: float, edges=(0.05, 0.15, 0.3))` | `str` |  |  |  |
| **class `ConveyorSupervisor`** | [36–91](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/conveyor.py#L36-L91) |  |  |  |  |  |
| `ConveyorSupervisor.__init__` | [39–50](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/conveyor.py#L39-L50) | `(rng: Optional[random.Random]=None)` |  |  | `central_agent/learning.py:QLearner` |  |
| `ConveyorSupervisor.state` | [52–59](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/conveyor.py#L52-L59) | `(ng: float, inv: float)` | `str` |  | `_bucket` |  |
| `ConveyorSupervisor.on_result` | [61–91](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/conveyor.py#L61-L91) | `(payload: Dict[str, Any], explore: bool=True)` | `Optional[Dict[str, Any]]` | Feed one camera result. | `ConveyorSupervisor.state` |  |

## `central_agent/goal_parser.py`

217 lines · 1 classes, 5 methods, 1 functions · [source at 4b2ae3e](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/goal_parser.py) · agents: [AG08](../../03_Agent_Documentation/Individual_Agent_Manuals/AG08_Central_Reasoning_Agent.md) · status: Implemented · unit-tested

> Understanding the human's need.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `_norm` | [35–36](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/goal_parser.py#L35-L36) | `(loc: str)` | `str` |  |  |  |
| **class `GoalParser`** | [39–217](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/goal_parser.py#L39-L217) |  |  |  |  |  |
| `GoalParser.__init__` | [40–49](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/goal_parser.py#L40-L49) | `(locations: List[str], defaults: Dict[str, str], use_llm: Optional[bool]=None)` |  |  |  |  |
| `GoalParser.parse` | [52–83](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/goal_parser.py#L52-L83) | `(text: str, now: float)` | `Tuple[str, Any]` | Returns ("goal", Goal) \| ("command", dict) \| ("unclear", question). | `GoalParser._command`, `GoalParser._rules`, `GoalParser._llm`, `central_agent/models.py:Goal` |  |
| `GoalParser._command` | [86–102](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/goal_parser.py#L86-L102) | `(text: str)` | `Optional[Dict[str, Any]]` |  |  |  |
| `GoalParser._rules` | [105–181](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/goal_parser.py#L105-L181) | `(text: str, now: float)` | `Dict[str, Any]` |  | `_norm` |  |
| `GoalParser._llm` | [184–217](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/goal_parser.py#L184-L217) | `(text: str)` | `Optional[Dict[str, Any]]` |  |  |  |

## `central_agent/knowledge.py`

75 lines · 1 classes, 6 methods, 0 functions · [source at 4b2ae3e](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/knowledge.py) · agents: [AG08](../../03_Agent_Documentation/Individual_Agent_Manuals/AG08_Central_Reasoning_Agent.md) · status: Implemented · unit-tested

> Persistent knowledge base.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| **class `KnowledgeBase`** | [23–75](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/knowledge.py#L23-L75) |  |  |  |  |  |
| `KnowledgeBase.__init__` | [24–35](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/knowledge.py#L24-L35) | `(path: str=':memory:')` |  |  |  |  |
| `KnowledgeBase.load` | [37–42](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/knowledge.py#L37-L42) | `(namespace: str)` | `Optional[Dict[str, Any]]` |  |  |  |
| `KnowledgeBase.save` | [44–51](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/knowledge.py#L44-L51) | `(namespace: str, data: Dict[str, Any])` |  |  |  |  |
| `KnowledgeBase.record` | [53–58](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/knowledge.py#L53-L58) | `(t: float, kind: str, data: Dict[str, Any])` |  |  |  |  |
| `KnowledgeBase.experiences` | [61–70](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/knowledge.py#L61-L70) | `(kind: Optional[str]=None)` | `Iterable[Dict[str, Any]]` |  |  |  |
| `KnowledgeBase.close` | [72–75](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/knowledge.py#L72-L75) | `()` |  |  |  |  |

## `central_agent/learning.py`

211 lines · 2 classes, 20 methods, 0 functions · [source at 4b2ae3e](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/learning.py) · agents: [AG08](../../03_Agent_Documentation/Individual_Agent_Manuals/AG08_Central_Reasoning_Agent.md) · status: Implemented · unit-tested

> Reinforcement-learning components.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| **class `RobotSkillModel`** | [30–122](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/learning.py#L30-L122) |  |  |  |  |  |
| `RobotSkillModel.__init__` | [37–39](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/learning.py#L37-L39) | `(rng: Optional[random.Random]=None)` |  |  |  |  |
| `RobotSkillModel._key` `@staticmethod` | [42–43](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/learning.py#L42-L43) | `(robot_id: str, action: str)` | `str` |  |  |  |
| `RobotSkillModel._get` | [45–49](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/learning.py#L45-L49) | `(robot_id: str, action: str)` | `Dict[str, float]` |  | `RobotSkillModel._key` |  |
| `RobotSkillModel.update` | [52–65](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/learning.py#L52-L65) | `(robot_id: str, action: str, success: bool, duration: Optional[float])` |  |  | `RobotSkillModel._get` |  |
| `RobotSkillModel.success_mean` | [68–72](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/learning.py#L68-L72) | `(robot_id: str, action: str)` | `float` |  | `RobotSkillModel._get` |  |
| `RobotSkillModel.success_sample` | [74–76](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/learning.py#L74-L76) | `(robot_id: str, action: str)` | `float` |  | `RobotSkillModel._get` |  |
| `RobotSkillModel.evidence` | [78–80](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/learning.py#L78-L80) | `(robot_id: str, action: str)` | `float` |  | `RobotSkillModel._get` |  |
| `RobotSkillModel.expected_duration` | [82–86](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/learning.py#L82-L86) | `(robot_id: str, action: str)` | `float` |  | `RobotSkillModel._get` |  |
| `RobotSkillModel.timeout` | [88–96](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/learning.py#L88-L96) | `(robot_id: str, action: str)` | `float` | How long to wait before declaring a step hung. | `RobotSkillModel._get` |  |
| `RobotSkillModel.choose` | [98–114](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/learning.py#L98-L114) | `(candidates: Sequence[str], actions: Sequence[str], explore: bool=True)` | `Tuple[Optional[str], Dict[str, float]]` | Pick the robot with the best (sampled) utility for doing all `actions` in sequence. | `RobotSkillModel.success_sample`, `RobotSkillModel.success_mean`, `RobotSkillModel.expected_duration` |  |
| `RobotSkillModel.to_dict` | [117–118](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/learning.py#L117-L118) | `()` | `Dict` |  |  |  |
| `RobotSkillModel.load_dict` | [120–122](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/learning.py#L120-L122) | `(data: Optional[Dict])` |  |  |  |  |
| **class `QLearner`** | [125–211](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/learning.py#L125-L211) |  |  |  |  |  |
| `QLearner.__init__` | [126–156](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/learning.py#L126-L156) | `(name: str, actions: Iterable[str], rng: Optional[random.Random]=None, gamma: float=0.9...)` |  |  |  |  |
| `QLearner.value` | [158–159](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/learning.py#L158-L159) | `(state: str, action: str)` | `float` |  |  |  |
| `QLearner.visits` | [161–162](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/learning.py#L161-L162) | `(state: str, action: str)` | `int` |  |  |  |
| `QLearner.best` | [164–167](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/learning.py#L164-L167) | `(state: str, allowed: Sequence[str])` | `str` |  | `QLearner.value` |  |
| `QLearner.select` | [169–184](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/learning.py#L169-L184) | `(state: str, allowed: Sequence[str], explore: bool=True)` | `Tuple[str, str]` | Returns (action, reason). | `QLearner.best`, `QLearner.value`, `QLearner.visits` |  |
| `QLearner.update` | [186–202](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/learning.py#L186-L202) | `(state: str, action: str, reward: float, next_state: Optional[str]=None, next_allowed: ...)` |  |  | `QLearner.value` |  |
| `QLearner.to_dict` | [204–205](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/learning.py#L204-L205) | `()` | `Dict` |  |  |  |
| `QLearner.load_dict` | [207–211](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/learning.py#L207-L211) | `(data: Optional[Dict])` |  |  |  |  |

## `central_agent/models.py`

143 lines · 4 classes, 7 methods, 0 functions · [source at 4b2ae3e](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/models.py) · agents: [AG08](../../03_Agent_Documentation/Individual_Agent_Manuals/AG08_Central_Reasoning_Agent.md) · status: Implemented · unit-tested

> Core data types shared by every part of the agent.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| **class `Goal`** `@dataclass` | [12–54](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/models.py#L12-L54) |  |  | A need stated by the human. |  |  |
| `Goal.__post_init__` | [35–37](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/models.py#L35-L37) | `()` |  |  |  |  |
| `Goal.open_units` `@property` | [40–41](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/models.py#L40-L41) | `()` | `int` |  |  |  |
| `Goal.summary` | [43–54](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/models.py#L43-L54) | `()` | `Dict[str, Any]` |  |  |  |
| **class `Step`** `@dataclass` | [58–95](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/models.py#L58-L95) |  |  | One atomic action on one robot subsystem. |  |  |
| `Step.to_payload` | [84–95](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/models.py#L84-L95) | `()` | `Dict[str, Any]` |  |  |  |
| **class `Job`** `@dataclass` | [99–131](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/models.py#L99-L131) |  |  | One unit of product carried from source through QC to a destination. |  |  |
| `Job.add` | [116–118](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/models.py#L116-L118) | `(step: Step)` |  |  |  |  |
| `Job.live_steps` | [120–126](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/models.py#L120-L126) | `()` | `List[Step]` | Steps on the path that is actually going to run. |  |  |
| `Job.is_complete` | [128–131](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/models.py#L128-L131) | `()` | `bool` |  | `Job.live_steps` |  |
| **class `Incident`** `@dataclass` | [135–143](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/models.py#L135-L143) |  |  | Something went wrong; the situation handler decides what to do. |  |  |

## `central_agent/planner.py`

86 lines · 0 classes, 0 methods, 4 functions · [source at 4b2ae3e](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/planner.py) · agents: [AG08](../../03_Agent_Documentation/Individual_Agent_Manuals/AG08_Central_Reasoning_Agent.md) · status: Partial

> Planner: turns a Goal into jobs, and decides which goal gets capacity next.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `build_job` | [28–50](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/planner.py#L28-L50) | `(goal: Goal, now: float)` | `Job` |  | `central_agent/models.py:Job`, `central_agent/models.py:Step` |  |
| `goal_order` | [53–59](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/planner.py#L53-L59) | `(goals: List[Goal], now: float)` | `List[Goal]` | Who gets the next free carrier: highest priority first, then the goal whose deadline is closest (earliest-deadline-first), then oldest. |  |  |
| `needs_more_units` | [62–68](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/planner.py#L62-L68) | `(goal: Goal)` | `bool` |  |  |  |
| `estimate_finish` | [71–86](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/planner.py#L71-L86) | `(goal: Goal, skills: RobotSkillModel, carriers: List[str], now: float, qc_pass_rate: fl...)` | `Optional[float]` | Rough completion estimate from learned durations, used to warn the human early when a deadline is at risk. |  |  |

## `central_agent/service.py`

120 lines · 1 classes, 6 methods, 2 functions · [source at 4b2ae3e](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/service.py) · agents: [AG08](../../03_Agent_Documentation/Individual_Agent_Manuals/AG08_Central_Reasoning_Agent.md) · status: Implemented · unit-tested

> Production entry point: runs the CentralAgent against the real plant over MQTT.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `_make_client` | [32–41](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/service.py#L32-L41) | `()` |  |  |  |  |
| **class `Service`** | [44–108](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/service.py#L44-L108) |  |  |  |  |  |
| `Service.__init__` | [45–57](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/service.py#L45-L57) | `()` |  |  | `_make_client`, `central_agent/knowledge.py:KnowledgeBase`, `central_agent/brain.py:CentralAgent` |  |
| `Service._publish` | [59–60](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/service.py#L59-L60) | `(topic, payload)` |  |  |  | `publish topic` |
| `Service._on_connect` | [62–66](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/service.py#L62-L66) | `(client, userdata, flags, rc)` |  |  |  | `subscribe topic` |
| `Service._on_message` | [68–88](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/service.py#L68-L88) | `(client, userdata, msg)` |  |  |  |  |
| `Service.run_forever` | [90–105](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/service.py#L90-L105) | `()` |  |  |  |  |
| `Service.stop` | [107–108](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/service.py#L107-L108) | `(*_)` |  |  |  |  |
| `main` | [111–116](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/service.py#L111-L116) | `()` |  |  | `Service` |  |

## `central_agent/simulator.py`

196 lines · 1 classes, 10 methods, 1 functions · [source at 4b2ae3e](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/simulator.py) · agents: [AG08](../../03_Agent_Documentation/Individual_Agent_Manuals/AG08_Central_Reasoning_Agent.md) · status: Implemented · unit-tested

> Digital-twin simulator.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| **class `Simulator`** | [48–191](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/simulator.py#L48-L191) |  |  |  |  |  |
| `Simulator.__init__` | [49–82](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/simulator.py#L49-L82) | `(fleet_data: Dict[str, Any], profiles: Optional[Dict[str, Dict[str, Any]]]=None, seed: ...)` |  |  |  |  |
| `Simulator.make_agent` | [85–92](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/simulator.py#L85-L92) | `(kb: Optional[KnowledgeBase]=None, explore: bool=True, exploration_cap: Optional[float]...)` | `CentralAgent` |  | `central_agent/brain.py:CentralAgent` |  |
| `Simulator.at` | [94–95](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/simulator.py#L94-L95) | `(t: float, fn: Callable[[], None])` |  |  |  |  |
| `Simulator.say_at` | [97–104](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/simulator.py#L97-L104) | `(t: float, text: str)` |  | The simulated human states a need at time t. | `Simulator.at` |  |
| `Simulator._on_publish` | [106–120](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/simulator.py#L106-L120) | `(topic: str, payload: Dict[str, Any])` |  |  | `Simulator._robot_task`, `Simulator._conveyor_command`, `Simulator.at` |  |
| `Simulator._robot_task` | [123–137](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/simulator.py#L123-L137) | `(robot_id: str, subsystem: str, task: Dict[str, Any])` |  |  | `Simulator.at` |  |
| `Simulator._conveyor_step` | [140–160](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/simulator.py#L140-L160) | `()` |  |  | `Simulator.at` |  |
| `Simulator._conveyor_command` | [162–170](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/simulator.py#L162-L170) | `(cmd: str)` |  |  |  |  |
| `Simulator.run` | [173–187](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/simulator.py#L173-L187) | `(until: float, tick_s: float=1.0, stop_when_idle: bool=True)` |  |  | `Simulator.at`, `Simulator._all_goals_finished` |  |
| `Simulator._all_goals_finished` | [189–191](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/simulator.py#L189-L191) | `()` | `bool` |  |  |  |
| `load_fleet` | [194–196](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/simulator.py#L194-L196) | `(path: str='fleet.json')` | `Dict[str, Any]` |  |  |  |

## `central_agent/situations.py`

163 lines · 2 classes, 6 methods, 1 functions · [source at 4b2ae3e](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/situations.py) · agents: [AG08](../../03_Agent_Documentation/Individual_Agent_Manuals/AG08_Central_Reasoning_Agent.md) · status: Implemented · unit-tested

> Situation handling: what to do when something goes wrong.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| **class `PendingRecovery`** `@dataclass` | [69–73](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/situations.py#L69-L73) |  |  |  |  |  |
| `reliability_bucket` | [76–81](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/situations.py#L76-L81) | `(p: float)` | `str` |  |  |  |
| **class `RecoveryPolicy`** | [84–163](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/situations.py#L84-L163) |  |  |  |  |  |
| `RecoveryPolicy.__init__` | [85–91](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/situations.py#L85-L91) | `(skills: RobotSkillModel, rng=None)` |  |  | `central_agent/learning.py:QLearner` |  |
| `RecoveryPolicy.alternatives_exist` | [93–105](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/situations.py#L93-L105) | `(fleet: Fleet, job: Job, step: Step)` | `bool` |  |  |  |
| `RecoveryPolicy.allowed` | [107–117](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/situations.py#L107-L117) | `(fleet: Fleet, job: Job, step: Step)` | `List[str]` |  | `RecoveryPolicy.alternatives_exist` |  |
| `RecoveryPolicy.encode` | [119–129](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/situations.py#L119-L129) | `(incident: Incident, fleet: Fleet, job: Job, step: Step)` | `str` |  | `RecoveryPolicy.alternatives_exist`, `reliability_bucket` |  |
| `RecoveryPolicy.decide` | [131–152](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/situations.py#L131-L152) | `(incident: Incident, fleet: Fleet, job: Job, step: Step, now: float, explore: bool=True)` |  | Returns (action, state, reason). | `RecoveryPolicy.allowed`, `RecoveryPolicy.encode`, `PendingRecovery`, `RecoveryPolicy.resolve` |  |
| `RecoveryPolicy.resolve` | [154–163](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/situations.py#L154-L163) | `(step_id: str, now: float, reward: Optional[float]=None)` |  | The incident chain for this step is over. |  |  |

## `central_agent/world.py`

155 lines · 2 classes, 19 methods, 0 functions · [source at 4b2ae3e](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/world.py) · agents: [AG08](../../03_Agent_Documentation/Individual_Agent_Manuals/AG08_Central_Reasoning_Agent.md) · status: Implemented · unit-tested

> World model: what the agent believes about the fleet and the plant right now.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| **class `RobotState`** `@dataclass` | [13–40](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/world.py#L13-L40) |  |  |  |  |  |
| `RobotState.capabilities` | [24–28](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/world.py#L24-L28) | `()` | `Set[str]` |  |  |  |
| `RobotState.subsystem_for` | [30–34](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/world.py#L30-L34) | `(capability: str)` | `Optional[str]` |  |  |  |
| `RobotState.serves_zone` | [36–37](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/world.py#L36-L37) | `(zone: str)` | `bool` |  |  |  |
| `RobotState.can` | [39–40](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/world.py#L39-L40) | `(capability: str, zone: str)` | `bool` |  | `RobotState.capabilities`, `RobotState.serves_zone` |  |
| **class `Fleet`** | [43–155](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/world.py#L43-L155) |  |  |  |  |  |
| `Fleet.__init__` | [46–49](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/world.py#L46-L49) | `(robots: List[RobotState], locations: List[str], defaults: Dict[str, str])` |  |  |  |  |
| `Fleet.from_file` `@classmethod` | [52–54](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/world.py#L52-L54) | `(path: str)` | `'Fleet'` |  | `Fleet.from_dict` |  |
| `Fleet.from_dict` `@classmethod` | [57–80](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/world.py#L57-L80) | `(data: Dict)` | `'Fleet'` |  | `RobotState` |  |
| `Fleet.get` | [82–83](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/world.py#L82-L83) | `(robot_id: str)` | `Optional[RobotState]` |  |  |  |
| `Fleet.idle_for` | [86–91](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/world.py#L86-L91) | `(capability: str, zone: str, exclude: Set[str]=frozenset())` | `List[str]` |  |  |  |
| `Fleet.idle_carriers` | [93–101](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/world.py#L93-L101) | `(zones: List[str], exclude: Set[str]=frozenset())` | `List[str]` |  |  |  |
| `Fleet.any_capable` | [103–108](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/world.py#L103-L108) | `(capability: str, zone: str, exclude: Set[str]=frozenset())` | `bool` | Is there any robot (busy or not) that could ever do this? |  |  |
| `Fleet.in_service` | [110–111](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/world.py#L110-L111) | `()` | `int` |  |  |  |
| `Fleet.claim` | [114–117](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/world.py#L114-L117) | `(robot_id: str, job_id: str)` |  |  |  |  |
| `Fleet.release` | [119–123](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/world.py#L119-L123) | `(robot_id: str)` |  |  |  |  |
| `Fleet.quarantine` | [125–129](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/world.py#L125-L129) | `(robot_id: str, until: float)` |  |  |  |  |
| `Fleet.needs_attention` | [131–133](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/world.py#L131-L133) | `(robot_id: str)` |  |  |  |  |
| `Fleet.restore` | [135–139](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/world.py#L135-L139) | `(robot_id: str)` |  |  |  |  |
| `Fleet.tick` | [141–149](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/world.py#L141-L149) | `(now: float)` | `List[str]` | Return quarantined robots whose cooldown just ended. |  |  |
| `Fleet.snapshot` | [151–155](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/world.py#L151-L155) | `()` | `Dict[str, Dict]` |  |  |  |

## `tests/__init__.py`

1 lines · 0 classes, 0 methods, 0 functions · [source at 4b2ae3e](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/tests/__init__.py) · agents: — · status: Test code


*No functions.*

## `tests/test_agent.py`

201 lines · 1 classes, 5 methods, 15 functions · [source at 4b2ae3e](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/tests/test_agent.py) · agents: — · status: Test code


20 test functions and helpers: [`perfect_sim`](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/tests/test_agent.py#L16), [`TestGoalParser.test_full_need`](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/tests/test_agent.py#L24), [`TestGoalParser.test_minimal_need_uses_defaults`](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/tests/test_agent.py#L31), [`TestGoalParser.test_deadline_and_spaces_in_location`](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/tests/test_agent.py#L36), [`TestGoalParser.test_commands`](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/tests/test_agent.py#L40), [`TestGoalParser.test_unclear`](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/tests/test_agent.py#L45), [`test_bandit_learns_to_prefer_reliable_robot`](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/tests/test_agent.py#L50), [`test_bandit_learns_timeouts`](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/tests/test_agent.py#L59), [`test_qlearner_converges_to_better_action`](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/tests/test_agent.py#L67), [`test_risky_actions_not_explored_in_production`](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/tests/test_agent.py#L75), [`test_goal_completes_and_payload_matches_robot_agent_contract`](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/tests/test_agent.py#L83), [`test_carrier_is_sticky_for_whole_job`](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/tests/test_agent.py#L99), [`test_stale_ack_is_ignored`](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/tests/test_agent.py#L109), [`test_hung_robot_is_detected_and_work_recovers`](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/tests/test_agent.py#L117), [`test_escalation_reaches_human_and_fix_restores_robot`](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/tests/test_agent.py#L128), [`test_urgent_goal_gets_robots_first`](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/tests/test_agent.py#L141), [`test_deadline_risk_is_flagged_and_goal_promoted`](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/tests/test_agent.py#L152), [`test_pause_and_resume`](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/tests/test_agent.py#L162), [`test_knowledge_persists`](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/tests/test_agent.py#L176), [`test_conveyor_learns_to_recalibrate_drifting_camera`](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/tests/test_agent.py#L189)

## `train.py`

123 lines · 0 classes, 0 methods, 4 functions · [source at 4b2ae3e](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/train.py) · agents: [AG08](../../03_Agent_Documentation/Individual_Agent_Manuals/AG08_Central_Reasoning_Agent.md) · status: Tool · implemented

> Offline training in the simulator, then a fair before/after evaluation.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `episode` | [28–53](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/train.py#L28-L53) | `(fleet, kb, seed, units, explore=True, exploration_cap=None)` |  | One shift: a first batch of needs, then small orders arriving over time. | `central_agent/simulator.py:Simulator` |  |
| `evaluate` | [56–69](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/train.py#L56-L69) | `(fleet, trained_kb, seeds, units)` |  | Each evaluation shift starts from the same knowledge (none, or the trained file) in memory, so shifts don't learn from each other and the file is left untouched. | `central_agent/knowledge.py:KnowledgeBase`, `episode` |  |
| `summarise` | [72–77](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/train.py#L72-L77) | `(name, rows)` |  |  |  |  |
| `main` | [80–119](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/train.py#L80-L119) | `()` |  |  | `central_agent/simulator.py:load_fleet`, `central_agent/knowledge.py:KnowledgeBase`, `episode`, `summarise`, `evaluate` |  |
