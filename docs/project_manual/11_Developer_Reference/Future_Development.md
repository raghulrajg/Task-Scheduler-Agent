# 11.4 Future development

Everything on this page is `PROPOSED` or waiting for a decision unless a row says otherwise. Nothing here has been started during the documentation work. The sources are:

- the knowledge base roadmap (KB 10, phases A–H);
- the open pull requests and unmerged branches, checked on 2026-12-21;
- the simulation and hardware-integration plan of this project (work packages WP0–WP6).

Who can do an item:

- **owner**: needs on-site work or a decision;
- **agent**: can be done in code.

## 1. Roadmap

```mermaid
flowchart LR
    A["A. Make master deployable<br/>poses, travel_joints, Dobot projects,<br/>default branch, credentials"]:::hw --> B["B. Merge pending work<br/>simulation, multi-product, CRA brain"]:::proposed
    B --> C["C. Physical integration<br/>safety, conveyor on site,<br/>commissioning phases"]:::hw
    C --> D["D. Central Reasoning Agent<br/>accepted = progress, conveyor steps"]:::proposed
    B --> E["E. Simulation<br/>real model in the twin,<br/>measured geometry, mirror trial"]:::proposed
    B --> F["F. Docker and CI"]:::proposed
    F --> G["G. Cross-platform<br/>Windows stop, Python 3.9, paho"]:::proposed
    C --> H["H. Research directions<br/>VLA fine-tuning, 6D picking, docking"]:::proposed
    classDef proposed fill:#f4f4f4,stroke:#777,stroke-dasharray:5 4,color:#333
    classDef hw fill:#e3eefc,stroke:#1c4fa0,stroke-width:2px,color:#0d2a5c
```

*Figure: Roadmap phases from KB 10 and their order. Blue phases need the cell or an owner decision; grey phases are proposed code work.*

### Phase A: make `master` deployable (blockers)

