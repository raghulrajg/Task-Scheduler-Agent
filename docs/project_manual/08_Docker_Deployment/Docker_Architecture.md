# 8.1 Docker architecture

Docker is used for the **simulation and digital twin only**. The real plant runs the same Python programs natively, started by `launch.py` or systemd ([Ubuntu deployment](Ubuntu_Deployment.md)). The Docker files live in `Task-Scheduler-Agent/simulation/`:

- `docker-compose.yml`: the twin stack, 15 services, project `fleet-twin`.
- `docker-compose.gpu.yml`: GPU overlay for Ollama.
- `docker-compose.mirror.yml`: one GUI connected read-only to the real broker, project `fleet-mirror`.
- `Dockerfile`: one image for every Python part of the fleet.

Everything on this page was read from these files at commit `367b762`. The service list was resolved with `docker compose … config` (`VERIFIED`, 2026-12-21). The stack ran healthy on Ubuntu on 2026-12-18 ([Docker commands](../07_Command_Reference/Docker_Commands.md)).

## 1. One image for the fleet

[`simulation/Dockerfile`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/Dockerfile) builds `fleet-twin:${FLEET_TAG:-latest}` from the **repository root** (build context `..`):

| Step | Line | What it does |
|---|---|---|
| Base | [L3](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/Dockerfile#L3) | `python:3.12-slim` |
| Environment | [L5](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/Dockerfile#L5) | `PYTHONUNBUFFERED=1` (logs appear at once), `PYTHONDONTWRITEBYTECODE=1`, `PYTHONPATH=/app` |
| Dependencies | [L8–13](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/Dockerfile#L8-L13) | `pip install -r requirements.txt "websockets>=13"`. An optional build secret `extra_ca` supplies a proxy's CA bundle to pip; it is mounted only for that step and not stored in the image. |
| Code | [L15](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/Dockerfile#L15) | `COPY . .`. The repository's [`.dockerignore`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/.dockerignore) keeps `.git`, `.env`, `.env.*` (except `.env.example`), `state/`, caches and virtual environments **out of the image**. |
| User | [L16–18](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/Dockerfile#L16-L18) | non-root user `fleet` (uid 10001); `/app/state` is writable by it |
| Default command | [L21](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/Dockerfile#L21) | `python3 launch.py --help`; every service overrides it |

Consequence: **configuration files are baked into the image** (`simulation/config/…`, `site.json`, `stations.json`). After editing them, rebuild (`docker compose up -d --build`) or the containers keep the old copy ([Simulation configuration](../05_Simulation_Manual/Simulation_Configuration.md)).

The CRA service (`central`) is built from **another repository** with an inline Dockerfile ([compose L194–202](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/docker-compose.yml#L194-L202)): `python:3.12-slim`, `pip install paho-mqtt python-dotenv`, `CMD python3 -m central_agent.service`. The context is `${CENTRAL_AGENT_DIR:-../../central-reasoning-agent}`.

## 2. Services

Resolved from [`docker-compose.yml`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/docker-compose.yml). "Fleet" means the shared anchor `x-fleet` ([L25–54](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/docker-compose.yml#L25-L54)): image `fleet-twin`, `restart: unless-stopped`, rotated logs, `RUN_MODE: test`, broker `broker:1883`, `LOG_LEVEL`, the Ollama settings and the twin's host name.

| Service | Profile | Image | Command | Health check (interval, retries) | Waits for | Volume → path | Host port |
|---|---|---|---|---|---|---|---|
| `broker` | — | `eclipse-mosquitto:2.0.20` | image default | `mosquitto_sub -t '$SYS/broker/version' -C 1 -W 3` (5 s, 10) | — | `mosquitto.conf` (read-only bind) | `127.0.0.1:1883`, `127.0.0.1:9001` |
| `ollama` | `llm` | `ollama/ollama:0.12.6` | image default | `ollama list` (10 s, 30) | — | `ollama` → `/root/.ollama` | `127.0.0.1:11434` |
| `ollama-pull` | `llm` | `ollama/ollama:0.12.6` | `ollama pull $OLLAMA_MODEL && ollama pull $CENTRAL_OLLAMA_MODEL` (one-shot, `restart: "no"`) | — | `ollama` healthy | — | — |
| `mock-llm` | `mock-llm` | fleet | `python3 -m simulation.tools.mock_ollama --model …` | `healthcheck http …/api/tags` (10 s, 6) | `broker` healthy | — | — |
| `twin` | — | fleet | `python3 -m simulation.twin.engine --speed $TWIN_SPEED` | TCP connect to 29999 (5 s, 10) | `broker` healthy | `twin-state` → `/app/state` | none; exposes 3000, 4000, 7000, 29999, 30004 to the network |
| `agent-amr` | — | fleet | `python3 robot_agent.py --config simulation/config/agents/robot_01_amr.json` | `healthcheck agent robot_01/amr` (15 s, 3, start 30 s) | `broker`, `twin` healthy | — | — |
| `agent-arm` | — | fleet | `… robot_01_arm.json` | `healthcheck agent robot_01/arm` | `broker`, `twin` healthy | — | — |
| `agent-qc` | — | fleet | `… qc_01_conveyor.json` | `healthcheck agent qc_01/scanner` | `broker`, `twin` healthy | — | — |
| `scheduler` | `planner` | fleet | `python3 scheduler_service.py` | `healthcheck scheduler` (15 s, 3, start 20 s) | `broker` healthy | `scheduler-state` → `/app/state` | — |
| `reasoning` | `planner` | fleet | `python3 reasoning_agent.py` | `healthcheck llm` (15 s, 3, start 20 s) | `broker` healthy | — | — |
| `central` | `central` | `central-reasoning-agent` (built from the CRA checkout) | image `CMD` | **none** | `broker` healthy | `central-knowledge` → `/data`; `config/central_fleet.json` (read-only) | — (uses broker port 1884 inside the network) |
| `gui` | — | fleet | `python3 -m simulation.gui.server --port 8080` | HTTP GET `/api/health` (10 s, 10) | `broker` healthy | — | `127.0.0.1:8080` |
| `recorder` | — | fleet | `python3 -m simulation.recorder.recorder --db /app/state/fleet.db` | `healthcheck sqlite /app/state/fleet.db` (15 s, 3, start 20 s) | `broker` healthy | `recorder-data` → `/app/state` | — |
| `smoke` | `test` | fleet | `python3 -m simulation.tools.smoke_test --jobs ${SMOKE_JOBS:-2}` (one-shot) | — | `broker` healthy | — | — |
| `scenarios` | `test` | fleet | `python3 -m simulation.tools.scenarios` (one-shot) | — | `broker` healthy | — | — |

Container names are `fleet-twin-<service>-1`. Inside the network, services reach each other by service name (`broker`, `twin`, `ollama` …). The twin's device ports are not published to the host:

- 3000: ONIX HTTP
- 4000, 7000: ONIX WebSocket
- 29999: Dobot dashboard
- 30004: Dobot real-time feedback

```mermaid
flowchart LR
    classDef impl fill:#e6f4ea,stroke:#1e7b34,color:#0b3d1a
    classDef partial fill:#fff4e0,stroke:#b26a00,color:#4a2c00
    classDef sim fill:#f1e8fb,stroke:#6b3fa0,color:#2e1452
    classDef store fill:#fffbe6,stroke:#8a7a00,color:#3d3600
    broker(("broker<br/>healthy = $SYS answers")):::impl
    ollama["ollama · llm<br/>healthy = ollama list"]:::impl
    pull["ollama-pull · llm<br/>one-shot"]:::impl
    twin["twin<br/>healthy = TCP 29999"]:::sim
    amr["agent-amr"]:::impl
    arm["agent-arm"]:::impl
    qc["agent-qc"]:::impl
    sched["scheduler · planner"]:::impl
    reas["reasoning · planner"]:::impl
    mock["mock-llm · mock-llm"]:::impl
    cen["central · central<br/>no health check"]:::partial
    gui["gui"]:::impl
    rec["recorder"]:::store
    tests["smoke / scenarios · test<br/>one-shot"]:::impl
    ollama -->|service_healthy| pull
    broker -->|service_healthy| twin
    twin -->|service_healthy| amr & arm & qc
    broker -->|service_healthy| sched & reas & mock & cen & gui & rec & tests
```

*Figure: Start-up order enforced by `depends_on` conditions. An arrow means "starts only after the source is healthy". `docker compose up --wait` returns once every started service with a health check is healthy.*

## 3. Profiles

A service without a profile always starts. `COMPOSE_PROFILES` in `simulation/.env` adds the others ([Simulation configuration](../05_Simulation_Manual/Simulation_Configuration.md)).

| Profile | Adds | Use |
|---|---|---|
| `planner` | `scheduler`, `reasoning` | orchestrator A (the default; `.env.example` sets `planner,llm`) |
| `central` | `central` | orchestrator B; does not complete a job yet. Use `planner` **or** `central`, not both. |
| `llm` | `ollama`, `ollama-pull` | real Llama model in a container (about 4.7 GB download) |
| `mock-llm` | `mock-llm` | rule-based stand-in; set `LLM_HOST=mock-llm` |
| `test` | `smoke`, `scenarios` | run with `docker compose run --rm …` |

Without a `.env`, `docker compose config --services` lists only the seven profile-less services (`VERIFIED`).

## 4. Volumes (what survives `down`)

| Volume | Used by | Holds | Deleted by |
|---|---|---|---|
| `scheduler-state` | `scheduler` | the task queue and robot registry (`SCHEDULER_STATE_PATH`) | `docker compose down -v`, or `docker volume rm fleet-twin_scheduler-state` |
| `twin-state` | `twin` | counters, bins, stock, AMR pose and battery, arm joints (`TWIN_STATE_PATH`, saved every `TWIN_STATE_SAVE_S`) | `down -v`, or `docker volume rm fleet-twin_twin-state` ("fresh plant") |
| `recorder-data` | `recorder` | `fleet.db`, every message for `RECORDER_KEEP_DAYS`, at most `RECORDER_MAX_MB` | `down -v` |
| `ollama` | `ollama` | the downloaded models | `down -v` (forces a new download) |
| `central-knowledge` | `central` | the CRA's `knowledge.db` | `down -v` |

Named volumes are used on purpose: SQLite and the state files are not safe on a Windows bind mount (simulation README L59–60).

## 5. Network and broker listeners

All services share one bridge network, `fleet-twin_default`. The broker has three listeners ([`mosquitto.conf`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/mosquitto/mosquitto.conf)), all anonymous, with persistence off:

| Port | Published to the host | Purpose |
|---|---|---|
| 1883 | `127.0.0.1:${MQTT_PORT:-1883}` | the fleet in TEST mode; every topic under `sim/` |
| 1884 | no | `mount_point sim/`: a program that uses root topics (the CRA) lands in the twin's namespace without a code change |
| 9001 | `127.0.0.1:${MQTT_WS_PORT:-9001}` | MQTT over WebSockets (browser tools) |

Every fleet container runs with `RUN_MODE: test` ([compose L37](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/docker-compose.yml#L37)): client IDs end in `-test` and topics carry `sim/`. **The twin stack therefore cannot command the real robots, even if pointed at the real broker** (compose header L7–8).

## 6. Logging

The anchor `x-logging` ([L19–23](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/docker-compose.yml#L19-L23)) applies Docker's `json-file` driver with rotation:

- `max-size: ${LOG_MAX_SIZE:-10m}`
- `max-file: ${LOG_MAX_FILE:-5}`

At most about 50 MB of logs are kept per container with the defaults. Read them with `docker compose logs`.

## 7. Security settings

| Setting | Where | Effect |
|---|---|---|
| Host ports on 127.0.0.1 | [compose L71–73, L88, L235–236](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/docker-compose.yml#L71-L73) | Broker, Ollama and GUI are reachable only from the same machine, unless `BROKER_BIND`, `OLLAMA_BIND` or `GUI_BIND` is set to `0.0.0.0`. KB decision D23. |
| Anonymous broker | `mosquitto.conf` | Acceptable only while bound to 127.0.0.1. Opening it to the network lets anyone publish on `sim/twin/control`. |
| GUI password | `GUI_PASSWORD` (empty by default; user `operator`, HTTP Basic) | Set it before `GUI_BIND=0.0.0.0`. `/api/health` is always open ([server L306](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L306)). |
| Non-root containers | Dockerfile L16–18 | The fleet image runs as uid 10001. |
| No secrets in the image | `.dockerignore` | `.env` files are not copied. The CA bundle is a build secret, not a layer. |

**Finding (mirror file).** In [`docker-compose.mirror.yml` L33–34](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/docker-compose.mirror.yml#L33-L34) the GUI port is published as `"${GUI_MIRROR_PORT:-8081}:8080"`, with **no bind address**. Docker then listens on all interfaces, unlike the twin stack's 127.0.0.1 default. The mirror is read-only unless `GUI_ALLOW_CONTROL=1`, but it shows live plant data, and `GUI_PASSWORD` is empty by default. Set `GUI_PASSWORD` before starting the mirror on a shared network. This manual does not change the file; the point is listed in [Unresolved questions](../13_Appendices/Unresolved_Questions.md).

## 8. Variants

| Variant | File | What changes |
|---|---|---|
| GPU | [`docker-compose.gpu.yml`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/docker-compose.gpu.yml) | Reserves all NVIDIA GPUs for `ollama`. Needs the NVIDIA Container Toolkit; `FROM-DOCS`, not run here. |
| Mirror | [`docker-compose.mirror.yml`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/docker-compose.mirror.yml) | One service, `gui-mirror`, with `GUI_MODE: mirror`, `RUN_MODE: real` and the plant broker from `../.env` (`MQTT_BROKER_HOST` is required). It has no health check, volume or log rotation. `FROM-DOCS`, `NEEDS-HW`. |
| Host Ollama | `.env`: `LLM_HOST=host.docker.internal`, no `llm` profile | The fleet containers reach the host through `extra_hosts: host.docker.internal:host-gateway` ([compose L34](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/docker-compose.yml#L34)). |

## 9. Start-up and shut-down sequence

1. `docker compose up -d --wait` creates the network and volumes, then starts `broker` (and `ollama` with profile `llm`).
2. When the broker is healthy, `twin`, `scheduler`, `reasoning`, `gui`, `recorder` and `mock-llm` or `central` start. `ollama-pull` waits for a healthy `ollama`.
3. When the twin is healthy (its Dobot dashboard port accepts connections), the three robot agents start and publish retained heartbeats. Their health checks pass once a fresh heartbeat says `online`.
4. `--wait` returns when every started service with a health check is healthy. It returned after 29–30 s with `planner,mock-llm` on 2026-12-18.
5. `docker compose down` stops the containers (SIGTERM, then SIGKILL after Docker's default 10 s) and removes them and the network. Volumes stay.
   - The twin saves its state every `TWIN_STATE_SAVE_S` and once more when it receives SIGTERM ([engine L251, L276–278](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/twin/engine.py#L251-L278)).
   - The scheduler keeps its queue on its volume.
   - The recorder closes the database ([recorder L158–163, L268–287](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/recorder/recorder.py#L268-L287)).
