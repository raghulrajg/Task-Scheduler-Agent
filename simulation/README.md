# Simulation & digital twin

One `docker compose up` brings up the **whole fleet on one machine**: every
agent of the cell, a **local Llama model**, a **digital twin** of the plant, and a
**web GUI** to drive and watch it. Use it to validate the end-to-end process
(LLM prompt → plan → robots → conveyor QC → right bin) before anything moves
on the real robots, to rehearse faults, and to demo the system.

![The simulation GUI after one operator job](docs/gui.png)

## What runs

| Service | What it is | Code |
|---|---|---|
| `broker` | Mosquitto (stands in for the plant's EMQX) | `mosquitto/mosquitto.conf` |
| `ollama` + `ollama-pull` | Local Llama (`llama3:8b` by default), pulled on first start | profile `llm` |
| `twin` | **Digital twin** of the cell: emulated ONIX AMR, Dobot Nova 2 (dashboard 29999 and real-time feedback 30004), Opta conveyor and SC3000 camera, each on its **real interface**; optional seeded sim-to-real noise; counters, bins and poses survive a restart | `twin/` |
| `agent-amr` | `robot_agent.py` + **`onix` driver** → twin's ONIX API (HTTP 3000, WS 4000/7000) | real agent |
| `agent-arm` | `robot_agent.py` + **`dobot` driver** → twin's dashboard port 29999 | real agent |
| `agent-qc` | `robot_agent.py` + **`conveyor_inspection` driver** ← twin's Opta verdicts on MQTT | real agent |
| `scheduler` | `scheduler_service.py` (the planner) | profile `planner` |
| `reasoning` | `reasoning_agent.py`: natural language → local Llama → validated job | profile `planner` |
| `central` | Central Reasoning Agent (RL + LLM), **instead of** scheduler + reasoning | profile `central` |
| `gui` | Web GUI on <http://localhost:8080> | `gui/` |
| `mock-llm` | Rule-based stand-in for Ollama, for offline/CI machines (not a model) | profile `mock-llm` |
| `recorder` | Flight recorder: every MQTT message of the run into SQLite (read-only, never publishes) | `recorder/` |
| `smoke` | End-to-end check: `docker compose run --rm smoke` | profile `test` |
| `scenarios` | Fault and recovery scenarios with ground-truth checks: `docker compose run --rm scenarios` | profile `test` |

The robot agents, scheduler and reasoning agent are the **same code and
drivers as the deployment**, only pointed at the twin. Only the hardware is
emulated. Everything runs in TEST mode (topics under `sim/`, client ids with
`-test`), and the twin refuses to start in REAL mode, so a simulated robot or
verdict can never answer for the real fleet.

## Start

```bash
cd simulation
cp .env.example .env                  # pick profiles, model, ports, GUI password
docker compose up -d --build --wait   # returns when every service is healthy; first start downloads llama3:8b (~4.7 GB)
docker compose logs -f ollama-pull    # wait for "success" once
open http://localhost:8080
```

Every long-running service except the optional `central` has a health check (agents: a fresh retained heartbeat; scheduler: a fresh
`running` status; reasoning: the LLM answers; recorder: its database heartbeat), so `--wait` fails and names
the service that is not up. `docker compose ps` shows the same. The broker, GUI and Ollama ports listen on
**127.0.0.1 only** by default (the broker is anonymous and the GUI can command the twin); set
`BROKER_BIND` / `GUI_BIND` / `OLLAMA_BIND=0.0.0.0` in `.env` to open them to the network, then set
`GUI_PASSWORD`. Container logs are rotated (`LOG_MAX_SIZE`, `LOG_MAX_FILE`).

- **GPU:** `docker compose -f docker-compose.yml -f docker-compose.gpu.yml up -d` (NVIDIA Container Toolkit).
- **Small machine / CPU only:** set `OLLAMA_MODEL=llama3.2:3b` (or `llama3.2:1b`) in `.env`.
- **No internet for the model (CI):** `COMPOSE_PROFILES=planner,mock-llm` and `LLM_HOST=mock-llm`.
- **Behind a TLS-inspecting proxy:** `docker build --secret id=extra_ca,src=/path/ca.crt -f simulation/Dockerfile -t fleet-twin ..` once, then `docker compose up -d --no-build`.
- **Ollama already installed on this computer:** `LLM_HOST=host.docker.internal` and no `llm` profile
  (works on Windows, macOS and Linux; on Linux the host's Ollama must listen beyond 127.0.0.1).
- **Windows 10/11:** Docker Desktop with the WSL 2 backend. Run the commands in PowerShell or a WSL shell;
  keep the volumes as they are (named volumes: SQLite and the state files are not safe on a Windows bind mount).

## Use the GUI

- **Operator:** type a request ("take ABCD from manufacturing 1, check it, good parts to packaging, bad to waste").
  The reasoning agent asks the local Llama, validates the JSON, and shows what it understood.
  Press **Confirm** (as on the real plant, `REQUIRE_CONFIRMATION=1`). Or submit a structured job without the LLM.
- **Plant:** the AMR drives on the map frame of `stations.json`, the arm reaches to the source, belt and bins,
  parts ride the belt S1 → S2 (camera) → S3, and land in the bins. Green = OK, red = NG, ✕ = truly defective.
- **Conveyor / arm panels:** the Opta state machine (same states and timings as the deploy sketch), sensors,
  verdicts; the Nova 2 side view with joints, project and phase.
- **Robots / Jobs:** heartbeats, health, scheduler state of every job; Reset / Maintenance / Cancel.
- **KPIs:** jobs done/failed, OK/NG, **routed right / misrouted** against the twin's ground truth, cycle time.
- **Fault injection:** e-stop, blocked path, lost localization, low battery; arm alarm, failed grasp;
  belt jam, camera offline, forced OK / NG / garbage verdicts, Opta RESET; defect rate, camera miss rate, speed.
- **Links:** every communication link and how fresh it is, judged by the GUI server: broker, scheduler, each
  agent's heartbeat (age against the site's `heartbeat_timeout_s`), the LLM endpoint, and the twin's emulated
  device interfaces with their clients (marked **SIM**, so nobody takes them for the real cell). A device
  link is *ok* while a client is connected or one used it within `heartbeat_timeout_s`, otherwise *idle*: the
  ONIX driver opens a WebSocket per request, so "0 clients, last connection 1 s ago" is a link in use.

### Screenshots

Each panel on its own, taken from this stack with the mock LLM during one operator job and then an AMR
e-stop injected from the fault panel. The whole page at the top of this README is from the same run.

| | |
|---|---|
| ![Plant map](docs/screenshots/01_plant_map_amr_carrying_part.png)<br>**Plant:** `robot_01` carries part P0002 (grey: not inspected yet) to the QC station. | ![Operator console](docs/screenshots/02_operator_console_confirm.png)<br>**Operator:** what the model understood, waiting for Confirm or Reject. |
| ![Arm side view](docs/screenshots/03_arm_placing_part_on_conveyor.png)<br>**Arm:** the Nova 2 places the part on the belt (`place_conveyor_entry`, phase approach). | ![Conveyor](docs/screenshots/04_conveyor_part_under_camera.png)<br>**Conveyor:** the part waits under the SC3000 for its verdict (S2 lit, `WAIT_RESULT`). |
| ![Jobs](docs/screenshots/05_jobs_active.png)<br>**Jobs:** one job at its quality check, one completed. | ![KPIs](docs/screenshots/06_kpis.png)<br>**KPIs:** counted against the twin's ground truth. |
| ![Fault injection](docs/screenshots/08_fault_controls_estop_on.png)<br>**Fault injection:** the AMR e-stop is on. | ![Plant map during the e-stop](docs/screenshots/09_plant_map_estop.png)<br>**Plant:** the e-stopped AMR turns red. |
| ![Robots](docs/screenshots/10_robots_estop.png)<br>**Robots:** the AMR is not ready while its e-stop is active. | |

![Links panel](docs/screenshots/07_links.png)

**Links:** every link and how fresh it is; the emulated device interfaces are marked SIM.

![Event log](docs/screenshots/11_event_log.png)

**Event log:** scheduler, robot, plant and operator events, newest first.

## Check it end to end

```bash
docker compose run --rm smoke                                                   # 2 structured jobs
docker compose run --rm smoke python3 -m simulation.tools.smoke_test --prompt --jobs 1   # through the LLM
```
It passes only if every part went through QC and ended in the **right bin** by its true quality.

```bash
docker compose run --rm scenarios                                                  # all 7, ~15 min
docker compose run --rm scenarios python3 -m simulation.tools.scenarios --list
docker compose run --rm scenarios python3 -m simulation.tools.scenarios grasp_failure_retry amr_estop_recovery
```
Each scenario (`config/scenarios/*.json`) gives the fleet jobs, injects faults at defined moments (a time, or
the n-th scheduler event of a kind), and checks the twin's ground truth (**no misroute**, **no part in a good
bin without an OK verdict**: fail-closed QC) plus its own expectations on the run's KPIs; then it restores the
plant and waits for an idle, healthy fleet. Shipped: baseline, noise within tolerance, grasp failure + retry,
AMR e-stop (nothing restarts until the operator resets the robot), camera offline and belt jam (QC fails
closed), and a camera miss that only the twin can see. The agents' timeouts are wall-clock, so scenarios that
wait for one take as long as on the real cell.

