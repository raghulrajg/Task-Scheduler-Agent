# AG13 — Simulation and mirror web GUI (`simulation/gui`)

| Item | Value |
|---|---|
| Kind | Operator web interface: live plant view, robots, jobs, KPIs, links, event log, operator console (natural language → reasoning agent, or a structured job), and fault injection in the twin. |
| Repository · files | Task-Scheduler-Agent @ `367b762`: [`server.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py) (454 lines, standard-library HTTP server + paho + Server-Sent Events), [`static/app.js`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js) (525), [`static/index.html`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/index.html) (149), [`static/style.css`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/style.css) (128) |
| Modes | `GUI_MODE=twin` (default, `RUN_MODE=test`): the simulated plant, fault injection allowed. `GUI_MODE=mirror` (`RUN_MODE=real`): mirrors the real plant from heartbeats, scheduler status and Opta verdicts; **read-only unless `GUI_ALLOW_CONTROL=1`** ([server L8–13](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L8-L13), [L63](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L63)) |
| Runs as | Docker service `gui` on `http://127.0.0.1:8080` (bind address `${GUI_BIND:-127.0.0.1}`), or `RUN_MODE=test python3 -m simulation.gui.server --port 8080` |
| Status | Twin mode: `IMPLEMENTED` `TESTED-SIM` (Playwright GUI checks 15/15 on 2026-12-18, with a check script that is not in the repository; screenshots of 2026-12-19 in the [GUI operation manual](../../09_Graphical_Manual/GUI_Operation_Manual.md)). Mirror mode: `IMPLEMENTED`, `NEEDS-HW-VALIDATION` (never connected to the real broker). |

## A. Overview

```mermaid
flowchart LR
    classDef impl fill:#e6f4ea,stroke:#1e7b34,color:#0b3d1a
    classDef ext fill:#e3eefc,stroke:#1c4fa0,color:#0d2a5c
    B["Browser<br/>index.html + app.js"]:::impl -->|"GET /api/config · /api/health"| S["server.py<br/>ThreadingHTTPServer"]:::impl
    S -->|"SSE /events"| B
    B -->|"POST /api/prompt · /api/confirm · /api/job · /api/command · /api/twin"| S
    S <-->|"MQTT (HUB)"| BR["broker"]:::ext
    BR --- RA["reasoning agent / scheduler / CRA"]:::ext
    BR --- TW["twin (twin/state, twin/events, twin/links, twin/control)"]:::ext
    BR --- AG["robot agents (heartbeats)"]:::ext
```

*Figure: GUI request flow. The browser never talks MQTT; the server relays.*

**Authentication.** If `GUI_PASSWORD` is set, every request except `/api/health` needs HTTP Basic authentication with `GUI_USERNAME` (default `operator`), compared in constant time ([`_authorized` L305–320](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L305-L320)). The password value lives only in the environment.

## B. Source mapping (endpoints and buttons)

| Endpoint (server.py) | Effect | Called from (app.js) |
|---|---|---|
| `GET /api/health` ([L344–345](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L344-L345)) | 200 if the MQTT hub is connected, else 503 | compose healthcheck |
| `GET /api/config` ([L346](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L346)) | mode, topic prefix, control flag, locations, orchestrator | [L505](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L505) |
| `GET /events` ([L348](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L348)) | Server-Sent Events stream of MQTT traffic | [L518](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L518) |
| `POST /api/prompt` ([L400–406](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L400-L406)) | publishes `{"prompt", "request_id"}` on `hmi/user_prompt` (1–2,000 characters) | **Send to LLM** [L473–476](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L473-L476) |
| `POST /api/confirm` ([L407–412](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L407-L412)) | publishes `{"request_id", "confirm"}` on `hmi/confirm` | **Confirm** / **Reject** [L387–388](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L387-L388) via `answer` [L364–366](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L364-L366) |
| `POST /api/job` ([L413–419](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L413-L419)) | publishes a validated instruction on `scheduler/instructions` (all five keys required) | **Submit job** [L487–490](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L487-L490) |
| `POST /api/command` ([L420–424](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L420-L424)) | publishes on `scheduler/commands`; only `cancel_task`, `reset_robot`, `set_maintenance`, `status` ([L66](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L66)) | **Reset** [L310](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L310), **Maintenance** [L312](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L312), **Cancel** [L335](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L335) |
| `POST /api/twin` ([L425–429](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L425-L429)) | publishes on `twin/control`; 403 in mirror mode | fault buttons `data-twin`/`data-toggle` [L467–468](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L467-L468), sliders [L469](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L469) |

Without control permission every POST returns 403 with the hint "set GUI_ALLOW_CONTROL=1" ([L397–399](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L397-L399)). Rendering functions: `renderPlant` [L138](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L138), `renderStation` [L210](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L210), `renderArmSide` [L240](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L240), `renderRobots` [L275](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L275), `renderJobs` [L323](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L323), `renderKpis` [L343](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L343), `renderFeedback` [L372](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L372), `renderLinks` [L396](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L396).

<!-- BEGIN GENERATED: functions TSA:simulation/gui/server.py,TSA:simulation/gui/static/app.js -->
#### `simulation/gui/server.py`

454 lines · 2 classes, 16 methods, 9 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py) · agents: [AG13](AG13_Simulation_GUI.md) · status: Implemented · tested in simulation

