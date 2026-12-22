# AG15 — Test, health-check and verification tools

| Item | Value |
|---|---|
| Kind | Verification tooling, not runtime agents: container health checks, an end-to-end smoke test, a fault/recovery scenario runner, an Ollama stand-in, and the automated test suites of every repository. |
| Repository · files | Task-Scheduler-Agent @ `367b762`: [`simulation/tools/healthcheck.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/healthcheck.py) (213 lines), [`smoke_test.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/smoke_test.py) (135), [`scenarios.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/scenarios.py) (480), [`mock_ollama.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/mock_ollama.py) (95), scenario files [`simulation/config/scenarios/`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/config/scenarios/baseline.json), test suite [`tests/`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/conftest.py) (29 files, 5,155 lines) |
| Status | `IMPLEMENTED` `TESTED-SIM`. Results in this documentation pass and on 2026-12-18 are listed below. |

## A. Overview

| Tool | What it proves | How it decides |
|---|---|---|
| **healthcheck** | A container's program is alive and talking | Robot agent: retained heartbeat online and recent. Scheduler: `scheduler/status` running and recent. Reasoning agent: the LLM answers. Recorder: its database heartbeat row. An e-stopped robot is still *healthy* ([L1–31](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/healthcheck.py#L1-L31)). |
| **smoke_test** | The whole stack works end to end | Gives work (structured jobs, or a prompt through the LLM, or the CRA with `--central`) and passes only if every part ends in the right bin according to the twin's ground truth ([L1–13](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/smoke_test.py#L1-L13)) |
| **scenarios** | Fault handling and recovery | Injects faults through `twin/control` at set times or events, checks *no misroute* and *no unchecked pass* (fail-closed QC) plus each scenario's KPI expectations, then restores the plant ([L1–30](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/scenarios.py#L1-L30)) |
| **mock_ollama** | Plumbing without a model | Answers `/api/tags`, `/api/generate`, `/api/chat` with simple rules in the reasoning agent's JSON shape. **Not a language model.** ([L1–10](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/mock_ollama.py#L1-L10)) |

**The seven scenarios** (descriptions from the JSON files):

| Scenario | Expectation |
|---|---|
| `baseline` | Two jobs, no faults: every job completes without a retry; every part reaches the right bin |
| `grasp_failure_retry` | The first pick fails its grasp check; the scheduler retries once and the job completes |
| `amr_estop_recovery` | E-stop 2 s into the first mission, released 8 s later; the robot is held in error until reset |
| `belt_jam_fail_closed` | The belt jams; the Opta faults (S2 timeout); no verdict → QC fails closed; the part is not passed |
| `camera_offline_fail_closed` | Camera offline at QC: no verdict means no pass |
| `camera_miss_seen_by_twin` | Every part is defective and the camera passes them all; only the twin's ground truth reveals it |
| `noise_within_tolerance` | Seeded noise inside the cell tolerances; verified arrivals still succeed |

```mermaid
flowchart LR
    classDef impl fill:#e6f4ea,stroke:#1e7b34,color:#0b3d1a
    classDef sim fill:#f1e8fb,stroke:#6b3fa0,color:#2e1452
    SC["scenarios.py"]:::impl -->|"jobs: scheduler/instructions"| SCH["scheduler"]:::impl
    SC -->|"faults: twin/control"| TW["twin"]:::sim
    SCH --> AG["robot agents"]:::impl --> TW
    TW -->|"twin/events (bins, truth)"| SC
    SCH -->|"scheduler/events"| SC
    SC --> RES["checks: no_misroute, no_unchecked_pass,<br/>KPI expectations → exit code"]:::impl
```

*Figure: Scenario runner loop.*

## B. Source mapping

