# Docker simulation deployment

The whole cell (robots, conveyor, camera, scheduler, reasoning, GUI) runs as a Docker Compose stack on one computer, with no hardware. It lives in Task-Scheduler-Agent's `simulation/` folder; this page covers running it and what keeps it reliable. The stack, its health checks and its broker configuration predate this work and were not redesigned; the CI work added the Simulation workflow that runs it on every relevant change, the MQTT measurements, and the GUI's MQTT panel.

## 1. Architecture

```mermaid
flowchart TB
    subgraph host["Docker host (Ubuntu, or Windows with Docker Desktop and WSL 2)"]
        subgraph net["compose network fleet-twin_default"]
            BR["broker<br/>eclipse-mosquitto 2.0.20<br/>1883 anonymous, 1884 mount_point sim/, 9001 WebSockets<br/>health: reads $SYS/broker/version"]
            TW["twin<br/>emulates ONIX AMR (HTTP 3000, WS 4000/7000),<br/>Dobot Nova 2 (TCP 29999, 30004),<br/>Opta conveyor + camera (MQTT)<br/>health: Dobot port answers"]
            AA["agent-amr<br/>robot_01/amr"]
            AR["agent-arm<br/>robot_01/arm"]
            AQ["agent-qc<br/>qc_01/scanner"]
            SC["scheduler<br/>(profile planner)"]
            RE["reasoning<br/>(profile planner)"]
            LLM["mock-llm (profile mock-llm)<br/>or ollama (profile llm)"]
            CE["central<br/>(profile central,<br/>built from the CRA checkout)"]
            GUI["gui :8080<br/>dashboard + MQTT panel"]
            RC["recorder<br/>SQLite fleet.db"]
            T1["smoke / scenarios<br/>(profile test, run on demand)"]
        end
        V1[("twin-state")]
        V2[("scheduler-state")]
        V3[("recorder-data")]
        V4[("ollama, central-knowledge")]
    end
    AA & AR & AQ -- "device protocols<br/>(HTTP, WebSocket, TCP)" --> TW
    TW & AA & AR & AQ & SC & RE & GUI & RC & T1 -- "MQTT 1883, topics under sim/" --> BR
    CE -- "MQTT 1884 (mount_point adds sim/)" --> BR
    RE -- "HTTP 11434" --> LLM
    TW --- V1
    SC --- V2
    RC --- V3
    CE --- V4
    USER["Browser"] -- "127.0.0.1:8080" --> GUI
    TOOL["Host tools<br/>(mqtt_bench, mosquitto_sub)"] -- "127.0.0.1:1883" --> BR
```

Every fleet service uses the same image, `fleet-twin:${FLEET_TAG:-latest}`, built from `simulation/Dockerfile` (`python:3.12-slim`, non-root user, `.env` files excluded by `.dockerignore`). The `central` service is built from the Central Reasoning Agent's own checkout (`CENTRAL_AGENT_DIR`, default `../../central-reasoning-agent`).

## 2. Services

| Service | Profile | Health check | Starts after |
|---|---|---|---|
| broker | always | `mosquitto_sub` reads `$SYS/broker/version` | – |
| twin | always | the emulated Dobot dashboard port 29999 answers | broker healthy |
| agent-amr, agent-arm, agent-qc | always | `simulation.tools.healthcheck agent <robot>/<subsystem>`: a fresh retained heartbeat with `online: true` | broker and twin healthy |
| scheduler | `planner` | `healthcheck scheduler`: the retained `scheduler/status` says `running` and is fresh | broker healthy |
| reasoning | `planner` | `healthcheck llm`: its language model answers | broker healthy |
| mock-llm | `mock-llm` | answers on 11434 | – |
| ollama, ollama-pull | `llm` | `ollama list` | – |
| central | `central` | none | broker healthy |
| gui | always | `GET /api/health` | broker healthy |
| recorder | always | its health command | broker healthy |
| smoke, scenarios | `test` | – (run with `docker compose run --rm`) | – |

Restart policy: `unless-stopped` for the long-running services. Health checks are the program's real state over MQTT, not just "the process exists": an agent whose broker connection is gone stops being healthy.