> Web GUI for the fleet: a live plant view (digital twin), the robots, the jobs, the event log, an operator console for natural-language jobs (through the reasoning agent and the local Llama model), and fault injection.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `_load` | [73–78](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L73-L78) | `(path: str, default=None)` |  |  |  |  |
| **class `Hub`** | [81–159](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L81-L159) |  |  | MQTT -&gt; browsers. |  |  |
| `Hub.__init__` | [85–106](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L85-L106) | `()` |  |  | `mqtt_common.py:make_client`, `mqtt_common.py:guarded` |  |
| `Hub.start` | [108–109](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L108-L109) | `()` |  |  | `mqtt_common.py:start` |  |
| `Hub._on_connect` | [111–115](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L111-L115) | `(c, u, flags, rc, props)` |  |  | `mqtt_common.py:connected_ok`, `Hub.broadcast` | `subscribe self.subs` |
| `Hub._on_disconnect` | [117–119](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L117-L119) | `(c, u, flags, rc, props)` |  |  | `Hub.broadcast` |  |
| `Hub._on_message` | [121–134](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L121-L134) | `(c, u, msg)` |  |  | `Hub.broadcast` |  |
| `Hub.broadcast` | [136–143](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L136-L143) | `(item)` |  |  |  |  |
| `Hub.subscribe` | [145–151](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L145-L151) | `()` | `queue.Queue` |  |  |  |
| `Hub.unsubscribe` | [153–156](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L153-L156) | `(q)` |  |  |  |  |
| `Hub.publish` | [158–159](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L158-L159) | `(base_topic: str, payload: Dict[str, Any])` |  |  | `config.py:topic` | `publish config.topic(base_topic)` |
| `_age` | [166–175](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L166-L175) | `(item: Optional[Dict[str, Any]], now: float)` | `Optional[float]` | How old the information is: the sender's own ts if it sent one, else when it arrived here; None for a retained replay without ts (its age is unknown). |  |  |
| `build_links` | [178–226](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L178-L226) | `(latest: Dict[str, Any], connected: bool, broker: str, llm: Dict[str, Any], now: float,...)` | `List[Dict[str, Any]]` |  | `_age`, `_device_state` |  |
| `_site_stale_s` | [229–231](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L229-L231) | `()` | `float` |  | `_load` |  |
| `_device_state` | [234–240](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L234-L240) | `(ln: Dict[str, Any], stale_s: float)` | `str` | ok = someone is connected or used the interface within stale_s (the ONIX driver opens a WebSocket per request, so 0 clients between requests is normal); idle = nobody uses it. |  |  |
| `probe_llm` | [246–259](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L246-L259) | `(timeout: float=3.0)` | `None` |  |  |  |
| `links_loop` | [262–277](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L262-L277) | `(stop: threading.Event)` | `None` |  | `_site_stale_s`, `probe_llm`, `build_links` |  |
| `gui_config` | [280–295](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L280-L295) | `()` | `Dict[str, Any]` |  | `_load`, `config.py:describe_mode` |  |
| **class `Handler`** | [298–430](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L298-L430) | bases: BaseHTTPRequestHandler |  |  |  |  |
| `Handler.log_message` | [301–302](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L301-L302) | `(fmt, *args)` |  |  |  |  |
| `Handler._authorized` | [305–319](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L305-L319) | `()` | `bool` |  |  |  |
| `Handler._json` | [321–328](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L321-L328) | `(code: int, body: Any)` |  |  |  |  |
| `Handler._body` | [330–337](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L330-L337) | `()` | `Dict[str, Any]` |  |  |  |
| `Handler.do_GET` | [340–365](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L340-L365) | `()` |  |  | `Handler._authorized`, `Handler._json`, `gui_config`, `Handler._sse` |  |
| `Handler._sse` | [367–386](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L367-L386) | `()` |  |  |  | `subscribe ?`<br>`unsubscribe q` |
| `Handler.do_POST` | [389–430](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L389-L430) | `()` |  |  | `Handler._authorized`, `Handler._body`, `Handler._json` | `publish 'twin/control'`<br>`publish config.COMMAND_TOPIC`<br>`publish config.HMI_CONFIRM_TOPIC`<br>`publish config.HMI_PROMPT_TOPIC` |
| `main` | [433–450](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L433-L450) | `()` |  |  | `config.py:describe_mode`, `mqtt_common.py:start` |  |