| # | Task | Who | State on 2026-12-21 |
|---|---|---|---|
| A1 | Teach or set the poses of `package_area`, `waste_area`, `rest_position`; confirm LM1 = `manufacturing_1`, LM2 = `quality_station` | owner | open: `tools/amr_stations.py check` exits 1 (E01 in [Common errors](../10_Troubleshooting/Common_Errors.md)) |
| A2 | Read and enter `travel_joints` (6 angles) | owner | open: the config still holds the placeholder text |
| A3 | Create the five DobotStudio Pro projects with the `SetOutputInt(0,1\|2)` result contract, ending in the travel pose | owner | open (`BLOCKED`) |
| A4 | Make `master` the GitHub default branch; retire `main` | owner | open: the default branch is still `main` |
| A5 | Rotate the broker password; move Wi-Fi and MQTT credentials out of the sketches into a `secrets.h` that is not committed | owner + agent | open ([Credentials](Maintenance_Guide.md#credentials-found-in-the-repositories)) |
| A6 | README fixes: `.env` comments on their own lines, `git clone -b master`, `useradd -M` + `install -d`; optionally strip a trailing `#…` in `config._bool` | agent | open: README L117 still has the inline comment; see E05 |
| A7 | `launch.py robot qc_01` starts every `qc_01_*` config; update the Mosquitto and EMQX ACL examples | agent | open (KB issue 6); the Mosquitto ACL also lacks the QC topics |

### Phase B: merge pending work

| # | Task | Who | State on 2026-12-21 |
|---|---|---|---|
| B1 | Review and merge the simulation branch, [Task-Scheduler-Agent PR #4](https://github.com/raghulrajg/Task-Scheduler-Agent/pull/4) (`simulation` → `master`) | owner | open |
| B2 | Fix [Task-Scheduler-Agent PR #2](https://github.com/raghulrajg/Task-Scheduler-Agent/pull/2) (multi-product): fail closed on `switch_ok: false`, send the product name on reconnect, clearer mismatch text, ACL and commissioning updates | agent | open, draft |
| B3 | Compile conveyor FW 3.1 in the Arduino IDE for the Opta, then merge it **together with** PR #2 | owner | branch `claude/multi-product-switch-v1citz` (3 commits ahead of `main`). Its host simulation passes (2026-12-21, [Testing procedures](Testing_Procedures.md)). The pull request could not be read from this session |
| B4 | Decide on the CRA's local-LLM brain, [central-reasoning-agent PR #1](https://github.com/raghulrajg/central-reasoning-agent/pull/1) | owner | open |
| B5 | Rebase `simulation` on the merged multi-product work and model the product switch in the twin | agent | waits for B1–B3 |

The pull requests opened during this project's simulation work:

- [Task-Scheduler-Agent PR #5](https://github.com/raghulrajg/Task-Scheduler-Agent/pull/5): `claude/sim-hw-integration` → `simulation`, draft.
- [Task-Scheduler-Agent PR #6](https://github.com/raghulrajg/Task-Scheduler-Agent/pull/6): the same branch → `main`.

Both are open. They carry WP1 and WP2 (section 3).

### Phases C–H

| Phase | Items (KB 10) | Who |
|---|---|---|
| C. Physical hardware integration | Risk assessment, hardware arm/base interlock, one e-stop chain. Conveyor on site: sensors, ATV12 `dEC`, `TRIGGER_TCP`, camera program names, the measured S2→S3 time in `exit_travel_s`, Opta Wi-Fi to the broker. The commissioning phases. A first full cycle with cycle time, pick success and QC accuracy recorded. **Decision C1:** how the vision-guided manipulator agent plugs into the scheduler's arm contract, or whether the DobotStudio projects stay | owner (agent for sketch changes) |
| D. Central Reasoning Agent | Treat `accepted`/`running` as progress; conveyor approach, load and unload steps, one part on the belt, QC timeout ≥ conveyor timeout; dispatch only to robots with fresh heartbeats; a CRA smoke test in the twin; measure Qwen3 latency against the 20 s decision timeout; evaluation for the paper | agent, then owner |
| E. Simulation | A real-model run of the twin (`llama3:8b`, `qwen3:14b`); measured geometry and poses; a read-only mirror trial on the plant broker; a sim-vs-real gap measurement with a real-plant recording (the tooling exists on `claude/sim-hw-integration`) | agent + owner |
| F. Docker and deployment | Production containers only if wanted: a separate compose file for the plant, secrets through env files or Docker secrets, host networking for the robot PC's second interface, REAL/TEST isolation kept. **CI** with GitHub Actions: `pytest`, the conveyor host simulation, the twin smoke test with `mock-llm` | agent |
| G. Cross-platform | Windows: `launch.py` should send a cancel before ending its children (KB issue 8); keep the Python 3.9 claim honest; align `paho-mqtt` versions (`>=2.0,<3` vs `>=1.6`) | agent |
| H. Research directions (reported intentions) | VLA (OpenVLA) fine-tuning on Nova 2 picks, first in the twin; product reconstruction for FoundationPose; AMR docking (ArUco / Nav2); MQTT TLS with per-role users; publications | owner |

## 2. Unmerged branches (2026-12-21)

| Repository | Branch | Commits ahead / behind | Content | Pull request |
|---|---|---|---|---|
| Task-Scheduler-Agent | `simulation` | 1 ahead of `master` | Docker twin, GUI, local Llama | [PR #4](https://github.com/raghulrajg/Task-Scheduler-Agent/pull/4), open |
| Task-Scheduler-Agent | `claude/multi-product-switch-v1citz` | 3 ahead of `master` | product name per part for the camera program switch | [PR #2](https://github.com/raghulrajg/Task-Scheduler-Agent/pull/2), open draft |
| Task-Scheduler-Agent | `claude/sim-hw-integration` | 6 ahead of `master`, 5 ahead of `simulation`, 14 ahead of `main` | WP1, WP2 and the README screenshots | [PR #5](https://github.com/raghulrajg/Task-Scheduler-Agent/pull/5), [PR #6](https://github.com/raghulrajg/Task-Scheduler-Agent/pull/6), open |
| Task-Scheduler-Agent | `main` (default) | 8 behind `master`, 0 ahead | stale; committed `.env` | — |
| central-reasoning-agent | `claude/project-thread-3cz9ue` | 2 ahead of `main` | local LLM (Qwen3 on Ollama) as the main reasoner, RL advisory; 23 tests per the KB | [PR #1](https://github.com/raghulrajg/central-reasoning-agent/pull/1), open |
| conveyor_agent | `claude/multi-product-switch-v1citz` | 3 ahead of `main` | FW 3.1: product switch, `PRODUCT <name>` serial command, host simulation | not readable from this session |
| manipulator-agent | `digital-twin` | 10 ahead of `main` | last commit 2026-10-30: camera calibration with the real camera mount | not readable from this session |
| dobot-nova2-vla-control | `claude/zen-lovelace-kv37dm` | 0 ahead (merged) | — | PRs #1–#7 merged, the last on 2026-12-20 |

amr-agent and robot_scheduler have no branch besides `main`.

## 3. Simulation and hardware-integration work packages

These are the work packages of this project's plan. The owner approved WP1 and WP2 only.

| WP | Content | State |
|---|---|---|
| WP0 | Branch from `simulation`; `.gitattributes`; baseline | done (on `claude/sim-hw-integration`) |
| WP1 | Compose platform: profiles, health checks, logging, network, bind addresses, host gateway, volumes | done, `TESTED-SIM` (2026-12-18) |
| WP2 | Seeded noise, Dobot port-30004 emulation, twin persistence, scenario runner, recorder and KPI report, GUI links panel, confirmation-card fix | done, `TESTED-SIM` (2026-12-18) |
| WP3 | Hardware link, twin-sync and bridge, tested against the twin acting as the plant (TEST namespace) | `PROPOSED`; waits for answers on devices and scope (Q1, Q2, Q3) |
| WP4 | Real-device adapters (port 30004, perhaps ONIX 7000); the Opta FW 3.1 model if it is deployed; an optional 3D arm panel | `PROPOSED`; waits for the real-time interface details (Q3, Q5) |
| WP5 | Tests: per container, compose, real-time rates, persistence and recovery, CI if allowed | partly done inside WP1/WP2; CI not added (Q5) |
| WP6 | Documentation: Windows and Ubuntu guides, validation matrix, troubleshooting, device connection guide | this manual covers most of it; Windows remains unvalidated (Q6) |

The open questions Q1–Q7 are in [Unresolved questions](../13_Appendices/Unresolved_Questions.md).
