# Simulation & digital twin

One `docker compose up` brings up the **whole fleet on one machine**: every
agent of the cell, a **local Llama model**, a **digital twin** of the plant, and a
**web GUI** to drive and watch it. Use it to validate the end-to-end process
(LLM prompt → plan → robots → conveyor QC → right bin) before anything moves
on the real robots, to rehearse faults, and to demo the system.

![GUI](docs/gui.png)

## What runs

| Service | What it is | Code |
|---|---|---|
| `broker` | Mosquitto (stands in for the plant's EMQX) | `mosquitto/mosquitto.conf` |
| `ollama` + `ollama-pull` | Local Llama (`llama3:8b` by default), pulled on first start | profile `llm` |
| `twin` | **Digital twin** of the cell: emulated ONIX AMR, Dobot Nova 2, Opta conveyor and SC3000 camera, each on its **real interface** | `twin/` |
| `agent-amr` | `robot_agent.py` + **`onix` driver** → twin's ONIX API (HTTP 3000, WS 4000/7000) | real agent |
| `agent-arm` | `robot_agent.py` + **`dobot` driver** → twin's dashboard port 29999 | real agent |
| `agent-qc` | `robot_agent.py` + **`conveyor_inspection` driver** ← twin's Opta verdicts on MQTT | real agent |
| `scheduler` | `scheduler_service.py` (the planner) | profile `planner` |
| `reasoning` | `reasoning_agent.py`: natural language → local Llama → validated job | profile `planner` |
| `central` | Central Reasoning Agent (RL + LLM), **instead of** scheduler + reasoning | profile `central` |
| `gui` | Web GUI on <http://localhost:8080> | `gui/` |
| `mock-llm` | Rule-based stand-in for Ollama, for offline/CI machines (not a model) | profile `mock-llm` |
| `smoke` | End-to-end check: `docker compose run --rm smoke` | profile `test` |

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
`running` status; reasoning: the LLM answers), so `--wait` fails and names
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
  keep the volumes as they are (named volumes: the state files are not safe on a Windows bind mount).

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

## Check it end to end

```bash
docker compose run --rm smoke                                                   # 2 structured jobs
docker compose run --rm smoke python3 -m simulation.tools.smoke_test --prompt --jobs 1   # through the LLM
```
It passes only if every part went through QC and ended in the **right bin** by its true quality.
`pytest tests/test_twin.py` tests the twin itself (no broker needed).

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
persistent volumes for the model, scheduler state and the central agent's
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
├── twin/world.py               plant model: parts with true quality, Opta state machine, camera, battery
├── twin/dobot.py               Dobot Nova 2 dashboard-port emulator (RunScript projects move parts)
├── twin/engine.py              twin process: ONIX + Dobot + Opta emulators, twin/state, twin/control
├── gui/server.py               GUI backend (stdlib HTTP + SSE + MQTT)
├── gui/static/                 GUI (plain HTML/JS/CSS, no build step)
└── tools/smoke_test.py, tools/mock_ollama.py
```

### MQTT topics added by the twin (all under `sim/`)
| Topic | Direction | Payload |
|---|---|---|
| `twin/state` | twin → GUI, 5 Hz | AMR, arm, conveyor, parts, bins, stats |
| `twin/events` | twin → GUI | what happened in the plant |
| `twin/info` | twin, retained | layout + stations |
| `twin/control` | GUI → twin | `{"cmd": "amr_estop", "on": true}`, `belt_jam`, `camera_force`, `speed`, ... (see `engine.py`) |