#### `simulation/gui/static/app.js`

525 lines · 0 classes, 0 methods, 38 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js) · agents: [AG13](AG13_Simulation_GUI.md) · status: Implemented · tested in simulation

> Fleet Digital Twin GUI. Plain JS, no build step. Data: Server-Sent Events from /events (every MQTT message the GUI server subscribes to, topic without the run-mode prefix). Actions: POST /api/*.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `el` | [15](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L15) | `(tag, attrs = {}, parent = null, text = null)` |  |  |  |  |
| `h` | [22](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L22) | `(tag, cls, text)` |  |  |  |  |
| `fmtT` | [23](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L23) | `(ts)` |  |  |  |  |
| `deg` | [24](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L24) | `(r)` |  |  |  |  |
| `rad` | [25](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L25) | `(d)` |  |  |  |  |
| `post` | [26](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L26) | `(path, body)` |  |  |  |  |
| `setupMap` | [37](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L37) | `()` |  |  |  |  |
| `px` | [96](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L96) | `(x)` |  |  |  |  |
| `py` | [97](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L97) | `(y)` |  |  |  |  |
| `offset` | [98](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L98) | `(p, d)` |  |  |  |  |
| `partColor` | [100](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L100) | `(p)` |  |  |  |  |
| `drawPart` | [106](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L106) | `(parent, x, y, p, size = 16)` |  |  |  |  |
| `amrPose` | [115](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L115) | `()` |  |  |  |  |
| `armTarget` | [121](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L121) | `(tw)` |  |  |  |  |
| `reach` | [132](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L132) | `(j)` |  |  |  |  |
| `renderPlant` | [138](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L138) | `()` |  |  |  |  |
| `drawArmTop` | [200](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L200) | `(parent, pose, ang, len, tw)` |  |  |  |  |
| `renderStation` | [210](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L210) | `()` |  |  |  |  |
| `renderArmSide` | [240](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L240) | `()` |  |  |  |  |
| `renderRobots` | [275](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L275) | `()` |  |  |  |  |
| `renderJobs` | [323](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L323) | `()` |  |  |  |  |
| `renderKpis` | [343](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L343) | `()` |  |  |  |  |
| `count` | [346](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L346) | `(s)` |  |  |  |  |
| `awaiting` | [363](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L363) | `(f)` |  | hmi/feedback messages of one request are merged, so needs_confirmation stays set after the answer: a request awaits the operator only until… |  |  |
| `answer` | [364](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L364) | `(f, confirm)` |  |  |  |  |
| `renderFeedback` | [372](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L372) | `()` |  |  |  |  |
| `renderLinks` | [396](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L396) | `(p)` |  |  |  |  |
| `addLog` | [410](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L410) | `(cat, src, msg, level = "", ts = null)` |  |  |  |  |
| `schedEventText` | [417](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L417) | `(e)` |  |  |  |  |
| `onMsg` | [425](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L425) | `(m)` |  |  |  |  |
| `syncControls` | [459](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L459) | `()` |  |  |  |  |
| `set` | [461](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L461) | `(id, v)` |  |  |  |  |
| `wireControls` | [466](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L466) | `()` |  |  |  |  |
| `slide` | [469](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L469) | `(id, fn)` |  |  |  |  |
| `fillSelects` | [497](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L497) | `()` |  |  |  |  |
| `pick` | [499](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L499) | `(id, def)` |  |  |  |  |
| `boot` | [504](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L504) | `()` |  |  |  |  |
| `frame` | [521](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/static/app.js#L521) | `()` |  |  |  |  |
<!-- END GENERATED -->

## C. Execution workflow

1. **Start.** `GUI_MODE` sets `RUN_MODE` (twin → test, mirror → real) before `config` is imported ([L50–53](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L50-L53)). The server connects the MQTT hub and subscribes to the agents' state and status topics, the scheduler status and events, the reasoning-agent feedback, the twin topics and `cra/*` ([L101](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L101)).
2. **Serve.** Static files from `static/`; each browser keeps one SSE connection. The links panel is recomputed every 2 s on this server's clock; the LLM endpoint is probed every `GUI_LLM_PROBE_S` (10 s, 0 = off).
3. **Operator action.** Browser → POST → validation → MQTT publish → result arrives back through SSE.
4. **Shutdown.** Stop the process or the container; no state is kept.

## D. Communication

Topics are prefixed with `sim/` in twin mode. Published: `hmi/user_prompt`, `hmi/confirm`, `scheduler/instructions`, `scheduler/commands`, `twin/control`. Subscribed: robot heartbeats and statuses, scheduler status/events, reasoning feedback, `twin/state|events|links`, `cra/reports|alerts|decisions`.

> **Observation (code reading, not tested).** The GUI publishes prompts as `{"prompt": …}`; the Central Reasoning Agent accepts plain text or `{"text": …}` ([CRA service L72–75](https://github.com/raghulrajg/central-reasoning-agent/blob/4b2ae3e556d3a1cbfa7b8ecf88132b7675d84015/central_agent/service.py#L72-L75)). With `ORCHESTRATOR=central` the CRA would therefore parse the JSON string itself as the prompt text.

## E. Commands

| Purpose | Command | Tag | Source |
|---|---|---|---|
| Help | `python3 -m simulation.gui.server --help` | `VERIFIED` | run here |
| Run outside Docker | `RUN_MODE=test python3 -m simulation.gui.server --port 8080` | `FROM-DOCS` | [server L26](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L26) |
| Start with the stack | `docker compose up -d` in `simulation/`, then open `http://127.0.0.1:8080` | `TESTED-SIM` 2026-12-18 | simulation README |
| Mirror the real plant (read-only) | `docker compose -f docker-compose.mirror.yml up -d` with `MQTT_BROKER_HOST` set | `FROM-DOCS` `NEEDS-HW` | [mirror compose](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/docker-compose.mirror.yml) |
| Health | `curl -s http://127.0.0.1:8080/api/health` (no password needed for this path, [server L306](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/gui/server.py#L306)) | `FROM-CONFIG` (the compose health check reads the same URL; `VERIFIED` healthy 2026-12-18) | endpoint |
| Logs | `docker compose logs -f gui` | `FROM-CONFIG` | standard Compose |

## Status, limitations and open points

- The plant drawing is schematic; positions come from `twin_layout.json` and `stations.json`, not from a site survey.
- Mirror mode has never been run against the real broker; its links panel marks simulated links with a SIM badge, so mistaking the twin for the cell is unlikely, but the real-plant view is unverified.
- See [GUI operation manual](../../09_Graphical_Manual/GUI_Operation_Manual.md) for every panel with screenshots.
