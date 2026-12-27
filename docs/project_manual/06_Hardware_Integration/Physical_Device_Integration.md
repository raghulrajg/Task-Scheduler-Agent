# 6.3 Physical device integration

> **Status.** Nothing in this chapter has been run on the physical cell during this documentation pass. Every command that touches a device is tagged `NEEDS-HW`. **Commands tagged `NEEDS-HW` can move a robot or a belt.** Run them only after the safety steps of phase 0, with a person at the e-stop.

The project's own procedure is `docs/COMMISSIONING.md` in the TSA repository ([commissioning guide](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/docs/COMMISSIONING.md)). This page summarises it, links every phase to its lines, and adds what is still missing. It does not add any device setting that the repositories do not contain.

## What is known and what is missing

| Device | Known from code or documents | Missing (must come from the owner or the device) |
|---|---|---|
| ONIX AMR | API ports and messages used by the driver; station poses for 2 of 5 locations (LM1, LM2); the mapping LM1 = `manufacturing_1`, LM2 = `quality_station` is an **assumption** | poses of `package_area`, `waste_area`, `rest_position`; confirmation of the LM1/LM2 mapping; datasheet (payload, speed, footprint, battery) |
| Dobot Nova 2 | dashboard commands, mode numbers, project result contract | controller IP and firmware version; the five DobotStudio Pro projects; the six `travel_joints` angles (placeholder today, so the arm agent **cannot start**); whether output registers work without a fieldbus |
| Gripper | RS-485, 1 Mbaud, default ids and raw limits from another project | gripper model and stroke; ids and limits on this cell |
| SC3000 camera | TCP 8000, link-local addresses, message format | program names per product (needed for multi-product); resolution, lens, field of view |
| Opta + belt | pin map, state machine, timing constants, ATV12 parameters | real belt geometry and S2→S3 travel time (`exit_travel_s` = 8 s is a placeholder margin); sensor part numbers; motor rating; whether the Opta Wi-Fi reaches the broker |
| Safety | requirements in commissioning guide §0 | any record that the e-stop chain and arm↔base interlock exist |
| Servers | software requirements | GPU of the Ollama server; host OS of the plant machines |

## Missing specifications

The list below is the knowledge base's "do not invent these" list (file 05 §6), checked against the code on 2026-12-20. Each item is also an entry in [Unresolved questions](../13_Appendices/Unresolved_Questions.md).

1. Datasheets for the ONIX AMR, Nova 2, Feetech gripper, SC3000, ATV12 motor, belt length and speed, sensor part numbers.
2. Real belt geometry and S2→S3 travel time (the twin assumes 1.10 m and 0.15 m/s).
3. Poses of `package_area`, `waste_area`, `rest_position` (the twin uses placeholders marked `twin_placeholder: true`).
4. Whether LM1/LM2 really are `manufacturing_1`/`quality_station`.
5. Dobot controller IP; whether bus output registers work without a fieldbus (`--check` reports `result_channel`).
6. Whether the Opta Wi-Fi can reach the plant broker.
7. Hand-eye calibration, wrist camera mount and gripper TCP (not used by the TSA arm driver; the projects encapsulate them).
8. GPU of the Ollama server.
9. Safety wiring status (e-stop chain, arm↔base hardware interlock).

## Commissioning phases

Source: TSA `docs/COMMISSIONING.md`. "Do not go on to the next phase until the current one passes."

```mermaid
flowchart LR
    classDef impl fill:#e6f4ea,stroke:#1e7b34,color:#0b3d1a
    classDef hw fill:#e3eefc,stroke:#1c4fa0,stroke-width:2px,color:#0d2a5c
    P0["0 · Before anything moves<br/>risk assessment, e-stops, interlocks"]:::hw --> P1["1 · Infrastructure<br/>broker, NTP, networks, install"]:::hw
    P1 --> P2["2 · Simulated end to end<br/>offline_demo, pytest, launch.py test"]:::impl
    P2 --> P3["3 · Configure the site<br/>site.json, robots_metadata.json"]:::impl
    P3 --> P4["4 · ONIX alone"]:::hw
    P3 --> P5["5 · Dobot alone"]:::hw
    P3 --> P6["6 · QC conveyor alone"]:::hw
    P4 & P5 & P6 --> P7["7 · One robot, full job, supervised"]:::hw
    P7 --> P8["8 · Add the LLM front end"]:::impl
    P8 --> P9["9 · Scale out, systemd units"]:::hw
```

*Figure: Commissioning order. Blue phases need the physical cell; green phases can be done without it. No phase is recorded as completed on site.*

