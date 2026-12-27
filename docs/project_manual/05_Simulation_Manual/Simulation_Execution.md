# 5.2 Simulation execution

Step-by-step procedures for each simulation level. Every command shows **where to run it**, its **tag** (see [Command conventions](../07_Command_Reference/Command_Conventions.md)) and the **expected result**. Paths are relative to the repository named in each section. Windows equivalents are in [Windows commands](../07_Command_Reference/Windows_Commands.md) and are untested.

## Before you start

| Need | For | Check |
|---|---|---|
| Python 3.9 or newer (TSA README L81; the images use 3.12; this pass used 3.13) | levels 1–3, 6–8 | `python3 --version` |
| `pip install -r requirements.txt` (TSA) | level 3 | `python3 -c "import paho.mqtt"` |
| `pip install -r requirements-dev.txt` (TSA) | tests, ONIX simulator | `python3 -m pytest --version` |
| An MQTT broker (Mosquitto or the plant EMQX) | level 3 | `.env` → `MQTT_BROKER_HOST` |
| Docker Engine + Compose v2 (Ubuntu) or Docker Desktop with WSL 2 (Windows) | levels 4–5 | `docker compose version` |
| About 5 GB free for the `llama3:8b` model (or use `mock-llm`) | level 4 with `llm` | — |

## Level 1 — offline demo (no broker, no network)