| Element | Purpose |
|---|---|
| `healthcheck.py` sub-commands | `agent <id>/<sub>`, `scheduler`, `llm`, `http <url>`, `sqlite <db>` ([L27–31](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/healthcheck.py#L27-L31)) |
| `smoke_test.py` options | `--jobs N`, `--prompt`, `--central` |
| `scenarios.py` options | scenario names, `--list`, `--out FILE` |
| [`tests/mqtt_fixtures.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/mqtt_fixtures.py) | Real-broker fixture: an external broker via `TEST_MQTT_HOST/PORT/USERNAME/PASSWORD`, else a local `mosquitto` binary; skips if neither ([L27–59](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/mqtt_fixtures.py#L27-L59)) |
| [`tests/fake_amr.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/fake_amr.py), [`fake_dobot.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/fake_dobot.py), [`fake_ur.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/tests/fake_ur.py) | Device fakes for driver tests |

<!-- BEGIN GENERATED: functions TSA:simulation/tools/healthcheck.py,TSA:simulation/tools/smoke_test.py,TSA:simulation/tools/scenarios.py,TSA:simulation/tools/mock_ollama.py -->
#### `simulation/tools/healthcheck.py`

213 lines · 0 classes, 0 methods, 8 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/healthcheck.py) · agents: [AG15](AG15_Test_and_Health_Tools.md) · status: Implemented · tested in simulation

> Container health checks for the services that have no port of their own to probe: the robot agents, the scheduler, the reasoning agent, the mock LLM and the traffic recorder. docker-compose.yml runs this inside the service's own container; exit code 0 marks it healthy.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `read_retained` | [60–102](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/healthcheck.py#L60-L102) | `(topic: str, wait_s: float=4.0, host: Optional[str]=None, port: Optional[int]=None)` | `Tuple[Optional[Any], str]` | The retained message on `topic` decoded as JSON, or (None, why not). | `mqtt_common.py:make_client`, `mqtt_common.py:connected_ok`, `mqtt_common.py:guarded` | `subscribe topic` |
| `_age` | [105–109](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/healthcheck.py#L105-L109) | `(ts: Any, now: float)` | `Optional[float]` |  |  |  |
| `check_agent` | [112–130](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/healthcheck.py#L112-L130) | `(name: str, max_age_s: float=20.0, wait_s: float=4.0, host: Optional[str]=None, port: O...)` | `Result` | name = '&lt;robot_id&gt;/&lt;subsystem&gt;', e.g. | `mqtt_common.py:state_topic`, `read_retained`, `_age` |  |
| `check_scheduler` | [133–146](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/healthcheck.py#L133-L146) | `(max_age_s: float=20.0, wait_s: float=4.0, host: Optional[str]=None, port: Optional[int...)` | `Result` |  | `config.py:topic`, `read_retained`, `_age` |  |
| `check_http` | [149–155](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/healthcheck.py#L149-L155) | `(url: str, timeout_s: float=3.0)` | `Result` |  |  |  |
| `check_llm` | [158–159](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/healthcheck.py#L158-L159) | `(timeout_s: float=3.0)` | `Result` |  | `check_http` |  |
| `check_sqlite` | [162–179](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/healthcheck.py#L162-L179) | `(path: str, max_age_s: float=30.0, now: Optional[float]=None)` | `Result` | The recorder keeps meta(key='heartbeat', value=&lt;epoch s&gt;) fresh while it runs. | `_age` |  |
| `main` | [182–209](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/healthcheck.py#L182-L209) | `(argv=None)` | `int` |  | `check_agent`, `check_scheduler`, `check_llm`, `check_http`, `check_sqlite` |  |

#### `simulation/tools/smoke_test.py`

135 lines · 0 classes, 0 methods, 1 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/smoke_test.py) · agents: [AG15](AG15_Test_and_Health_Tools.md) · status: Implemented · tested in simulation

> End-to-end check of the running simulation stack: waits until the fleet is up, gives it work, and passes only when every part ended in the RIGHT bin according to the digital twin's ground truth.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `main` | [36–131](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/smoke_test.py#L36-L131) | `()` |  |  | `mqtt_common.py:make_client`, `mqtt_common.py:connected_ok`, `config.py:topic`, `mqtt_common.py:parse_json`, `mqtt_common.py:start`, `config.py:describe_mode`, `mqtt_common.py:stop` | `publish config.topic(config.HMI_CONFIRM_TOPIC)`<br>`publish config.topic(config.HMI_PROMPT_TOPIC)`<br>`publish config.topic(config.INSTRUCTION_TOPIC)`<br>`subscribe [(config.topic(config.FLEET_STATUS_TOPIC), 0), (config.to...` |

#### `simulation/tools/scenarios.py`

480 lines · 2 classes, 12 methods, 10 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/scenarios.py) · agents: [AG15](AG15_Test_and_Health_Tools.md) · status: Implemented · tested in simulation

> Fault and recovery scenarios against the running simulation stack: the smoke test's big brother. Each scenario (simulation/config/scenarios/*.json) gives the fleet jobs, injects faults through the twin's control topic at defined moments (a time, or the n-th scheduler event of a kind), then checks:


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| **class `ScenarioError`** | [81–82](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/scenarios.py#L81-L82) | bases: ValueError |  |  |  |  |
| `load_scenario` | [86–110](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/scenarios.py#L86-L110) | `(path: str)` | `Dict[str, Any]` |  | `ScenarioError`, `parse_expect` |  |
| `parse_expect` | [113–121](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/scenarios.py#L113-L121) | `(v)` |  |  | `ScenarioError` |  |
| `lookup` | [124–130](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/scenarios.py#L124-L130) | `(result: Dict[str, Any], path: str)` |  |  |  |  |
| `check_expectations` | [133–143](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/scenarios.py#L133-L143) | `(result: Dict[str, Any], expect: Dict[str, Any])` | `List[str]` |  | `parse_expect`, `lookup` |  |
| `check_invariants` | [146–164](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/scenarios.py#L146-L164) | `(rows: List[Dict[str, Any]], bins: Dict[str, Any], invariants: List[str])` | `List[str]` | The twin's ground truth: every bin delivery, every camera verdict, per part. |  |  |
| `check_quiet` | [167–178](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/scenarios.py#L167-L178) | `(rows: List[Dict[str, Any]], quiet: List[Dict[str, Any]], fired_at: Dict[int, float])` | `List[str]` |  |  |  |
| **class `Bus`** | [182–279](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/scenarios.py#L182-L279) |  |  | One MQTT connection: sends jobs and commands, records what it sees. |  |  |
| `Bus.__init__` | [185–199](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/scenarios.py#L185-L199) | `()` |  |  | `mqtt_common.py:make_client`, `mqtt_common.py:guarded` |  |
| `Bus._on_connect` | [201–204](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/scenarios.py#L201-L204) | `(c, u, flags, rc, props)` |  |  | `mqtt_common.py:connected_ok`, `config.py:topic` | `subscribe config.topic('#')` |
| `Bus._on_message` | [206–227](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/scenarios.py#L206-L227) | `(c, u, msg)` |  |  | `mqtt_common.py:parse_json` |  |
| `Bus.connect` | [229–232](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/scenarios.py#L229-L232) | `()` |  |  | `mqtt_common.py:start` |  |
| `Bus.close` | [234–235](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/scenarios.py#L234-L235) | `()` |  |  | `mqtt_common.py:stop` |  |
| `Bus.twin_cmd` | [237–238](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/scenarios.py#L237-L238) | `(cmd: Dict[str, Any])` |  |  | `config.py:topic` | `publish config.topic('twin/control')` |
| `Bus.scheduler_cmd` | [240–241](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/scenarios.py#L240-L241) | `(cmd: Dict[str, Any])` |  |  | `config.py:topic` | `publish config.topic(config.COMMAND_TOPIC)` |
| `Bus.submit` | [243–246](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/scenarios.py#L243-L246) | `(instruction: Dict[str, Any])` | `str` |  | `config.py:topic` | `publish config.topic(config.INSTRUCTION_TOPIC)` |
| `Bus.wait` | [248–256](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/scenarios.py#L248-L256) | `(pred: Callable[[], bool], timeout: float, step: float=0.5)` | `bool` |  |  |  |
| `Bus.fleet_ready` | [259–265](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/scenarios.py#L259-L265) | `()` | `bool` |  |  |  |
| `Bus.plant_clear` | [267–269](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/scenarios.py#L267-L269) | `()` | `bool` |  |  |  |
| `Bus.why_not_ready` | [271–279](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/scenarios.py#L271-L279) | `()` | `str` |  |  |  |
| `run_scenario` | [283–366](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/scenarios.py#L283-L366) | `(bus: Bus, sc: Dict[str, Any], log=print)` | `Dict[str, Any]` |  | `simulation/tools/report.py:compute`, `check_invariants`, `check_expectations`, `check_quiet` |  |
| `teardown` | [369–407](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/scenarios.py#L369-L407) | `(bus: Bus, sc: Optional[Dict[str, Any]], log=print, timeout: float=240)` | `bool` | Bring the plant and the fleet back to a clean, idle state. |  |  |
| `summary_line` | [410–415](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/scenarios.py#L410-L415) | `(r: Dict[str, Any])` | `str` |  |  |  |
| `main` | [418–476](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/scenarios.py#L418-L476) | `(argv=None)` | `int` |  | `load_scenario`, `Bus`, `config.py:describe_mode`, `teardown`, `run_scenario`, `summary_line` |  |

#### `simulation/tools/mock_ollama.py`

95 lines · 1 classes, 4 methods, 2 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/mock_ollama.py) · agents: [AG15](AG15_Test_and_Health_Tools.md) · status: Implemented · tested in simulation

> A tiny stand-in for the Ollama API (/api/tags, /api/generate, /api/chat) for machines that cannot download a model (offline CI, a laptop without enough RAM). It understands the usual transport requests with simple rules and answers in the same JSON shape the reasoning agent asks Llama for.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `understand` | [27–49](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/mock_ollama.py#L27-L49) | `(text: str)` | `dict` |  |  |  |
| **class `H`** | [52–81](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/mock_ollama.py#L52-L81) | bases: BaseHTTPRequestHandler |  |  |  |  |
| `H.log_message` | [55–56](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/mock_ollama.py#L55-L56) | `(*a)` |  |  |  |  |
| `H._send` | [58–64](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/mock_ollama.py#L58-L64) | `(body)` |  |  |  |  |
| `H.do_GET` | [66–69](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/mock_ollama.py#L66-L69) | `()` |  |  | `H._send` |  |
| `H.do_POST` | [71–81](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/mock_ollama.py#L71-L81) | `()` |  |  | `H._send`, `understand` |  |
| `main` | [84–91](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/mock_ollama.py#L84-L91) | `()` |  |  |  |  |
<!-- END GENERATED -->

## C–D. Results

| Suite | Result | When / where |
|---|---|---|
| TSA offline subset (`test_validation`, `test_scheduler`, `test_modes`, `test_locations`, `test_stations`) | 73 passed | this documentation pass, Linux container, no broker |
| TSA full suite with a local mosquitto | 316 passed, 6 skipped | 2026-12-18, branch `claude/sim-hw-integration` |
| Smoke test | 2/2 | 2026-12-18, Docker stack |
| Scenarios | 7/7 | 2026-12-18, Docker stack |
| GUI (Playwright) | 15/15 (check script written for the WP2 verification; it is not in any repository) | 2026-12-18 |
| Central Reasoning Agent `pytest` | 19 passed | this pass |
| amr-agent `test_scheduler_link` | OK | this pass |
| manipulator-agent test scripts | all OK | this pass |
| dobot-nova2-vla-control `pytest` | 75 passed | this pass |

The command-by-command log of this pass is in [`output/command_verification.md`](../../output/command_verification.md).

## E. Commands

Run in `Task-Scheduler-Agent` (or in `simulation/` for the Compose commands).

| Purpose | Command | Tag |
|---|---|---|
| Offline tests | `python3 -m pytest -q tests/test_validation.py tests/test_scheduler.py tests/test_modes.py tests/test_locations.py tests/test_stations.py` | `VERIFIED` |
| All tests (broker tests skip without a broker) | `pytest` ([README L417](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/README.md?plain=1#L417)) | `FROM-DOCS`; run 2026-12-18 with mosquitto |
| Tests against your own broker | `TEST_MQTT_HOST=<broker> TEST_MQTT_USERNAME=<user> TEST_MQTT_PASSWORD=<password> pytest` | `FROM-DOCS` ([README L418–419](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/README.md?plain=1#L418-L419); credentials via environment only) |
| Smoke test in the stack | `docker compose run --rm smoke` | `TESTED-SIM` 2026-12-18 |
| Smoke test through the LLM | `python3 -m simulation.tools.smoke_test --prompt --jobs 1` | `FROM-DOCS` |
| All scenarios | `docker compose run --rm scenarios` (profile `test`) or `python3 -m simulation.tools.scenarios` | `TESTED-SIM` 2026-12-18 |
| List scenarios | `python3 -m simulation.tools.scenarios --list` | `VERIFIED` (7) |
| One health check | `docker compose exec agent-amr python3 -m simulation.tools.healthcheck agent robot_01/amr` | `FROM-CONFIG` (the container health check runs the same command; its output was `VERIFIED` on 2026-12-18) |
| Mock LLM | `docker compose --profile mock-llm up` and `LLM_HOST=mock-llm` in `.env` | `FROM-DOCS` ([mock_ollama L10](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/mock_ollama.py#L9)) |

## Limitations

- No test touches real hardware. The scenarios prove the software's reaction to *simulated* faults only.
- Timeouts are wall-clock: `TWIN_SPEED` makes the plant faster, not the agents' timeouts, so timeout scenarios take real time.
