# AG01 — Reasoning Agent

| Item | Value |
|---|---|
| Kind | Planning agent (natural language → validated job) |
| Repository · file | Task-Scheduler-Agent · [`reasoning_agent.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/reasoning_agent.py) (234 lines) + [`validation.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/validation.py) |
| Process | one Python process, client id `reasoning_agent` (`reasoning_agent-test` in TEST mode) |
| Runs on | the central server (REAL), any PC (TEST), Docker service `reasoning` (simulation) |
| Talks to | operator HMIs (app, GUI, `fleetctl`) · [AG02 Task Scheduler](AG02_Task_Scheduler.md) · Ollama |
| Status | `IMPLEMENTED` `TESTED-SIM` (mock LLM in Docker, unit tests). A run with the real Llama 3 8B is reported in the progress deck, but the twin has never run a real model. |

## A. Overview

**Purpose.** The agent turns an operator's sentence into a job the scheduler can run. An example sentence: "take ABCD from manufacturing_1, check it, good parts to packaging, bad to waste". It asks a local LLM on Ollama for a JSON object and validates the answer against `site.json`. It forwards only a valid job, optionally after the operator confirms it.

**Responsibilities**

1. Receive prompts on `hmi/user_prompt` (plain text or JSON).
2. Queue them (at most 100) and process them one at a time in a worker thread, so a slow model never blocks MQTT.
3. Call Ollama `/api/generate` with a system prompt generated from `site.json` (exact location names only).
4. Reject anything that is not a valid instruction:
   - "not understood";
   - a missing key;
   - an unknown location;
   - `success_dest == fail_dest`;
   - an unsafe product name.
5. Tell the operator on `hmi/feedback` what was understood or why it was rejected.
6. When `REQUIRE_CONFIRMATION` is on, hold the job until `hmi/confirm`, or discard it after 300 s.
7. Publish the accepted job on `scheduler/instructions`.

**Role in the system.** This is the first step of the "planner path": HMI → **reasoning agent** → scheduler → robot agents. The agent never talks to a robot. A wrong LLM answer can only reach the robots if it is a valid job; the scheduler validates every instruction again (decision D11 in [Technical Decisions](../../13_Appendices/Technical_Decisions.md)).

**Internal architecture**

```mermaid
flowchart LR
    classDef impl fill:#e6f4ea,stroke:#1e7b34,color:#0b3d1a
    classDef ext fill:#e3eefc,stroke:#1c4fa0,color:#0d2a5c
    classDef store fill:#fffbe6,stroke:#8a7a00,color:#3d3600
    IN["MQTT callback<br/>_on_message"]:::impl -->|"put_nowait"| Q[("queue.Queue<br/>maxsize 100")]:::store
    Q --> W["worker thread 'llm-worker'<br/>_work"]:::impl
    W --> PP["process_prompt"]:::impl
    PP -->|"HTTP POST /api/generate"| OL["Ollama<br/>(llama3:8b)"]:::ext
    PP --> V["validate_instruction<br/>(validation.py)"]:::impl
    SITE[("site.json")]:::store --> V
    SITE --> SP["build_system_prompt"]:::impl --> PP
    W -->|"REQUIRE_CONFIRMATION"| AW[("_awaiting<br/>TTL 300 s")]:::store
    W -->|"_forward"| OUT["publish<br/>scheduler/instructions"]:::impl
    AW -->|"hmi/confirm true"| OUT
    W --> FB["_feedback → hmi/feedback"]:::impl
```

*Figure: Internal structure of the reasoning agent (green = implemented code, blue = external service, yellow = data).*

**Dependencies**