Run in: `Task-Scheduler-Agent/`. Source: [`offline_demo.py` L1–21](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/offline_demo.py#L1-L21).

```bash
python3 offline_demo.py -q
```

Tag `VERIFIED` (2026-12-21, 1.4 s; last line `11/11 scenarios passed`). Expected: one PASS line per scenario (11 scenarios) and exit code 0. Other forms: `python3 offline_demo.py --list`, `python3 offline_demo.py qc_fail pick_fail`, `python3 offline_demo.py --jobs 10 --qc-pass-rate 0.7 --seed 1`.

## Level 3 — `launch.py test` (simulated fleet on a broker)

Run in: `Task-Scheduler-Agent/` with a `.env` that names a reachable broker. Source: TSA README L237–241 and L259–261. Tag `FROM-DOCS` (the `--help` of every role is `VERIFIED`; a full run needs a broker and was not repeated in this pass).

```bash
python3 launch.py test --jobs 5 --speed 4
```

Expected: the scheduler and a simulated fleet start under `sim/` topics, five jobs are submitted, and their progress is printed with a prefix per program. Ctrl+C stops all programs.

| Variant | Command | Note |
|---|---|---|
| with the reasoning agent | `python3 launch.py test --with-llm` | needs Ollama (`OLLAMA_HOST`) |
| stress | `python3 launch.py test --fail-rate 0.2 --qc-pass-rate 0.5` | random action failures and rejects |
| real conveyor driver, simulated Opta | `python3 launch.py test --conveyor --jobs 3` | uses `tools/conveyor_sim.py` |
| one real subsystem | `python3 launch.py test --hardware agents/robot_01_arm.json` | `NEEDS-HW`: **the real arm moves**; follow [Physical device integration](../06_Hardware_Integration/Physical_Device_Integration.md) first |

## Level 4 — Docker digital twin

Run in: `Task-Scheduler-Agent/simulation/`. Source: `simulation/README.md` L38–60, L103–114, L130–145.

### 4.1 Configure

```bash
cp .env.example .env
```

Edit `.env` (never commit it): choose **one** orchestrator (`planner` or `central`) and **one** LLM source (`llm` or `mock-llm`) in `COMPOSE_PROFILES`. For a machine without the model download, use `COMPOSE_PROFILES=planner,mock-llm` and `LLM_HOST=mock-llm` (README L55). All keys are explained in [Simulation configuration](Simulation_Configuration.md).

### 4.2 Start

```bash
docker compose up -d --build --wait
```

Tag `FROM-DOCS` (README L41). Verified on 2026-12-18 on Ubuntu with profiles `planner,mock-llm` in the equivalent two-step form, because the build in that environment needed the proxy's CA certificate as a build secret (README L56):

```bash
docker build --secret id=extra_ca,src=/path/ca.crt -f simulation/Dockerfile -t fleet-twin ..
docker compose up -d --no-build --wait
```

Observed: every container reported `Healthy` and the command returned after **29 s** with exit code 0. With the `llm` profile the first start also downloads the model; follow it with `docker compose logs -f ollama-pull` until it prints `success`.

```bash
docker compose ps
```

Tag `VERIFIED` (2026-12-18). Expected: every service `running` and `healthy` (the `central` service has no health check).

Open the GUI at `http://localhost:8080` (bound to 127.0.0.1 by default). See the [GUI operation manual](../09_Graphical_Manual/GUI_Operation_Manual.md).

### 4.3 Run a job

From the GUI's operator console (natural language or the structured job form), or from the command line:

```bash
docker compose run --rm smoke
```

Tag `VERIFIED` (2026-12-18). Observed output (excerpt):

```text
jobs completed: 2  failed: 0  parts delivered: 2  misrouted: 0  (twin totals: {...})
PASS: every part went through QC and ended in the right bin
```

Through the LLM path: `docker compose run --rm smoke python3 -m simulation.tools.smoke_test --prompt --jobs 1` (`FROM-DOCS`, README L106).

### 4.4 Fault and recovery scenarios

```bash
docker compose run --rm scenarios
```

Tag `VERIFIED` (2026-12-18, about 15 minutes). Observed summary:

```text
PASS  amr_estop_recovery             80 s  jobs 1/1 done, 0 failed, 0 cancelled; retries 1; delivered 1, misrouted 0
PASS  baseline                      110 s  jobs 2/2 done, 0 failed, 0 cancelled; retries 0; delivered 2, misrouted 0
PASS  belt_jam_fail_closed          148 s  jobs 0/1 done, 1 failed, 0 cancelled; retries 1; delivered 0, misrouted 0
PASS  camera_miss_seen_by_twin       56 s  jobs 1/1 done, 0 failed, 0 cancelled; retries 0; delivered 1, misrouted 1
PASS  camera_offline_fail_closed    148 s  jobs 0/1 done, 1 failed, 0 cancelled; retries 1; delivered 0, misrouted 0
PASS  grasp_failure_retry            61 s  jobs 1/1 done, 0 failed, 0 cancelled; retries 1; delivered 1, misrouted 0
PASS  noise_within_tolerance        113 s  jobs 2/2 done, 0 failed, 0 cancelled; retries 0; delivered 2, misrouted 0

7 of 7 scenarios passed
```

`camera_miss_seen_by_twin` passes **because** the twin detects the misroute that the cell cannot see (the camera passes a defective part). One scenario or a list: `docker compose run --rm scenarios python3 -m simulation.tools.scenarios grasp_failure_retry amr_estop_recovery`; list them with `… --list` (`VERIFIED` without Docker: `python3 -m simulation.tools.scenarios --list`).

### 4.5 KPIs from the recording

```bash
docker compose exec recorder python3 -m simulation.tools.report /app/state/fleet.db
```

Tag `VERIFIED` (2026-12-18). Prints jobs, success rate, throughput, step times per action (median, p90), accept latency, arrival error, QC verdict wait, retries, heartbeat gaps and, in the twin, misroutes. Comparing with a real recording: `report sim.db --compare real.db` (README L137–140; no real recording exists).

### 4.6 Inject faults by hand

Use the GUI's fault panel, or publish on `sim/twin/control` (18 commands, [AG12](../03_Agent_Documentation/Individual_Agent_Manuals/AG12_Digital_Twin_Engine.md)), for example from the host with Mosquitto clients installed:

```bash
mosquitto_pub -h 127.0.0.1 -t sim/twin/control -m '{"cmd": "belt_jam", "on": true}'
```

Tag `FROM-CONFIG`, not run (command names from `TwinEngine.control`, [engine L157–244](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/engine.py#L157-L244)); `on` is the argument the GUI sends for the toggles ([app.js L467–468](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L467-L468)).

### 4.7 Stop, restart, reset

| Action | Command | Effect |
|---|---|---|
| Stop and remove containers | `docker compose down` | volumes (state, recording, model) are kept |
| Restart one service | `docker compose restart twin` | the twin restores counters, bins, stock and poses; parts in flight become `lost_on_restart` (`VERIFIED` 2026-12-18; `restart broker` and `restart scheduler` were also run, each followed by a passing smoke test) |
| A fresh plant | `docker compose down` then `docker volume rm fleet-twin_twin-state` | README L143 |
| Remove everything | `docker compose down -v` | **also deletes the scheduler state, the recording and the downloaded model** (README L144) |

### 4.8 Orchestrator B in the twin

```bash
COMPOSE_PROFILES=central,llm ORCHESTRATOR=central docker compose up -d --build
```

Tag `FROM-DOCS` (README L184). Needs `central-reasoning-agent` checked out next to the TSA repository (or `CENTRAL_AGENT_DIR`). Expected today: the CRA connects and plans, but **does not complete a job** (README L186–191, [AG08](../03_Agent_Documentation/Individual_Agent_Manuals/AG08_Central_Reasoning_Agent.md)).

## Level 5 — mirror mode (real plant, read-only)

Run in: `Task-Scheduler-Agent/simulation/`. Source: README L154.

```bash
docker compose -f docker-compose.mirror.yml --env-file ../.env up -d --build
```

Tag `FROM-DOCS`, `NEEDS-HW` (needs the plant broker). It requires `MQTT_BROKER_HOST` (Compose stops with "set MQTT_BROKER_HOST (the plant EMQX)" otherwise; observed when the variable was missing). The GUI listens on port 8081 and is read-only unless `GUI_ALLOW_CONTROL=1`.

## Levels 6–8 — other simulators

| Level | Run in | Command | Tag · expected |
|---|---|---|---|
| CRA training/evaluation simulator | `central-reasoning-agent/` | `python3 train.py --help` (options), `python3 -m pytest -q` | `VERIFIED`: help prints; 19 passed |
| Manipulator, fake arm and vision | `manipulator-agent/` | `python3 pick_runner.py --dry-run --fake-vision demo` | `VERIFIED`: ends with `[finished] 1 cycles, 0 failed` |
| VLA controller dry run | `dobot-nova2-vla-control/` | `python3 -m nova2_vla --dry-run run "pick the object 'red_block' place the 'bin_A'"` | `VERIFIED`: `=> DONE: red_block placed at bin_A by the vla grasp …` in 8–11 s; the dry run uses a mock grasp policy (`MockGraspPolicy`, [cli L84](https://github.com/raghulrajg/dobot-nova2-vla-control/blob/a30bb13ab8dd86e1f9c1139fec31265a93ab4830/nova2_vla/cli.py#L84)) and writes a log folder under `runs/` |
| VLA list in dry run | `dobot-nova2-vla-control/` | `python3 -m nova2_vla --dry-run list` | `VERIFIED`: **exits 2**, because `robot.table_z_m` is not set in `config/cell.yaml` (see [Common errors](../10_Troubleshooting/Common_Errors.md)) |