**When the broker is not there.** Compose starts clients only after the broker is healthy. If the broker goes away later (crash, restart), every TSA client reconnects by itself (paho, back-off 1–30 s); measured on this stack, `docker compose restart broker` was followed by a reconnect 0.65 s later, and jobs completed afterwards ([integration testing § 4](MULTI_AGENT_INTEGRATION_TESTING.md#4-docker-twin-results)). The Central Reasoning Agent exits if the broker is down at its start and is restarted by Docker.

**Persistence.** The broker runs with `persistence false` (its config is unchanged), so retained messages are rebuilt by the publishers within 5 s of a restart. The twin (`TWIN_STATE_PATH`), the scheduler and the recorder keep their state in named volumes.

**Shutdown.** `docker compose down` (or `stop`) sends SIGTERM: the scheduler publishes a final retained `scheduler: "stopped"`, each robot agent cancels its running subtask and publishes `{online: false, detail: "agent stopped"}`. The reasoning agent has no SIGTERM handler (gap G12) and is stopped by Docker after the 10 s grace period.

## 3. Configuration

All settings are environment variables, read from the shell or from `simulation/.env` (not committed). Nothing in the compose file is a secret: the twin broker is anonymous and bound to localhost.

| Variable | Default | Meaning |
|---|---|---|
| `COMPOSE_PROFILES` | none | `planner` (scheduler + reasoning agent), `mock-llm` or `llm`, `central`, `test` |
| `LLM_HOST` | `ollama` | `mock-llm` for the rule-based stand-in, `host.docker.internal` for an Ollama on the host |
| `OLLAMA_MODEL`, `CENTRAL_OLLAMA_MODEL` | `llama3:8b` | models |
| `REQUIRE_CONFIRMATION` | from the agent's config | `0`: instructions go out without operator confirmation |
| `ORCHESTRATOR` | `planner` | `central`: the Central Reasoning Agent dispatches tasks |
| `CENTRAL_LLM_BACKEND` | `ollama` | `none`: the CRA's rule-based goal parser |
| `CENTRAL_AGENT_DIR` | `../../central-reasoning-agent` | where the CRA checkout is |
| `FLEET_TAG` | `latest` | image tag |
| `BROKER_BIND`, `MQTT_PORT`, `MQTT_WS_PORT` | `127.0.0.1`, `1883`, `9001` | where the broker is published on the host |
| `GUI_BIND`, `GUI_PORT`, `GUI_PASSWORD` | `127.0.0.1`, `8080`, none | where the GUI is published; set a password before binding to another address |
| `TWIN_SPEED` | `1` | the plant runs this many times faster |
| `SMOKE_JOBS` | `2` | jobs per smoke run |

## 4. Running it on Ubuntu

Docker Engine with the Compose v2 plugin (`docker compose up --wait --wait-timeout` must be supported; verified here with Docker Compose v5.7.1).

```bash
git clone https://github.com/raghulrajg/Task-Scheduler-Agent.git
```

```bash
cd Task-Scheduler-Agent/simulation
```

```bash
COMPOSE_PROFILES=planner,mock-llm LLM_HOST=mock-llm REQUIRE_CONFIRMATION=0 docker compose up -d --build --wait --wait-timeout 300
```

Open `http://127.0.0.1:8080`. Run the jobs end to end, then measure the MQTT layer (from the repository root, with `pip install -r requirements.txt`):

```bash
COMPOSE_PROFILES=planner,mock-llm LLM_HOST=mock-llm REQUIRE_CONFIRMATION=0 docker compose run --rm smoke
```

```bash
cd .. && python3 -m simulation.tools.mqtt_bench --host 127.0.0.1 --port 1883 --observe 20 --expect-agents 3 --report mqtt_bench.json
```

Stop it (add `-v` only to delete the twin's, scheduler's and recorder's saved state):

```bash
cd simulation && COMPOSE_PROFILES=planner,mock-llm docker compose down
```

Behind a TLS-inspecting proxy, build the image once with the proxy's CA as a build secret (the README's method), then start without `--build`:

```bash
docker build --secret id=extra_ca,src=/path/to/ca.crt -f simulation/Dockerfile -t fleet-twin:latest ..
```

## 5. Running it on Windows

Docker Desktop with the WSL 2 back end (Linux containers). The same compose file works unchanged; only the shell syntax for variables differs. In PowerShell:

```powershell
git clone https://github.com/raghulrajg/Task-Scheduler-Agent.git
cd Task-Scheduler-Agent\simulation
$env:COMPOSE_PROFILES = "planner,mock-llm"; $env:LLM_HOST = "mock-llm"; $env:REQUIRE_CONFIRMATION = "0"
docker compose up -d --build --wait --wait-timeout 300
docker compose run --rm smoke
docker compose down
```

Or put the three variables in `simulation\.env` (one `NAME=value` per line) and run the same `docker compose` commands from `cmd.exe`. The repository's `.gitattributes` keeps line endings LF for everything that goes into the Linux containers, whatever `core.autocrlf` is set to.

**Not verified here:** this session had no Windows machine, and GitHub's Windows runners cannot run Linux containers. The Windows steps above follow Docker's documented behaviour and the project manual's Windows deployment page; they have not been run for this report. What was verified on Windows is limited to what CI's Windows job will show after a push: TSA's unit tests on `windows-latest` (no broker, no Docker).

## 6. In CI

The **Simulation** workflow in Task-Scheduler-Agent runs exactly these steps on `ubuntu-latest` ([GitHub Actions architecture](GITHUB_ACTIONS_ARCHITECTURE.md)): build, `up --wait`, smoke test, MQTT bench with a broker restart, `up --wait` again, smoke test again, the fault scenarios on the weekly run or on request, KPIs from the recorder, logs, and `down -v`. The images are tagged `fleet-twin:ci-<run id>` and never pushed.