Unit and integration tests: `pytest tests/` (the twin, its feedback port, noise, persistence, the recorder,
the report, the scenario checks, the GUI links; tests that need a broker use a local mosquitto or `TEST_MQTT_*`).

## Sim-to-real: noise, recording, KPIs

- **Noise** (`config/twin_layout.json` `"noise"`, all 0 = the ideal plant): AMR stop and heading error, AMR
  speed, arm time and belt speed jitter, a grasp failure probability, camera latency. Seeded
  (`TWIN_SEED`), so a run is reproducible. Change it at run time with
  `twin/control {"cmd": "noise", "knobs": {...}, "seed": 7}`. The shipped values are 0, not measurements.
- **Recording:** the `recorder` keeps every message (twin/state at 1 Hz) on the `recorder-data` volume for
  `RECORDER_KEEP_DAYS`, at most `RECORDER_MAX_MB`.
- **KPIs:** `docker compose exec recorder python3 -m simulation.tools.report /app/state/fleet.db`: jobs, success
  rate, throughput, step times per action (median, p90), accept latency, arrival error, QC verdict wait,
  retries, heartbeat gaps and dropouts, and (twin) misroutes.
- **Sim vs real:** record the real cell the same way (the recorder is read-only, so it is safe on the real
  broker in REAL mode), then `report sim.db --compare real.db` prints the gap per KPI and calibration hints
  for the twin's parameters. The hints are printed only, never applied: change `twin_layout.json` from
  measured values.
