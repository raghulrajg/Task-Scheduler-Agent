# 5.3 Simulation configuration

All settings of the Docker twin live in `simulation/.env` (copied from `simulation/.env.example`, never committed) and in the JSON files of `simulation/config/`. Nothing in the twin needs a hard-coded value to be edited in code.

## Compose profiles

| Profile | Starts | Choose |
|---|---|---|
| *(none)* | `broker`, `twin`, `agent-amr`, `agent-arm`, `agent-qc`, `gui`, `recorder` | always |
| `planner` | `scheduler`, `reasoning` (orchestrator A) | exactly one of `planner` / `central` |
| `central` | `central` (orchestrator B; needs the CRA repository next to the TSA repository) | |
| `llm` | `ollama`, `ollama-pull` (downloads the model once) | exactly one of `llm` / `mock-llm`, or neither when `LLM_HOST=host.docker.internal` |
| `mock-llm` | `mock-llm` (rule-based stand-in for Ollama, no download) | |
| `test` | `smoke`, `scenarios` (run with `docker compose run --rm …`) | on demand |

Default in `.env.example`: `COMPOSE_PROFILES=planner,llm` and `ORCHESTRATOR=planner`. The full service list with every profile enabled has 15 services (`VERIFIED` with `docker compose … config --services`).

## `.env` keys

| Key | Default (`.env.example` / compose) | Meaning |
|---|---|---|
| `COMPOSE_PROFILES` | `planner,llm` | which optional services start (above) |
| `ORCHESTRATOR` | `planner` | which orchestrator the GUI addresses: `planner` or `central` |
| `LLM_HOST` | `ollama` | host of the Ollama API: `ollama`, `mock-llm` or `host.docker.internal` |
| `OLLAMA_MODEL` | `llama3:8b` | model of the reasoning agent; smaller: `llama3.2:3b`, `llama3.2:1b` |
| `CENTRAL_OLLAMA_MODEL` | `llama3:8b` | model of the CRA's goal parser |
| `OLLAMA_TIMEOUT_S` | `120` | LLM request timeout (the code default outside Docker is 60; see [Discrepancies](../13_Appendices/Discrepancies.md)) |
| `REQUIRE_CONFIRMATION` | `1` | operator confirms every LLM-parsed job in the GUI (the code default outside Docker is off) |
| `TWIN_SPEED` | `1` | plant speed factor; timeouts stay wall-clock, so calibrate at 1 only |
| `TWIN_SEED` | empty | random seed for part quality, camera and noise; empty = new world each start |
| `TWIN_FEEDBACK_PORT` | `30004` | Dobot real-time feedback emulation inside the compose network; `-1` = off |
| `TWIN_STATE_SAVE_S` | `5` | how often the twin saves its state to the `twin-state` volume |
| `RECORDER_KEEP_DAYS` | `7` | recording retention; `0` = forever |
| `RECORDER_MAX_MB` | `500` | recording size limit; `0` = none |
| `RECORDER_DOWNSAMPLE` | `twin/state=1` | per-topic rate limit (messages per second) |
| `GUI_PORT` · `MQTT_PORT` · `MQTT_WS_PORT` · `OLLAMA_PORT` | `8080` · `1883` · `9001` · `11434` | host ports |
| `BROKER_BIND` · `GUI_BIND` · `OLLAMA_BIND` | `127.0.0.1` | host address the ports listen on; `0.0.0.0` only on a trusted network, and then set `GUI_PASSWORD` |
| `GUI_PASSWORD` | empty | GUI login (user `operator`, HTTP Basic); empty = no login ([`_authorized`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L305-L320)) |
| `FLEET_TAG` | `latest` | image tag |
| `LOG_MAX_SIZE` · `LOG_MAX_FILE` | `10m` · `5` | container log rotation |
| `LOG_LEVEL` | `INFO` | log level of the TSA services |
| `MQTT_USERNAME` (+ password) | empty | only when the stack uses an authenticated broker; the twin's own broker is anonymous |
| `CENTRAL_AGENT_DIR` | `../../central-reasoning-agent` | build context of the `central` service |