| Phase | Guide lines | Key checks | Status |
|---|---|---|---|
| 0 Before anything moves | [L13–39](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/docs/COMMISSIONING.md?plain=1#L13-L39) | risk assessment (ISO 3691-4, ISO 10218-2, ISO/TS 15066); hardware arm↔base interlock; one e-stop chain; protective fields | no record |
| 1 Infrastructure | [L40–69](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/docs/COMMISSIONING.md?plain=1#L40-L69) | change the published broker password; NTP on every host; robot PC on both networks; Opta broker address = `.env`; install under `/opt/robot-fleet` | no record |
| 2 Simulated end to end | [L70–87](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/docs/COMMISSIONING.md?plain=1#L70-L87) | `offline_demo.py`; `pytest`; `launch.py test` variants; restart mid-job | done in simulation (this manual, AG15) |
| 3 Configure the site | [L88–97](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/docs/COMMISSIONING.md?plain=1#L88-L97) | real locations and measured timeouts; driver timeouts slightly shorter than scheduler timeouts | partial: 3 of 5 locations have no pose |
| 4 ONIX alone | [L98–135](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/docs/COMMISSIONING.md?plain=1#L98-L135) | stations, tolerances (start 0.10 m / 5°), `--check`, `--run navigate`; e-stop, Ctrl+C, blocked path, missing pose | reported use; no log |
| 5 Dobot alone | [L136–207](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/docs/COMMISSIONING.md?plain=1#L136-L207) | controller IP and protocol; five projects with re-localisation, grasp check, travel pose and `SetOutputInt(0, 1/2)`; `travel_joints` | **blocked**: projects and `travel_joints` missing |
| 6 QC conveyor alone | [L208–243](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/docs/COMMISSIONING.md?plain=1#L208-L243) | `USE_MQTT = true` and broker address in the sketch; one message per part; `--run quality_check`; time the belt for `exit_travel_s`; recovery with a part on the belt | not recorded |
| 7 One robot, full job | [L244–262](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/docs/COMMISSIONING.md?plain=1#L244-L262) | 20 supervised jobs with deliberate failures | not recorded |
| 8 LLM front end | [L263–270](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/docs/COMMISSIONING.md?plain=1#L263-L270) | `REQUIRE_CONFIRMATION=1`; nonsense prompts never reach `scheduler/instructions` | simulation only |
| 9 Scale out | [L271–282](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/docs/COMMISSIONING.md?plain=1#L271-L282) | one robot at a time; systemd units; `systemctl stop` while driving stops the robot | not recorded |

## Hardware commands (from the commissioning guide)

All tagged `NEEDS-HW` and `FROM-DOCS`: copied from `docs/COMMISSIONING.md` and checked against the code's argument parsers (`--help` of each tool is `VERIFIED`), never run here. Run in the TSA installation directory (`/opt/robot-fleet` in the guide, with `venv/bin/python`; `python3` in a development checkout). Replace `<…>` with your values.

| Purpose | Command | Moves? | Expected result (from the guide) |
|---|---|---|---|
| Preflight of everything | `python3 launch.py check robot_01` | no | broker login and pub/sub, Ollama, scheduler, agents online |
| AMR pose and localisation | `python3 tools/amr_stations.py where` | no | pose and localisation printed |
| Stations from the live map | `python3 tools/amr_stations.py pull` | no | `stations.json` updated |
| Teach the current pose | `python3 tools/amr_stations.py teach package_area` | no (robot driven by hand first) | pose stored for the location |
| All locations have poses | `python3 tools/amr_stations.py check` | no | exit 0 (today exit 1: 3 locations without a pose, `VERIFIED`) |
| AMR agent self-check | `python3 robot_agent.py --config agents/robot_01_amr.json --check` | no | pose, localisation, `at_location` |
| Drive once | `python3 robot_agent.py --config agents/robot_01_amr.json --run navigate manufacturing_1` | **yes** | `done` with `"verified": true` and a small `error_m` |
| Arm state by hand | `python3 tools/dobot_console.py --host <dobot-ip> "RobotMode()" "GetErrorID()" "GetAngle()"` | no (typed motion commands **would** move it) | mode, errors, angles |
| Arm agent self-check | `python3 robot_agent.py --config agents/robot_01_arm.json --check` | no; on V4.6+ it sends `RequestControl()` | `"ready": true`, `"travel_pose": true`, `"result_channel": "ok"` |
| One pick | `python3 robot_agent.py --config agents/robot_01_arm.json --run pick manufacturing_1` | **yes** | `done`; with no part, `failed` "reported failure" |
| Watch the verdicts | `mosquitto_sub -h <broker> -u <user> -P <password> -t autonomous/product/Transformation -v` | no | one message per part with `"result":"OK"` or `"NG"` |
| One inspection | `python3 robot_agent.py --config agents/qc_01_conveyor.json --run quality_check quality_station` | belt runs when a part is placed | `done` with `pass: true`/`false`; no part → `failed` after `timeout_s` |
| Opta status | Serial Monitor (115200 baud): `STATUS` | no | `mqtt=1 mqtt_queue=0` when connected |
| Reset after recovery | `python3 tools/fleetctl.py reset qc_01` | no | station back to `idle` |

`--run` drives the driver directly and **skips the agent's interlocks** (commissioning guide §5 step 4): stand the base at the right place yourself.

## Hardware integration work that is not started

The simulation and integration request (2026-12-18) asked for a modular hardware layer and a hardware mode. The plan splits this into WP3 (the hardware link layer `hwlink`, twin-sync and the twin↔plant bridge, first tested against the twin acting as the plant) and WP4 (real-device adapters for port 30004 and perhaps ONIX 7000, the Opta FW 3.1 model and an optional 3D arm panel). Both are **not implemented**, by decision D28, until the owner answers the open questions Q1–Q7 (devices, command path, real-time sources, host and OS, CI and 3D view, Windows validation, earlier conversations). The existing drivers already cover the current devices; WP3/WP4 would add new devices or a live bridge, not replace them. See [Future development](../11_Developer_Reference/Future_Development.md).