- **Twin restarts:** counters, bins, stock, AMR pose and battery, and arm joints survive a twin restart
  (`twin-state` volume). Parts in flight are counted as `lost_on_restart` and their job fails visibly.
  A fresh plant: `docker compose down`, then `docker volume rm fleet-twin_twin-state`
  (`down -v` also deletes the scheduler state, the recording **and the downloaded model**).

## Digital twin of the real plant (mirror mode)

The same GUI can mirror the **real** system live from the plant broker:
robot heartbeats (ONIX pose, battery, Dobot mode), scheduler jobs, the Opta's verdicts, LLM feedback.
It is read-only unless `GUI_ALLOW_CONTROL=1`.

```bash
cd simulation
docker compose -f docker-compose.mirror.yml --env-file ../.env up -d --build   # uses the fleet's normal .env
open http://<server>:8081
```

The twin's model of the cell lives in `config/`:

| File | What |
|---|---|
| `config/twin_layout.json` | belt geometry and timings, camera model, AMR speed and battery, arm timings, source, bins |
| `config/stations.json` | poses; `manufacturing_1`/`quality_station` are the real LM1/LM2, **`package_area`, `waste_area`, `rest_position` are placeholders** (marked `*` in the GUI) until they are taught on the robot |
| `config/agents/*.json` | the deployment agent configs, pointed at the twin (`${TWIN_HOST}`) |
| `config/robots_metadata.json`, `config/central_fleet.json` | the fleet that exists in the cell: robot_01 + qc_01 |