| Kind | Item | Where set |
|---|---|---|
| Python | `paho-mqtt>=2.0,<3`, `python-dotenv>=1.0` (standard library `urllib` for HTTP) | [`requirements.txt`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/requirements.txt) |
| Modules | `config`, `modes`, `mqtt_common`, `validation` | same repository |
| Services | MQTT broker; Ollama with the configured model pulled | `.env` |
| Files | `site.json` (path `SITE_CONFIG_PATH`) | [`config.py` L83](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/config.py#L83) |

## B. Source mapping

| File | Role |
|---|---|
| [`reasoning_agent.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/reasoning_agent.py) | the agent (prompt building, LLM call, queue, confirmation, MQTT) |
| [`validation.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/validation.py) | `SiteConfig` (loads `site.json`) and `validate_instruction` (shared with the scheduler) |
| [`config.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/config.py) | topics, Ollama settings, `REQUIRE_CONFIRMATION`, run mode |
| [`mqtt_common.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/mqtt_common.py) | `make_client`, `start`/`stop`, `guarded` callbacks |
| [`modes.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/modes.py) | `--test` / `--real` command-line switch, applied before `config` is imported |

**Key functions (hand-written explanation)**

| Function | Purpose | Inputs → output | Internal processing | Calls / peers |
|---|---|---|---|---|
| [`build_system_prompt`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/reasoning_agent.py#L53) | Fixes the LLM to the plant's vocabulary | `SiteConfig` → `str` | Lists every location of `site.json` with its description. It requires exactly five keys, with the defaults `quality_station` (inspection) and `waste_area` (fail destination). It asks for `{"error": …}` when the request is not a transport job. | — |
| [`call_ollama`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/reasoning_agent.py#L72) | One LLM request | prompt text, system prompt → `dict` | Sends a `POST http://OLLAMA_HOST:OLLAMA_PORT/api/generate` with `stream:false`, `format:"json"` and `temperature:0`. The timeout is `OLLAMA_TIMEOUT_S`. The `response` field is parsed as JSON; invalid JSON raises `ValueError`. | Ollama |
| [`ReasoningAgent.__init__`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/reasoning_agent.py#L92) | Builds the agent | `site`, `llm` (injectable for tests), `client_id` | Creates the queue (maxsize 100), the `_awaiting` dict, the persistent MQTT session (`clean_session=False`) and the `llm-worker` thread. | `make_client`, `guarded` |
| [`_on_connect`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/reasoning_agent.py#L106) | Subscriptions | MQTT connect result | Subscribes to `hmi/user_prompt` (QoS 1), and to `hmi/confirm` only when confirmation is on. | broker |
| [`_on_message`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/reasoning_agent.py#L117) | Intake | MQTT message | Routes confirmations to `_handle_confirm`. Otherwise it accepts plain text or `{"prompt","request_id"}` (id ≤ 64 chars, else a new 8-hex id). It enqueues the prompt, or answers "agent busy, prompt dropped". | `_feedback` |
| [`process_prompt`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/reasoning_agent.py#L142) | LLM + validation | prompt, request id → instruction or `None` | On an LLM error it answers "language model error"; on `{"error"}` it answers "not understood". It drops an LLM-supplied `request_id` and runs `validate_instruction`; a validation failure is reported back together with the raw `llm_output`. | `call_ollama`, `validate_instruction`, `_feedback` |
| [`_work`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/reasoning_agent.py#L165) | Worker loop | queue | Waits up to 1 s for a prompt; while idle it runs `_expire_confirmations`. A valid job is either stored and answered with `needs_confirmation` plus `how_to_confirm`, or forwarded straight away. | `process_prompt`, `_forward` |
| [`_forward`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/reasoning_agent.py#L184) | Hand-over | instruction | Publishes the job on `scheduler/instructions` (QoS 1), then sends feedback with `forwarded: true`. | AG02 |
| [`_handle_confirm`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/reasoning_agent.py#L189) | Confirmation | `{"request_id","confirm"}` | An unknown id gets an error. `confirm: true` forwards the job; anything else answers `discarded: true`. | `_forward` |
| [`_expire_confirmations`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/reasoning_agent.py#L206) | Safety timeout | — | Drops jobs older than `CONFIRM_TTL_S` = 300 s ([L50](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/reasoning_agent.py#L50)) and tells the operator. | `_feedback` |
| [`run_forever`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/reasoning_agent.py#L216) / [`main`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/reasoning_agent.py#L229) | Process lifecycle | — | Starts the worker and the MQTT loop and waits for Ctrl+C. | `start`, `stop` |
| [`validate_instruction`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/validation.py#L99) | Shared validation | raw dict, `SiteConfig`, optional QC zones and reachable locations → clean dict or `InstructionError` | Checks the 5 required non-empty strings ([L18](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/validation.py#L18)) and the product pattern `^[A-Za-z0-9 _\-.]{1,64}$`. Every location must exist in `site.json` and the two destinations must differ. The scheduler also passes QC zones and reachable locations. | used by AG01 and AG02 |

**Complete function table (generated)**

<!-- BEGIN GENERATED: functions TSA:reasoning_agent.py,TSA:validation.py -->
#### `reasoning_agent.py`

234 lines · 1 classes, 10 methods, 3 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/reasoning_agent.py) · agents: [AG01](AG01_Reasoning_Agent.md) · status: Implemented · tested in simulation

> Natural-language prompt -&gt; validated instruction, via Ollama.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `build_system_prompt` | [53–69](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/reasoning_agent.py#L53-L69) | `(site: SiteConfig)` | `str` |  |  |  |
| `call_ollama` | [72–88](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/reasoning_agent.py#L72-L88) | `(prompt_text: str, system_prompt: str)` | `Dict[str, Any]` |  |  |  |
| **class `ReasoningAgent`** | [91–226](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/reasoning_agent.py#L91-L226) |  |  |  |  |  |
| `ReasoningAgent.__init__` | [92–103](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/reasoning_agent.py#L92-L103) | `(site: SiteConfig, llm=call_ollama, client_id: str='reasoning_agent')` |  |  | `build_system_prompt`, `mqtt_common.py:make_client`, `mqtt_common.py:guarded` |  |
| `ReasoningAgent._on_connect` | [106–115](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/reasoning_agent.py#L106-L115) | `(client, userdata, flags, reason_code, properties)` |  |  | `mqtt_common.py:connected_ok`, `config.py:topic` | `subscribe subs` |
| `ReasoningAgent._on_message` | [117–135](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/reasoning_agent.py#L117-L135) | `(client, userdata, msg)` |  |  | `config.py:topic`, `ReasoningAgent._handle_confirm`, `ReasoningAgent._feedback` |  |
| `ReasoningAgent._feedback` | [137–139](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/reasoning_agent.py#L137-L139) | `(request_id: str, **fields)` |  |  | `config.py:topic` | `publish config.topic(config.HMI_FEEDBACK_TOPIC)` |
| `ReasoningAgent.process_prompt` | [142–163](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/reasoning_agent.py#L142-L163) | `(prompt: str, request_id: str)` | `Optional[Dict[str, Any]]` | Returns the validated instruction, or None (after sending feedback). | `ReasoningAgent._feedback`, `validation.py:validate_instruction` |  |
| `ReasoningAgent._work` | [165–182](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/reasoning_agent.py#L165-L182) | `()` |  |  | `ReasoningAgent._expire_confirmations`, `ReasoningAgent.process_prompt`, `ReasoningAgent._feedback`, `config.py:topic`, `ReasoningAgent._forward` |  |
| `ReasoningAgent._forward` | [184–187](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/reasoning_agent.py#L184-L187) | `(instruction: Dict[str, Any])` |  |  | `config.py:topic`, `ReasoningAgent._feedback` | `publish config.topic(config.INSTRUCTION_TOPIC)` |
| `ReasoningAgent._handle_confirm` | [189–204](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/reasoning_agent.py#L189-L204) | `(text: str)` |  |  | `ReasoningAgent._feedback`, `ReasoningAgent._forward` |  |
| `ReasoningAgent._expire_confirmations` | [206–213](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/reasoning_agent.py#L206-L213) | `()` |  |  | `ReasoningAgent._feedback` |  |
| `ReasoningAgent.run_forever` | [216–226](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/reasoning_agent.py#L216-L226) | `()` |  |  | `mqtt_common.py:start`, `mqtt_common.py:stop` |  |
| `main` | [229–230](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/reasoning_agent.py#L229-L230) | `()` |  |  | `ReasoningAgent` |  |

#### `validation.py`

158 lines · 2 classes, 6 methods, 1 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/validation.py) · agents: [AG01](AG01_Reasoning_Agent.md), [AG02](AG02_Task_Scheduler.md) · status: Implemented · unit-tested

> Site configuration loading and instruction validation, shared by the scheduler and the reasoning agent so they can never disagree about which locations exist.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| **class `InstructionError`** | [25–26](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/validation.py#L25-L26) | bases: ValueError |  | The instruction is malformed or refers to something that doesn't exist. |  |  |
| **class `SiteConfig`** `@dataclass` | [30–96](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/validation.py#L30-L96) |  |  |  |  |  |
| `SiteConfig.load` `@classmethod` | [41–44](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/validation.py#L41-L44) | `(path: str)` | `'SiteConfig'` |  | `SiteConfig.from_dict` |  |
| `SiteConfig.from_dict` `@classmethod` | [47–71](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/validation.py#L47-L71) | `(data: Dict[str, Any])` | `'SiteConfig'` |  |  |  |
| `SiteConfig.timeout_for` | [73–74](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/validation.py#L73-L74) | `(action: str)` | `float` |  |  |  |
| `SiteConfig.retries_for` | [76–77](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/validation.py#L76-L77) | `(action: str)` | `int` |  |  |  |
| `SiteConfig.conveyor_for` | [79–87](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/validation.py#L79-L87) | `(location: str)` | `Optional[Dict[str, Any]]` | The conveyor settings of a QC location, or None when the part is inspected while the robot holds it. |  |  |
| `SiteConfig.job_locations` | [89–96](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/validation.py#L89-L96) | `(instruction: Dict[str, Any])` | `List[str]` | Every location the carrier robot may drive to for this job. | `SiteConfig.conveyor_for` |  |
| `validate_instruction` | [99–158](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/validation.py#L99-L158) | `(instruction: Any, site: SiteConfig, inspection_zones: Optional[Iterable[str]]=None, re...)` | `Dict[str, Any]` | Returns a cleaned copy of the instruction or raises InstructionError. | `InstructionError` |  |
<!-- END GENERATED -->

## C. Execution workflow

1. **Initialisation.**
   - `modes.apply_cli_mode()` reads `--test` / `--real` before `config` is imported.
   - `config` loads `.env` (python-dotenv) and sets the topic prefix (`sim/` in TEST mode).
   - `main()` loads `site.json` (`SiteConfig.load`) and builds the agent.
2. **Configuration.**
   - `OLLAMA_HOST`, `OLLAMA_PORT` (11434), `OLLAMA_MODEL` (default `llama3:8b`) and `OLLAMA_TIMEOUT_S` (60 s in `config.py`, 120 s in the Docker stack).
   - `REQUIRE_CONFIRMATION`: default `False` in [`config.py` L110](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/config.py#L110), `1` in both `.env.example` files and in the compose file.
3. **Input.** A prompt arrives on `hmi/user_prompt` from the mobile app, the GUI (`POST /api/prompt`), or `fleetctl prompt`.
4. **Processing.**
   - The prompt is queued.
   - The worker calls the LLM (temperature 0, JSON mode) and validates the answer.
5. **Decision.**
   - Valid with confirmation on: the job is held and the operator is asked.
   - Valid with confirmation off: the job is forwarded.
   - Invalid: the operator gets the reason.
6. **Communication.** Feedback goes to `hmi/feedback`; jobs go to `scheduler/instructions`.
7. **Output.** A clean instruction `{product, source, quality_check, success_dest, fail_dest, request_id}`.
8. **Error handling.** These cases each produce a feedback message instead of an exception:
   - LLM timeout or HTTP error;
   - invalid JSON from the model;
   - validation failure;
   - full queue;
   - unknown confirmation id;
   - an expired confirmation.
   
   `guarded` wraps the MQTT callbacks, so a bug in a callback is logged instead of killing the network thread.
9. **Shutdown.** Ctrl+C or SIGINT sets the stop event, and the MQTT client disconnects. Jobs that were awaiting confirmation are lost, because they live only in memory.

```mermaid
sequenceDiagram
    autonumber
    participant H as HMI (app / GUI / fleetctl)
    participant R as Reasoning agent
    participant L as Ollama
    participant S as Scheduler
    H->>R: hmi/user_prompt {"prompt","request_id"}
    R->>L: POST /api/generate (system prompt from site.json, format json, temperature 0)
    L-->>R: {"product","source","quality_check","success_dest","fail_dest"}
    R->>R: validate_instruction(site.json)
    alt invalid or "error"
        R-->>H: hmi/feedback {ok:false, error, llm_output?}
    else REQUIRE_CONFIRMATION
        R-->>H: hmi/feedback {ok:true, instruction, needs_confirmation:true, how_to_confirm}
        H->>R: hmi/confirm {"request_id","confirm":true}
        R->>S: scheduler/instructions (QoS 1)
        R-->>H: hmi/feedback {forwarded:true}
    else confirmation off
        R->>S: scheduler/instructions (QoS 1)
        R-->>H: hmi/feedback {forwarded:true}
    end
    Note over R: unconfirmed jobs expire after 300 s
```

*Figure: Prompt handling, with and without operator confirmation.*

## D. Communication

| Interface | Direction | Topic / endpoint (REAL; TEST adds `sim/`) | QoS · retain | Payload | Frequency | Timeout / failure handling |
|---|---|---|---|---|---|---|
| MQTT | subscribe | `hmi/user_prompt` | 1 | text, or `{"prompt": str, "request_id": str≤64}` | per operator request | queue full → "agent busy, prompt dropped" |
| MQTT | subscribe (only if confirmation on) | `hmi/confirm` | 1 | `{"request_id": str, "confirm": bool}` | per answer | unknown id → error feedback |
| MQTT | publish | `hmi/feedback` | 1 | `{request_id, ts, ok, prompt?, instruction?, needs_confirmation?, how_to_confirm?, forwarded?, discarded?, error?, llm_output?}` | per prompt (1–3 messages) | — |
| MQTT | publish | `scheduler/instructions` | 1 | `{product, source, quality_check, success_dest, fail_dest, request_id}` | per accepted job | scheduler re-validates |
| HTTP | request/response | `POST http://OLLAMA_HOST:11434/api/generate` | — | `{model, prompt, system, stream:false, format:"json", options:{temperature:0}}` → `{"response": "<json text>"}` | per prompt | `OLLAMA_TIMEOUT_S`; no retry (the operator resends) |

Example feedback for a job that waits for confirmation (field names from [`_work`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/reasoning_agent.py#L165); the values are illustrative):

```json
{"request_id": "a1b2c3d4", "ts": 1766200000.0, "ok": true,
 "instruction": {"product": "ABCD", "source": "manufacturing_1", "quality_check": "quality_station",
                 "success_dest": "package_area", "fail_dest": "waste_area", "request_id": "a1b2c3d4"},
 "needs_confirmation": true, "how_to_confirm": "..."}
```

## E. Commands

Run every command in the root of the Task-Scheduler-Agent checkout, with its virtual environment active. The badges are defined in [Command conventions](../../07_Command_Reference/Command_Conventions.md).

| Purpose | Command | Source / verification |
|---|---|---|
| Start in REAL mode, together with the scheduler (the normal way) | `python3 launch.py server` | README; `launch.py server` (`role_server`) `FROM-DOCS` |
| Start without the LLM (scheduler only) | `python3 launch.py server --no-llm` | `launch.py --help` (check `tsa-launch-server-help`) `VERIFIED` |
| Start TEST mode with LLM and simulated fleet | `python3 launch.py test --with-llm` | README; `launch.py test --help` `VERIFIED` |
| Run this agent alone | `python3 reasoning_agent.py` (REAL) · `python3 reasoning_agent.py --test` | `modes.apply_cli_mode` `FROM-DOCS` |
| Stop | Ctrl+C in its terminal; the systemd unit `robot-fleet-server` stops scheduler and agent together | `deploy/systemd/robot-fleet-server.service` |
| Restart (Linux service) | `sudo systemctl restart robot-fleet-server` | standard `systemctl` verb on the unit [`deploy/systemd/robot-fleet-server.service`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/deploy/systemd/robot-fleet-server.service); install steps in README L394–399 `FROM-DOCS` |
| Docker (simulation) | `docker compose up -d --wait` in `simulation/` with `COMPOSE_PROFILES=planner,llm` (or `planner,mock-llm` with `LLM_HOST=mock-llm`) | `VERIFIED` (2026-12-18, mock LLM) |
| Logs (Docker) | `docker compose logs -f reasoning` | `FROM-CONFIG` (service name from `docker-compose.yml`; `docker compose logs` for all services was `VERIFIED` on 2026-12-18) |
| Logs (systemd) | `journalctl -u robot-fleet-server -f` | README `FROM-DOCS` |
| Health (Docker) | `docker compose ps reasoning` (shows `healthy` while the LLM answers) · inside: `python3 -m simulation.tools.healthcheck llm` | health check `VERIFIED` 2026-12-18 (output `healthy: http://mock-llm:11434/api/tags: HTTP 200`) |
| Send a prompt | `python3 tools/fleetctl.py prompt "take ABCD from manufacturing_1 ..."` (add `--test` for the `sim/` namespace) | `tools/fleetctl.py` usage `FROM-DOCS` |
| Confirm / reject | `python3 tools/fleetctl.py confirm <request_id>` · `python3 tools/fleetctl.py reject <request_id>` | `tools/fleetctl.py` `FROM-DOCS` |
| Watch feedback (Docker stack) | `docker compose exec broker mosquitto_sub -t 'sim/hmi/feedback' -v` | `FROM-CONFIG`, not run: the broker image has `mosquitto_sub` (its health check uses it); topic from `config.py` |
| Check that Ollama answers | `curl http://<OLLAMA_HOST>:11434/api/tags` | `FROM-CONFIG`, not run: Ollama's model-list endpoint, the same URL the simulation's `llm` health check probes |
| Debug | `LOG_LEVEL=DEBUG python3 reasoning_agent.py --test` | `LOG_LEVEL` read at [L46](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/reasoning_agent.py#L46) |

## Status, limitations and open points

- **Single model call.** The agent has no planning, monitoring or recovery. The owner wants it replaced by the [Central Reasoning Agent](AG08_Central_Reasoning_Agent.md), but in the code the CRA cannot finish a job yet.
- **Confirmation memory.** Jobs awaiting confirmation are not persisted, so a restart drops them.
- **Configuration risk.** `REQUIRE_CONFIRMATION` defaults to `False` in `config.py` when `.env` lacks it. An inline comment after the value in `.env`, under systemd, has the same effect (known issue 5 in [Known Issues](../../10_Troubleshooting/Common_Errors.md)). Set it explicitly.
- **Model verification.** The twin has only run the mock LLM (rule-based). Real Llama 3 8B latency and accuracy were never measured in this repository.
