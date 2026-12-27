# 6.1 Hardware architecture

> **Rule for this chapter.** Every value below carries its source. Nothing here was measured or confirmed on the physical cell during this documentation pass. Values marked `[REPORT]` come only from the project reports and slides; `[UNVERIFIED]` values are placeholders or vendor defaults that nobody has confirmed on site. Missing specifications are listed in [Physical device integration](Physical_Device_Integration.md#missing-specifications) and [Unresolved questions](../13_Appendices/Unresolved_Questions.md); they must not be guessed.

## Physical cell

| Component | Model / detail | Role | Interface | Source |
|---|---|---|---|---|
| Mobile base | "ONIX" AMR | carries the arm between stations | Ethernet/Wi-Fi on the robot's own network; HTTP 3000, WebSocket 4000 and 7000 | `[CODE]` [`drivers/onix.py`](https://github.com/raghulrajg/Task-Scheduler-Agent/blob/367b7622cb903918a2052c739a37d2c150dc50e0/drivers/onix.py), `agents/robot_01_amr.json` |
| Arm | Dobot Nova 2, 6-axis collaborative arm, controller protocol V4 (DobotStudio Pro 4.x) | pick and place | TCP dashboard 29999; real-time feedback 30004 | `[CODE]` `agents/robot_01_arm.json`; controller IP `[UNVERIFIED]` |
| Gripper | Feetech serial bus servo gripper, RS-485 | grasp | RS-485 at 1 000 000 baud from the arm PC | `[CODE]` manipulator `gripper.py`; model `[REPORT]` |
| Wrist camera | Intel RealSense D435i | 6D object pose | USB to the vision PC | `[REPORT]`; used by `foundationpose_mqtt.py` |
| Vision PC | GPU PC running YOLO, SAM, FoundationPose | object pose for the manipulator agent | MQTT `manipulator/*` | `[REPORT]`; GPU model unknown |
| Conveyor controller | Arduino Opta WiFi (AFX00002), STM32H7, M7 core | belt state machine, camera link, MQTT | Ethernet (camera), Wi-Fi (broker), digital I/O, USB serial | `[CODE]` sketch header |
| Smart camera | Hikrobot SC3000, programs made in SCMVS | part inspection, x/y/θ | TCP 8000 on a link-local network (camera and Opta addresses are set in the sketches) | `[CODE]` sketches |
| Belt drive | Schneider ATV12H037M2 variable-frequency drive | belt motor | LI1 run input, AI1 speed potentiometer, R1 fault relay | `[DOC]` conveyor README |
| Sensors | S1 entry, S2 camera position, S3 exit; 24 V PNP, normally open | part tracking | Opta I1, I2, I3 | `[DOC]` conveyor README |
| Broker | EMQX on the plant network | message bus | MQTT 1883 (8883 with TLS) | `[CODE]` `.env.example`; address in `.env` |
| LLM server | Ollama | language model | HTTP 11434 | `[CODE]` `.env.example`; GPU unknown |

**Fleet size.** `robots_metadata.json` and the CRA `fleet.json` list sample robots `robot_01`…`robot_04` and `qc_01`…`qc_02`, but only **`robot_01` (ONIX + Nova 2) and `qc_01` (conveyor)** exist physically, according to the simulation configuration (`simulation/config/robots_metadata.json`, `central_fleet.json`) and the knowledge base.

```mermaid
flowchart LR
    classDef hw fill:#e3eefc,stroke:#1c4fa0,stroke-width:2px,color:#0d2a5c
    classDef impl fill:#e6f4ea,stroke:#1e7b34,color:#0b3d1a
    classDef proposed fill:#f4f4f4,stroke:#777,stroke-dasharray:5 4,color:#333
    subgraph ROBOT["robot_01 (mobile manipulator)"]
      AMR["ONIX AMR"]:::hw
      ARM["Dobot Nova 2 + controller"]:::hw
      GRIP["Feetech gripper (RS-485)"]:::hw
      CAMW["RealSense D435i"]:::hw
      RPC["Robot PC<br/>AMR + arm agents"]:::impl
    end
    subgraph QC["qc_01 (conveyor)"]
      OPTA["Arduino Opta"]:::hw
      SC["SC3000 camera"]:::hw
      ATV["ATV12 drive + motor"]:::hw
      S123["S1 · S2 · S3 sensors"]:::hw
    end
    SRV["Central server<br/>scheduler · reasoning · QC agent"]:::impl
    BRK(("EMQX broker")):::hw
    LLM["Ollama server"]:::hw
    VPC["Vision PC (GPU)"]:::hw
    RPC -->|"robot network: HTTP 3000, WS 4000/7000"| AMR
    RPC -->|"TCP 29999"| ARM
    RPC -.->|"RS-485 (manipulator agent)"| GRIP
    CAMW -->|USB| VPC
    OPTA <-->|"Ethernet, link-local, TCP 8000"| SC
    OPTA -->|"LI1 run"| ATV
    ATV -->|"R1 fault relay"| OPTA
    S123 -->|"I1–I3, 24 V PNP"| OPTA
    OPTA -->|"Wi-Fi MQTT"| BRK
    RPC & SRV & VPC --> BRK
    SRV --> LLM
    ESTOP["Hard-wired e-stop chain<br/>arm ↔ base interlock"]:::proposed
    ESTOP -.-> AMR & ARM & ATV
```

*Figure: Physical topology. Blue: devices. The dashed grey e-stop chain and arm↔base interlock are required by the commissioning guide but not recorded as installed.*

## Networks

| Network | Members | Note | Source |
|---|---|---|---|
| Factory network | central server, robot PC, broker, Ollama, vision PC | carries all MQTT | commissioning guide §1 |
| Robot network | ONIX AMR, robot PC | the ONIX API is only reachable here, so the robot PC needs an interface on both networks (or a two-interface gateway) | commissioning guide §1 |
| Arm link | Dobot controller, robot PC | TCP 29999 (30004 for feedback) | commissioning guide §1 |
| Camera link | Opta Ethernet ↔ SC3000, link-local `169.254.0.0/16` | the Opta has one Ethernet port; use a small switch if a PC must join | conveyor README, KB file 05 |
| Opta Wi-Fi | Opta ↔ broker | the sketch has its own broker address (`MQTT_BROKER_IP`), which must match `.env` `MQTT_BROKER_HOST`; reachability not confirmed (known issue 4) | commissioning guide §1, §6 |

All hosts need **synchronised clocks** (NTP/chrony): an agent refuses a task that arrives after its `expires_at` plus `clock_skew_tolerance_s` (default 5 s).

## Conveyor electrical interface (Arduino Opta)

Source: conveyor README and sketch constants; `[DOC]`/`[CODE]`, not verified on site.

| Opta terminal | Connection | Note |
|---|---|---|
| I1 (A0) | S1 entry sensor | 24 V PNP NO; sensor 0 V common with Opta 0 V |
| I2 (A1) | S2 camera-position sensor | |
| I3 (A2) | S3 exit sensor | |
| I4 (A3) | optional e-stop **monitor** (24 V = OK), `USE_ESTOP_INPUT` | the e-stop itself must be hard-wired to break LI1 or the drive supply |
| I5 (A4) | optional ATV12 fault relay (R1), `USE_DRIVE_OK_INPUT` | |
| I6 (A5) | optional external RESET button, `USE_EXT_RESET` | |
| OUTPUT 1 (D0) | ATV12 LI1 (run forward) | at least 300 ms off before each restart (`MIN_MOTOR_OFF_MS`) |
| OUTPUT 2 (D1) | alarm beacon / buzzer | steady = fault, blinking = warning |
| OUTPUT 3 (D2) | NG lamp | |
| OUTPUT 4 (D3) | green SYSTEM OK lamp | on only while normal |

ATV12 parameters recorded in the knowledge base: `tCC=2C`, `tCt=trn`, `Fr1=AI1`, `rrS=nO`, `bFr=50`, `UnS=230`, `nCr=1.9`; recommended `dEC` 0.2–0.5 s (the factory 3.0 s lets the part coast past the camera); keep `SETTLE_MS` (400 ms in FW 3.0) above `dEC`.

## Safety architecture

The software has interlocks, but **they are not safety functions** (commissioning guide §0):

| Function | Required implementation | Software (defence in depth only) | Recorded as installed? |
|---|---|---|---|
| Emergency stop of base and arm | one hard-wired e-stop chain for both | agents report `estop` in their heartbeat; the scheduler stops allocating | no record |
| Base must not drive while the arm is out of its travel pose | arm safety I/O wired to the base's stop input, or a safety PLC | `require_travel_pose: ["arm"]` on the AMR agent | no record |
| Arm must not move while the base drives | base "moving" signal holds the arm in safe stop | `require_base_at_zone: "amr"` on the arm agent | no record |
| Belt e-stop | e-stop breaks LI1 or the drive supply | Opta `USE_ESTOP_INPUT` monitor | no record |
| Risk assessment | ISO 3691-4 (AMR), ISO 10218-2 and ISO/TS 15066 (arm on a base) | — | no record |

## Arm kinematics `[REPORT]`

Standard Denavit–Hartenberg parameters from the Phase 1 report (Table 3.4), as recorded in the knowledge base. The manipulator agent implements closed-form inverse kinematics (decision D20) in [`manipulator_kinematics.py`](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/manipulator_kinematics.py) (`ik_flange`, up to 8 solutions, [L264](https://github.com/raghulrajg/manipulator-agent/blob/ca758da3df78e46c3b4afb24cad7c5dca24432db/manipulator_kinematics.py#L264)). The TSA arm driver does not use these values: it runs taught DobotStudio Pro projects (decision D10).

| Link | θᵢ | dᵢ (mm) | aᵢ (mm) | αᵢ |
|---|---|---|---|---|
| 1 | q₁ + π | 223.4 | 0 | π/2 |
| 2 | q₂ + π/2 | 0 | 280 | 0 |
| 3 | q₃ − π/2 | 0 | 225 | 0 |
| 4 | q₄ + π/2 | 117.5 | 0 | π/2 |
| 5 | q₅ − π/2 | 120 | 0 | π/2 |
| 6 | q₆ | 88 | 0 | 0 |
| Tool | q₆ | 285 | 0 | 0 |