Update these from the real cell (taught poses, measured belt travel times, defect rate) and the twin
follows the plant.

## Deploy

The stack is deployment-shaped: one image (`fleet-twin`) for all Python parts, health checks on the
long-running services, `restart: unless-stopped`, rotated logs, host ports on 127.0.0.1 unless opened,
persistent volumes for the model, scheduler state, twin state, the recording and the central agent's
knowledge, an optional GUI login (`GUI_PASSWORD`, user `operator`), and no secrets in the repo.
On a server: clone, `cp simulation/.env.example simulation/.env`, set `GUI_PASSWORD`, `docker compose up -d --build`.
Put the GUI behind your reverse proxy/TLS if it is reachable beyond the plant network.
The real-plant deployment itself is unchanged (`launch.py server` / `robot`, see the main README).

## Orchestrator B: Central Reasoning Agent

```bash
# ../../central-reasoning-agent checked out next to this repo (or set CENTRAL_AGENT_DIR)
COMPOSE_PROFILES=central,llm ORCHESTRATOR=central docker compose up -d --build
```
It connects on port 1884, where the broker mounts its root topics under `sim/`, so it shares the twin with no
code change. **Known gaps found by the twin** (the central agent does not complete a job yet):
1. it treats the robot agent's interim `accepted` status as a failed step;
2. its plan has no load/unload steps for the conveyor QC (the part is never put on the belt), and its
   QC timeout (30 s) is shorter than the conveyor driver's (60 s + 8 s exit travel);
3. it dispatches to robots in `fleet.json` that send no heartbeat (worked around here with `config/central_fleet.json`).

## Files

```
simulation/
├── docker-compose.yml          the stack (profiles: planner | central, llm | mock-llm, test)
├── docker-compose.gpu.yml      NVIDIA GPU for Ollama
├── docker-compose.mirror.yml   GUI mirroring the real plant
├── Dockerfile                  one image for every Python service
├── .env.example
├── mosquitto/mosquitto.conf    1883 (sim), 1884 (mount point sim/), 9001 (WebSockets)
├── config/                     the twin's model of the cell
├── config/scenarios/*.json     fault and recovery scenarios
├── twin/world.py               plant model: parts with true quality, Opta state machine, camera, battery
├── twin/dobot.py               Dobot Nova 2 dashboard-port emulator (RunScript projects move parts)
├── twin/feedback.py            Dobot Nova 2 real-time feedback port 30004 (1440-byte packets, 8 ms)
├── twin/onix.py                the ONIX emulator (tools/onix_simulator.py) + arrival noise + client counts
├── twin/noise.py               seeded sim-to-real disturbances (default off)
├── twin/persist.py             what survives a twin restart
├── twin/engine.py              twin process: ONIX + Dobot + Opta emulators, twin/state, twin/control, twin/links
├── recorder/recorder.py        flight recorder: MQTT -> SQLite
├── gui/server.py               GUI backend (stdlib HTTP + SSE + MQTT), links panel
├── gui/static/                 GUI (plain HTML/JS/CSS, no build step)
└── tools/                      smoke_test.py, scenarios.py, report.py, healthcheck.py, mock_ollama.py
```

### MQTT topics added by the twin (all under `sim/`)
| Topic | Direction | Payload |
|---|---|---|
| `twin/state` | twin → GUI, 5 Hz | AMR, arm, conveyor, parts, bins, stats |
| `twin/events` | twin → GUI | what happened in the plant |
| `twin/info` | twin, retained | layout, stations, emulator ports, noise, state file |
| `twin/links` | twin → GUI, every 2 s | the emulated device interfaces and their clients |
| `twin/control` | GUI → twin | `{"cmd": "amr_estop", "on": true}`, `belt_jam`, `camera_force`, `speed`, `noise`, ... (see `engine.py`) |