Variables that every TSA container gets from the `x-fleet` anchor and that you normally do not change: `RUN_MODE: test`, `MQTT_BROKER_HOST: broker`, `ROBOT_METADATA_PATH: simulation/config/robots_metadata.json`, `SITE_CONFIG_PATH: site.json`, `TWIN_HOST: twin`, `TWIN_STATIONS_FILE: simulation/config/stations.json` (`simulation/docker-compose.yml` L25–53).

## Configuration files of the twin

| File | Content | Used by |
|---|---|---|
| `simulation/config/twin_layout.json` | `floor`, `amr`, `arm`, `conveyor`, `camera`, `noise`, `sources`, `bins`: geometry, speeds, durations, battery model, belt and camera behaviour, stock and bins | twin |
| `simulation/config/stations.json` | AMR coordinates of the named locations in the twin | twin, AMR agent in Docker |
| `simulation/config/robots_metadata.json` | the simulated fleet for the scheduler | scheduler |
| `simulation/config/agents/robot_01_amr.json` · `robot_01_arm.json` · `qc_01_conveyor.json` | the same agent configs as the plant, pointed at the twin | agent containers |
| `simulation/config/central_fleet.json` | only the robots that exist in the twin (works around CRA gap 3) | `central` |
| `simulation/config/scenarios/*.json` | seven fault/recovery scenarios | `scenarios` |
| `site.json` (repository root) | locations, products, timeouts, retries — shared with the plant | reasoning agent, scheduler |

### Noise knobs (`twin_layout.json` → `noise`)

All default to 0 (the ideal plant) and are **not measurements** of the real cell (decision D24). They can be changed at run time with `twin/control {"cmd": "noise", "knobs": {…}, "seed": N}`.

| Knob | Effect |
|---|---|
| `amr_stop_error_sd_m` · `amr_yaw_error_sd_deg` | arrival position and heading error (standard deviation per axis) |
| `amr_speed_jitter` · `arm_time_jitter` · `belt_speed_jitter` | standard deviation of a per-mission speed or duration factor around 1 (factors clipped to 0.5–1.5) |
| `arm_grasp_fail_p` | probability that a grasp check fails |
| `camera_time_sd_s` | extra camera latency, `|N(0, sd)|` |

### Scenario file format

Example: `simulation/config/scenarios/grasp_failure_retry.json`.

```json
{
  "description": "The first pick fails its grasp check: the scheduler retries the pick once and the job still completes.",
  "jobs": 1,
  "faults": [
    {"when": {"event": "subtask_dispatched", "action": "pick", "nth": 1},
     "twin": {"cmd": "arm_fail_next"}}
  ],
  "expect": {"jobs.completed": 1, "jobs.failed": 0, "steps.pick.failed": 1,
             "retries.by_action.pick": 1, "twin.delivered": 1},
  "timeout_s": 300
}
```

A fault fires at a time or at the n-th scheduler event of a kind; `expect` keys are KPI paths from the report. Every scenario also checks two invariants on the twin's ground truth: no misroute, and no part in a good bin without an OK verdict ([`check_invariants`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/scenarios.py#L146-L164)).

## Changing the twin safely

- Keep `RUN_MODE: test`. The twin refuses REAL mode, and TEST mode keeps every topic under `sim/` even on the plant broker.
- Change timings and geometry in `twin_layout.json` **only from measured values** of the real cell; the report prints calibration hints but never applies them.
- The configuration files are copied into the image (`COPY . .` in `simulation/Dockerfile`; only `central_fleet.json` is mounted). After changing `site.json` or a file in `simulation/config/`, rebuild and restart with `docker compose up -d --build`; the reasoning agent and the scheduler read `site.json` only at start ([`reasoning_agent.py` L230](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/reasoning_agent.py#L230), [`scheduler_service.py` L66](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler_service.py#L66)).
