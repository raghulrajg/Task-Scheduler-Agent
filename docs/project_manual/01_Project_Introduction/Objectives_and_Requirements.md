# 1.2 Objectives and requirements

Objectives are taken from the project reports (via knowledge base file 01 §3); requirements from the owner's recorded requests (knowledge base file 09 §3) and from the design rules enforced in code. The **Status** column states what the code does today, with evidence.

## Objectives

| # | Objective | Implemented by | Status |
|---|---|---|---|
| O1 | An operator states a need in plain language; the system plans, runs and reports the work | Reasoning Agent (AG01) + Scheduler (AG02); GUI (AG13), app (AG17), `fleetctl` (AG16); alternatively the CRA (AG08) | `IMPLEMENTED` `TESTED-SIM` (TSA path); CRA `PARTIAL` |
| O2 | Every machine is wrapped in an agent that controls it safely and exchanges tasks and results over MQTT | Robot agent framework (AG03) with drivers for the AMR (AG04), arm (AG05) and QC conveyor (AG06) | `IMPLEMENTED` `NEEDS-HW-VALIDATION` |
| O3 | Every part is inspected by a smart camera and routed by its OK/NG verdict | Opta firmware (AG07) + conveyor driver (AG06) + scheduler branches | `IMPLEMENTED`; camera inspection and MQTT publish reported on real hardware, full belt sequence not run on site |
| O4 | A robot arm picks objects from their full 6D pose | Manipulator Agent (AG10); VLA controller (AG11) | `IMPLEMENTED` as separate programs; **not integrated** with the scheduler |
| O5 | Robots are allocated, failures detected and recovered automatically, learning from experience | Scheduler retries and reassignment (AG02); CRA learning (AG08) | Scheduler `IMPLEMENTED`; CRA `PARTIAL` |

## Functional requirements

| # | Requirement | Where enforced | Status |
|---|---|---|---|
| F1 | An instruction names product, source, QC station, success and fail destinations; all must be known locations | [`validation.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/validation.py) via `site.json` | `IMPLEMENTED` `TESTED-SIM` |
| F2 | Optional operator confirmation before an LLM-derived job starts (5 min time-to-live) | `REQUIRE_CONFIRMATION`, [`reasoning_agent.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/reasoning_agent.py) | `IMPLEMENTED` (default **off** in code, on in examples) |
| F3 | A job is decomposed into navigate/pick/place/quality-check steps with success and failure branches | [`task_decomposer.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/task_decomposer.py#L61) | `IMPLEMENTED` `TESTED-SIM` |
| F4 | Only idle, healthy robots with fresh heartbeats are allocated; highest battery wins | [`robot_registry.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/robot_registry.py), [`allocator.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/allocator.py) | `IMPLEMENTED` `TESTED-SIM` |
| F5 | Failed steps are retried and reassigned; jobs that cannot finish are reported | [`scheduler.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/scheduler.py) | `IMPLEMENTED` `TESTED-SIM` (retry is immediate, known issue 13) |
| F6 | The cell can be simulated with the real agent code (Docker, Windows and Ubuntu) | `simulation/` | `IMPLEMENTED` `TESTED-SIM` on Ubuntu; Windows `WINDOWS-UNTESTED` |
| F7 | Multi-product camera program switch | unmerged branches (TSA PR #2, conveyor FW 3.1) | `PROPOSED` for this baseline (not on the documented branches) |

## Non-functional and safety requirements (design rules in code)

| # | Rule | Reference | Status |
|---|---|---|---|
| N1 | One transport for everything: MQTT, no ROS 2 | decision D1 | in force |
| N2 | **Fail-closed QC**: only an explicit `pass: true` routes to success; invalid read = NG; ambiguous verdict = failed inspection | D7; [conveyor driver](../03_Agent_Documentation/Individual_Agent_Manuals/AG06_QC_Conveyor_Agent.md) | `IMPLEMENTED` `TESTED-SIM` |
| N3 | **Verified arrival**: the AMR is done only when within tolerance, stopped and localized for `settle_s` | D9; AG04 | `IMPLEMENTED` `TESTED-SIM` |
| N4 | **Sticky carrier**: the robot that picked a part keeps it until the final place | D4 | `IMPLEMENTED` `TESTED-SIM` |
| N5 | **Strict run-mode isolation**: TEST uses `sim/` topics, `-test` client ids and its own state file; simulated drivers refuse REAL mode | D15; [`modes.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/modes.py), [`config.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/config.py) | `IMPLEMENTED` `TESTED-SIM` |
| N6 | LLM output is validated before it reaches robots; local LLM only (no cloud) | D11, D12 | `IMPLEMENTED` |
| N7 | The belt never depends on the network: the Opta keeps control locally; MQTT is best-effort | D17; AG07 | `IMPLEMENTED` (firmware) |
| N8 | Never assume an undocumented hardware protocol | D28; owner rule | applied: hardware adapters (WP3/WP4) are not built |
| N9 | Software interlocks are **not** safety functions; e-stop chain and arm/base interlock must be hardware | knowledge base file 05 §4 and §7 | hardware `PROPOSED` (no record that it exists) |

## Requirements from the simulation and integration request (2026-12-18)

Docker platform for Windows 10/11 and Ubuntu with a Simulation mode and a Hardware Integration mode; a modular hardware layer; health checks, logging, environment configuration, volumes and networking; every feature labelled tested, simulated or needs hardware validation. **Delivered so far (WP1, WP2):** health-checked Compose stack, twin noise, Dobot 30004 emulation, twin persistence, recorder and report, scenario runner, GUI links panel ([PR #6](https://github.com/raghulrajg/Task-Scheduler-Agent/pull/6), not merged). **Not started:** WP3 (hardware link layer, twin-sync and twin↔plant bridge) and WP4 (real-device adapters), which wait for the owner's answers (decision D28).
