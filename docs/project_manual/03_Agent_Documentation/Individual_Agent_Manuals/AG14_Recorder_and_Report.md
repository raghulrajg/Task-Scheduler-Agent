# AG14 — Flight recorder and KPI report

| Item | Value |
|---|---|
| Kind | Passive observer (recorder) and offline analysis tool (report). The recorder never publishes and sets no last will. |
| Repository · files | Task-Scheduler-Agent @ `367b762`: [`simulation/recorder/recorder.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/recorder/recorder.py) (309 lines), [`simulation/tools/report.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/report.py) (415) |
| Runs as | Docker service `recorder` (SQLite on the named volume `recorder-data`, `/app/state/fleet.db`), or `RUN_MODE=test python3 -m simulation.recorder.recorder --db state/fleet.db` |
| Status | `IMPLEMENTED` `TESTED-SIM` (stack healthy and report produced on 2026-12-18). Real-cell recording: `NEEDS-HW-VALIDATION`. The sim-vs-real comparison has never been run, because no real recording exists. |

## A. Overview

**Recorder** ([L1–37](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/recorder/recorder.py#L1-L37)): writes every MQTT message of the run mode's namespace into one SQLite file, timed by **one** receive clock, so step durations need no clock synchronisation between machines. In REAL mode it records only the project's topic families (`robots/`, `scheduler/`, `hmi/`, `autonomous/`) by default.

| Table | Columns | Notes |
|---|---|---|
| `messages` ([L64](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/recorder/recorder.py#L64)) | `id, ts, topic, payload, qos, retain` | `topic` is relative to the mode prefix, so sim and real recordings are queried the same way; `retain = 1` marks replayed retained messages |
| `meta` ([L74](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/recorder/recorder.py#L74)) | `key, value` | `heartbeat` (used by the health check), counters, run mode, prefix |

**Bounded storage.** `twin/state` is down-sampled to `RECORDER_DOWNSAMPLE` (default 1 Hz); rows older than `RECORDER_KEEP_DAYS` (7) are deleted; the oldest rows go above `RECORDER_MAX_MB` (500). One writer thread batches writes; on queue overflow messages are dropped and counted, never blocking the MQTT loop. Keep the database on a Docker named volume, not on a Windows bind mount (SQLite WAL locking).

**Report** ([report L1–31](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/report.py#L1-L31)): jobs (accepted → completed/failed/cancelled), steps (dispatch → terminal status; accept latency), arrival errors, QC waiting time, link drop-outs (gap > 3 × the usual heartbeat interval), and in the twin the ground truth (correct and misrouted bins). With `--compare` it prints the gap in % and **calibration hints, which are never applied automatically**.

```mermaid
flowchart LR
    classDef impl fill:#e6f4ea,stroke:#1e7b34,color:#0b3d1a
    classDef store fill:#fffbe6,stroke:#8a7a00,color:#3d3600
    classDef ext fill:#e3eefc,stroke:#1c4fa0,color:#0d2a5c
    classDef proposed fill:#f4f4f4,stroke:#777,stroke-dasharray:5 4,color:#333
    BR["broker (sim/# or project topics)"]:::ext -->|"subscribe only"| REC["recorder.Recorder<br/>Downsampler · writer thread"]:::impl --> DB[("fleet.db<br/>messages · meta")]:::store
    DB --> REP["report.py<br/>KPIs, --json"]:::impl
    REAL[("real.db<br/>(no real recording yet)")]:::proposed -.->|"--compare"| REP
```

*Figure: Recorder and report data flow.*

## B. Source mapping

| Element | Purpose |
|---|---|
| [`parse_rates`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/recorder/recorder.py#L80), [`Downsampler`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/recorder/recorder.py#L92) | `topic=Hz` down-sampling rules |
| [`Store`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/recorder/recorder.py#L110): [`add`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/recorder/recorder.py#L126), [`retention`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/recorder/recorder.py#L142) | SQLite access and retention |
| [`Recorder`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/recorder/recorder.py#L166): [`on_message`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/recorder/recorder.py#L199), [`_write_loop`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/recorder/recorder.py#L215), [`run_forever`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/recorder/recorder.py#L275) | Subscription, queueing, batching |
| [`recorder.main`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/recorder/recorder.py#L290) | `--db`, `--topics`, `--downsample`, `--keep-days`, `--max-mb` (env `RECORDER_*`) |
| [`report.main`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/report.py#L384-L389) options | `db`, `--compare`, `--since`, `--until`, `--layout`, `--json` |

<!-- BEGIN GENERATED: functions TSA:simulation/recorder/recorder.py,TSA:simulation/tools/report.py -->
#### `simulation/recorder/recorder.py`

309 lines · 3 classes, 17 methods, 2 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/recorder/recorder.py) · agents: [AG14](AG14_Recorder_and_Report.md) · status: Implemented · tested in simulation

> The cell's flight recorder: every MQTT message of the fleet, as received, into one SQLite file. A run can then be measured afterwards (simulation/tools/report.py: job and step KPIs, the sim-vs-real gap), and a failure explained from what was actually on the wire instead of from logs spread over a dozen containers.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `parse_rates` | [80–89](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/recorder/recorder.py#L80-L89) | `(spec: str)` | `Dict[str, float]` | 'twin/state=1,robots/+/+/state=0.2' -&gt; {filter: min interval s}. |  |  |
| **class `Downsampler`** | [92–107](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/recorder/recorder.py#L92-L107) |  |  | Keeps at most one message per `interval` for each topic matching a filter. |  |  |
| `Downsampler.__init__` | [95–97](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/recorder/recorder.py#L95-L97) | `(rates: Dict[str, float])` |  |  |  |  |
| `Downsampler.keep` | [99–107](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/recorder/recorder.py#L99-L107) | `(topic: str, ts: float)` | `bool` |  |  |  |
| **class `Store`** | [110–163](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/recorder/recorder.py#L110-L163) |  |  | The SQLite side. |  |  |
| `Store.__init__` | [113–124](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/recorder/recorder.py#L113-L124) | `(path: str, keep_days: float=7.0, max_mb: float=500.0)` |  |  | `Store.set_meta` |  |
| `Store.add` | [126–128](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/recorder/recorder.py#L126-L128) | `(rows: Sequence[Row])` |  |  |  |  |
| `Store.set_meta` | [130–134](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/recorder/recorder.py#L130-L134) | `(**kv)` |  |  |  |  |
| `Store.used_mb` | [136–140](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/recorder/recorder.py#L136-L140) | `()` | `float` |  |  |  |
| `Store.retention` | [142–156](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/recorder/recorder.py#L142-L156) | `(now: float)` | `int` |  | `Store.used_mb` |  |
| `Store.close` | [158–163](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/recorder/recorder.py#L158-L163) | `()` |  |  |  |  |
| **class `Recorder`** | [166–287](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/recorder/recorder.py#L166-L287) |  |  |  |  |  |
| `Recorder.__init__` | [167–182](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/recorder/recorder.py#L167-L182) | `(db_path: str, topics: List[str], downsample: Dict[str, float], keep_days: float, max_m...)` |  |  | `Downsampler` |  |
| `Recorder._on_connect` | [185–192](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/recorder/recorder.py#L185-L192) | `(c, u, flags, rc, props)` |  |  | `mqtt_common.py:connected_ok`, `config.py:topic` | `subscribe config.topic(t)` |
| `Recorder._on_disconnect` | [194–197](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/recorder/recorder.py#L194-L197) | `(c, u, flags, rc, props)` |  |  |  |  |
| `Recorder.on_message` | [199–209](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/recorder/recorder.py#L199-L209) | `(topic: str, payload: bytes, qos: int, retain: bool, ts: Optional[float]=None)` |  |  |  |  |
| `Recorder._on_message` | [211–212](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/recorder/recorder.py#L211-L212) | `(c, u, msg)` |  |  | `Recorder.on_message` |  |
| `Recorder._write_loop` | [215–254](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/recorder/recorder.py#L215-L254) | `()` |  |  | `Store` |  |
| `Recorder.start` | [257–266](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/recorder/recorder.py#L257-L266) | `(host: Optional[str]=None, port: Optional[int]=None)` |  |  | `mqtt_common.py:make_client`, `mqtt_common.py:guarded`, `mqtt_common.py:start` |  |
| `Recorder.close` | [268–273](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/recorder/recorder.py#L268-L273) | `()` |  |  | `mqtt_common.py:stop` |  |
| `Recorder.run_forever` | [275–287](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/recorder/recorder.py#L275-L287) | `()` |  |  | `Recorder.close` |  |
| `main` | [290–305](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/recorder/recorder.py#L290-L305) | `(argv=None)` |  |  | `config.py:describe_mode`, `Recorder`, `parse_rates` |  |

#### `simulation/tools/report.py`

415 lines · 0 classes, 0 methods, 14 functions · [source at 367b762](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/report.py) · agents: [AG14](AG14_Recorder_and_Report.md) · status: Implemented · tested in simulation

> KPIs of a recorded run (simulation/recorder), and the gap between two runs: typically the twin and the real cell doing the same jobs. A twin is only as useful as its measured sim-to-real gap, so this is how the twin gets calibrated and how a change is judged before it reaches the cell.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `parse_time` | [58–64](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/report.py#L58-L64) | `(value: Optional[str])` | `Optional[float]` |  |  |  |
| `load` | [67–83](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/report.py#L67-L83) | `(path: str, since: Optional[float]=None, until: Optional[float]=None)` | `List[Dict[str, Any]]` |  |  |  |
| `stats` | [86–92](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/report.py#L86-L92) | `(values: List[float])` | `Optional[Dict[str, float]]` |  |  |  |
| `compute` | [96–187](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/report.py#L96-L187) | `(rows: List[Dict[str, Any]])` | `Dict[str, Any]` |  | `stats`, `links`, `twin_truth` |  |
| `links` | [190–211](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/report.py#L190-L211) | `(rows: List[Dict[str, Any]])` | `Dict[str, Any]` | Heartbeat gaps per sender: the communication picture of the run. |  |  |
| `twin_truth` | [214–231](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/report.py#L214-L231) | `(live: List[Dict[str, Any]])` | `Optional[Dict[str, Any]]` |  |  |  |
| `flat` | [235–252](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/report.py#L235-L252) | `(rep: Dict[str, Any])` | `Dict[str, Optional[float]]` | The KPIs worth comparing, as name -&gt; value. |  |  |
| `gap` | [255–258](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/report.py#L255-L258) | `(a: Optional[float], b: Optional[float])` | `Optional[float]` |  |  |  |
| `hints` | [261–306](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/report.py#L261-L306) | `(sim: Dict[str, Any], real: Dict[str, Any], layout: Dict[str, Any], min_n: int=3)` | `List[str]` | What the twin's parameters would need to be to match the real run. |  |  |
| `_fmt` | [310–315](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/report.py#L310-L315) | `(v)` | `str` |  |  |  |
| `_when` | [318–319](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/report.py#L318-L319) | `(ts)` | `str` |  |  |  |
| `text` | [322–363](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/report.py#L322-L363) | `(rep: Dict[str, Any], name: str)` | `str` |  | `_when`, `_fmt` |  |
| `comparison` | [366–379](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/report.py#L366-L379) | `(a: Dict[str, Any], b: Dict[str, Any], name_a: str, name_b: str, layout: Dict[str, Any])` | `str` |  | `flat`, `gap`, `_fmt`, `hints` |  |
| `main` | [382–411](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/report.py#L382-L411) | `(argv=None)` | `int` |  | `parse_time`, `compute`, `load`, `gap`, `flat`, `hints`, `text`, `comparison` |  |
<!-- END GENERATED -->

## C–D. Workflow and communication

Start → connect → subscribe (`#` under the TEST prefix, or the project families in REAL mode) → queue → batch insert → update `meta.heartbeat` → retention. The health check `healthcheck sqlite /app/state/fleet.db` checks that heartbeat. Communication is subscribe-only MQTT; the report reads SQLite only.

## E. Commands

| Purpose | Command | Tag | Source |
|---|---|---|---|
| Help | `python3 -m simulation.recorder.recorder --help` · `python3 -m simulation.tools.report --help` | `VERIFIED` | run here |
| Report from the stack | `docker compose exec recorder python3 -m simulation.tools.report /app/state/fleet.db` | `TESTED-SIM` 2026-12-18 | [report L15](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/report.py#L15) |
| Report (local file) | `python3 -m simulation.tools.report state/fleet.db` (add `--json`, `--since`, `--until`) | `FROM-DOCS` | [report L9–12](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/report.py#L9-L12) |
| Sim-vs-real gap | `python3 -m simulation.tools.report sim.db --compare real.db` | `FROM-DOCS` (no real recording exists) | [report L10](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/tools/report.py#L10) |
| Record outside Docker | `RUN_MODE=test python3 -m simulation.recorder.recorder --db state/fleet.db` | `FROM-DOCS` | [recorder L36](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/simulation/recorder/recorder.py#L36) |

Do not commit recordings (`fleet.db`): they contain the full message traffic.
