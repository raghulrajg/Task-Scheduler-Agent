# AG07 — Conveyor PLC firmware (Arduino Opta)

| Item | Value |
|---|---|
| Kind | Embedded agent: belt state machine, camera link, MQTT publisher |
| Repository · files | conveyor_agent `main` @ `843a0d6` (FW `"OPTA-CONVEYOR 3.0"`) · deploy sketches [`opta_deploy_tcp_client_mqtt.ino`](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino) and [`opta_deploy_tcp_server_mqtt.ino`](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_server_mqtt/opta_deploy_tcp_server_mqtt.ino) (1,270 lines each) · TCP test sketches · Python bench tools in [`python/`](https://github.com/raghulrajg/conveyor_agent/tree/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/python) |
| Runs on | Arduino Opta (STM32H7, Mbed OS, M7 core) |
| Talks to | Hikrobot SC3000 camera over TCP (port 8000) · MQTT broker (Wi-Fi) · sensors S1/S2/S3, ATV12 drive and lamps over digital I/O · [AG06](AG06_QC_Conveyor_Agent.md) reads its verdicts · serial console |
| Status | `IMPLEMENTED` `NEEDS-HW-VALIDATION`. FW 3.0 compiles for the Opta and the host simulation passes 115/115 sequence checks (README). The reports describe camera inspection and MQTT publishing with the real SC3000 `PHYSICAL-HW`. The full belt sequence with sensors and drive has **not** been run on site. FW 3.1 (multi-product switch) exists only on branch `claude/multi-product-switch-v1citz`. |

## A. Overview

**Purpose.** The firmware runs the conveyor on its own, so belt control never depends on the network (decision D17).

1. A part placed at the entry sensor S1 starts the belt.
2. The part stops at the camera sensor S2 and settles.
3. The firmware takes the camera result `x;y;theta;result;`, classifies it as OK or NG and publishes one JSON message per part.
4. It runs the part to the exit sensor S3.

**Responsibilities**

- Debounced sensors, motor relay with a clean restart edge (≥ 300 ms off), alarm, NG and system-OK lamps.
- Camera TCP link, either as client (camera is the server) or as server (camera is the client), with keep-alive and reconnect.
- Result parsing: separators `;` or `,`; a frame ends at CR/LF, at the 4th separator, or after 50 ms of silence.
  - OK words: OK, PASS, PASSED, GOOD, TRUE, 1.
  - NG words: NG, NOK, FAIL, FAILED, BAD, FALSE, 0, NOREAD, ERROR.
  - Any other word counts as NG (`UNKNOWN_RESULT_IS_NG = true`, [L202](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L202)).
- MQTT publishing from a separate thread, with a RAM queue of 16 messages; a message is removed only after a good publish.
- Faults: `S2_TIMEOUT`, `RESULT_TIMEOUT`, `S3_TIMEOUT`, `S3_UNEXPECTED`, `ESTOP` and `DRIVE`. The first fault is kept until a RESET.
- Serial commands: `PING`, `STATUS`, `RESET`/`START`, `STOP`, `SIM`, `TRIG`, `RECONNECT`, `CLEAR`, `VERSION`, `HELP`/`?`.

**Electrical interface** (constants [L166–182](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L166-L182)):

| Opta pin | Terminal | Connection | Enabled on `main` |
|---|---|---|---|
| A0 | I1 | S1 entry sensor (24 V PNP NO) | yes |
| A1 | I2 | S2 camera-position sensor | yes |
| A2 | I3 | S3 exit sensor | yes |
| A3 | I4 | E-stop monitor (24 V = OK) | `USE_ESTOP_INPUT = true` |
| A4 | I5 | ATV12 fault relay R1 | `USE_DRIVE_OK_INPUT = false` |
| A5 | I6 | external RESET button | `USE_EXT_RESET = true` |
| D0 | OUTPUT 1 | ATV12 LI1 (run forward) | — |
| D1 | OUTPUT 2 | alarm beacon / buzzer | — |
| D2 | OUTPUT 3 | NG lamp | — |
| D3 | OUTPUT 4 | green "system OK" lamp | — |

> The e-stop input only **monitors** the stop. The e-stop itself must be hard-wired to break LI1 or the drive supply (KB 05 §2, conveyor README).

**Timing constants** ([L205–222](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L205-L222)):

| Constant | Value |
|---|---|
| debounce | 20 ms |
| `START_DELAY_MS` | 500 |
| `SETTLE_MS` | 400 |
| S1→S2 timeout | 15 s |
| `RESULT_TIMEOUT_MS` | 10 s |
| S2→S3 timeout | 15 s |
| exit-blocked warning | 2 s |
| exit-clear delay | 500 ms |
| `MIN_MOTOR_OFF_MS` | 300 |
| drive boot grace | 3 s |
| `CAMERA_BOOT_GRACE_MS` | 45 s |
| `RX_FRAME_GAP_MS` | 50 |
| watchdog | off (8 s if enabled) |

**State machine** ([`runStateMachine`](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L475), [`acceptResult`](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L678), [`requestReset`](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L449)):

```mermaid
stateDiagram-v2
    [*] --> IDLE
    IDLE --> RUN_TO_CAMERA: S1 stable 500 ms and S3 clear
    IDLE --> SETTLE: part already at S2
    RUN_TO_CAMERA --> SETTLE: S2 detected
    RUN_TO_CAMERA --> FAULT: S2_TIMEOUT (15 s) / S3_UNEXPECTED
    SETTLE --> WAIT_RESULT: after 400 ms (TRIG "start" if TRIGGER_TCP)
    WAIT_RESULT --> RUN_TO_EXIT: result accepted, S3 clear (publish JSON)
    WAIT_RESULT --> WAIT_EXIT_CLEAR: result accepted, S3 occupied
    WAIT_RESULT --> FAULT: RESULT_TIMEOUT (10 s)
    WAIT_EXIT_CLEAR --> RUN_TO_EXIT: S3 clear 500 ms
    RUN_TO_EXIT --> AT_EXIT: S3 detected
    RUN_TO_EXIT --> FAULT: S3_TIMEOUT (15 s)
    AT_EXIT --> IDLE: part removed (S3 clear)
    IDLE --> STOPPED: STOP
    STOPPED --> IDLE: RESET / START
    FAULT --> IDLE: RESET (serial, button I6)
    note right of FAULT: ESTOP / DRIVE faults from checkSafetyInputs; first fault kept
```

*Figure: Opta belt state machine (FW 3.0). Taken from the code; the sequence was verified in the host simulation, not on the plant.*

## B. Source mapping

The two deploy sketches differ only in the camera-link role and their committed defaults, as `diff` shows:

| Setting | `opta_deploy_tcp_client_mqtt` | `opta_deploy_tcp_server_mqtt` |
|---|---|---|
| `OPTA_IS_TCP_SERVER` | false (camera = server) | true (camera = client) |
| Camera IP / Opta IP | `<camera address>` / `<Opta address>`, mask /16 | `<camera address>` / `<Opta address>`, mask /24 |
| `USE_MQTT` | **true** | **false**, so it cannot publish (known issue 3) |

The Wi-Fi SSID and password and the MQTT credentials are hard-coded in both sketches. They are not reproduced here; see the [Maintenance Guide](../../11_Developer_Reference/Maintenance_Guide.md).

| Function | Purpose |
|---|---|
| [`runStateMachine`](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L475) | Transitions shown above |
| [`checkSafetyInputs`](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L524) | E-stop and drive fault |
| [`updateMotor`](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L530) | Relay D0 with the minimum off time |
| [`parseCameraMessage`](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L618) / [`classifyResult`](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L658) | Parse `x;y;theta;result;` and map it to OK, NG or other |
| [`acceptResult`](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L678) | Only in `WAIT_RESULT` and not stale; sets the NG lamp, publishes, moves on |
| [`cameraTask`](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L821) | Camera socket thread (client or server), keep-alive, reconnect |
| [`mqttEnqueue`](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L961) / [`mqttTask`](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L1012) / [`publishResult`](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L991) | Queue of 16 messages, Wi-Fi/broker reconnect every 5 s, QoS 0, not retained |
| [`processCommand`](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L1151) | Serial command interpreter |
| [`setup`](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L1193) / [`loop`](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L1235) | Initialisation and main loop |

<!-- BEGIN GENERATED: functions CONV:arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino,CONV:python/*.py -->
#### `arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino`

1270 lines · 0 classes, 0 methods, 45 functions · [source at 843a0d6](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino) · agents: [AG07](AG07_Conveyor_Opta_Firmware.md) · status: Implemented · needs hardware validation

> CONVEYOR INSPECTION CONTROLLER + MQTT  -  Arduino Opta WiFi (AFX00002, M7) DEPLOY: Opta = TCP CLIENT (camera = TCP server)  +  MQTT client Hardware - Arduino Opta WiFi - Hikrobot SC3000 vision sensor on Ethernet (TCP) - 3 x industrial proximity sensors, 24 V PNP, normally-open - Schneider ATV12H037M2 drive, 2-wire control, speed from AI1 Camera data (one message per inspection) x;y;theta;result;        e.g.  12.5;30.2;45.0;OK; - ',' is accepted instead of ';', the trailing separator and CR/LF are optional. result = OK / NG (also PASS / FAIL / 1 / 0, see OK_WORDS NG_WORDS). Anything that is no…


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `initInput` | [380–391](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L380-L391) | `(DebouncedInput& in, uint8_t pin, bool activeHigh, unsigned long debounceMs, unsigned long now)` | `void` |  |  |  |
| `updateInput` | [393–405](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L393-L405) | `(DebouncedInput& in, unsigned long now)` | `void` |  |  |  |
| `sensorStableFor` | [407–409](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L407-L409) | `(const DebouncedInput& in, unsigned long ms, unsigned long now)` | `bool` |  |  |  |
| `sensorClearFor` | [411–413](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L411-L413) | `(const DebouncedInput& in, unsigned long ms, unsigned long now)` | `bool` |  |  |  |
| `enterState` | [416–439](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L416-L439) | `(State s, const char* reason)` | `void` |  |  |  |
| `raiseFault` | [441–447](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L441-L447) | `(Fault f, const char* detail)` | `void` |  |  |  |
| `requestReset` | [449–465](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L449-L465) | `(const char* source, Print& out)` | `void` |  |  |  |
| `requestStop` | [467–473](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L467-L473) | `(const char* source, Print& out)` | `void` |  |  |  |
| `runStateMachine` | [475–522](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L475-L522) | `(unsigned long now)` | `void` |  |  |  |
| `checkSafetyInputs` | [524–527](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L524-L527) | `(unsigned long now)` | `void` |  |  |  |
| `updateMotor` | [530–543](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L530-L543) | `(unsigned long now)` | `void` |  |  |  |
| `updateWarnings` | [545–557](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L545-L557) | `(unsigned long now)` | `void` |  |  |  |
| `updateIndication` | [559–577](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L559-L577) | `(unsigned long now)` | `void` |  |  |  |
| `fireCameraTrigger` | [579–586](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L579-L586) | `(const char* source)` | `void` |  |  |  |
| `containsWord` | [589–606](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L589-L606) | `(const char* msg, const char* word)` | `bool` |  |  |  |
| `wordInList` | [608–615](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L608-L615) | `(const char* w, const char* const* list, size_t n)` | `bool` |  |  |  |
| `parseCameraMessage` | [618–656](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L618-L656) | `(const char* msg, CamResult& r)` | `bool` | Parses "x;y;theta;result;" (',' also accepted, trailing separator optional). |  |  |
| `classifyResult` | [658–668](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L658-L668) | `(const char* msg, const CamResult& r)` | `ResultClass` |  |  |  |
| `fmtFixed` | [671–676](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L671-L676) | `(char* out, size_t size, float v)` | `void` | Formats a float with 3 decimals without relying on printf float support. |  |  |
| `acceptResult` | [678–725](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L678-L725) | `(const char* msg, const char* source, unsigned long receivedAt)` | `void` |  |  |  |
| `resetRx` | [728–732](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L728-L732) | `(LineRx& rx)` | `void` |  |  |  |
| `takeLine` | [734–740](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L734-L740) | `(LineRx& rx, char* out, size_t outSize)` | `void` |  |  |  |
| `feedByte` | [744–760](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L744-L760) | `(LineRx& rx, int ch, char* out, size_t outSize, unsigned long now)` | `bool` | Feeds one byte. |  |  |
| `frameTimeout` | [763–769](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L763-L769) | `(LineRx& rx, char* out, size_t outSize, unsigned long now)` | `bool` | A message without terminator is complete after RX_FRAME_GAP_MS of silence. |  |  |
| `netPost` | [774–790](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L774-L790) | `(NetMsgType type, unsigned long t, const char* fmt, ...)` | `void` | Only this thread touches the camera socket. |  |  |
| `netPop` | [792–800](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L792-L800) | `(NetMsg& out)` | `bool` |  |  |  |
| `closeCameraSocket` | [804–811](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L804-L811) | `(TCPSocket*& sock, const char* why)` | `void` |  |  |  |
| `configureCameraSocket` | [813–819](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L813-L819) | `(TCPSocket* sock)` | `void` |  |  |  |
| `cameraTask` | [821–944](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L821-L944) | `()` | `void` |  |  |  |
| `cameraConnected` | [946–948](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L946-L948) | `()` | `bool` |  |  |  |
| `serviceCamera` | [950–956](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L950-L956) | `(unsigned long now)` | `void` |  |  |  |
| `mqttEnqueue` | [961–974](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L961-L974) | `(const char* payload)` | `void` | loop() only puts JSON payloads into mqttQ. |  |  |
| `mqttPeek` | [977–983](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L977-L983) | `(char* out)` | `bool` | Copies the oldest payload without removing it (removed only after a good publish). |  |  |
| `mqttPopFront` | [985–989](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L985-L989) | `()` | `void` |  |  |  |
| `publishResult` | [991–1010](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L991-L1010) | `(const CamResult& r, bool isNg, const char* raw)` | `void` |  |  |  |
| `mqttTask` | [1012–1087](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L1012-L1087) | `()` | `void` |  |  |  |
| `logEvent` | [1090–1100](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L1090-L1100) | `(const char* kind, const char* fmt, ...)` | `void` |  |  |  |
| `serviceSerial` | [1102–1108](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L1102-L1108) | `(unsigned long now)` | `void` |  |  |  |
| `checkEthernetLink` | [1110–1118](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L1110-L1118) | `(unsigned long now)` | `void` |  |  |  |
| `warningText` | [1120–1128](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L1120-L1128) | `(uint8_t w, char* out, size_t size)` | `void` |  |  |  |
| `buildStatus` | [1130–1142](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L1130-L1142) | `(char* out, size_t size)` | `void` |  |  |  |
| `printHelp` | [1144–1149](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L1144-L1149) | `(Print& out)` | `void` |  |  |  |
| `processCommand` | [1151–1190](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L1151-L1190) | `(char* line, Print& out, const char* source)` | `void` |  |  |  |
| `setup` | [1193–1232](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L1193-L1232) | `()` | `void` |  |  |  |
| `loop` | [1235–1270](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L1235-L1270) | `()` | `void` |  |  |  |

#### `python/fake_camera.py`

263 lines · 1 classes, 10 methods, 2 functions · [source at 843a0d6](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/python/fake_camera.py) · agents: [AG07](AG07_Conveyor_Opta_Firmware.md) · status: Tool · implemented

> Fake Hikrobot camera for testing the Opta deploy programs without the camera. Sends results exactly like the SC3000:   x;y;theta;result;   e.g. 12.500;30.200;45.000;OK; Python 3.8+, standard library only.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `log` | [46–49](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/python/fake_camera.py#L46-L49) | `(tag, text)` |  |  |  |  |
| **class `FakeCamera`** | [52–239](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/python/fake_camera.py#L52-L239) |  |  |  |  |  |
| `FakeCamera.__init__` | [53–62](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/python/fake_camera.py#L53-L62) | `(args)` |  |  |  |  |
| `FakeCamera.make_result` | [65–73](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/python/fake_camera.py#L65-L73) | `(x=None, y=None, theta=None, result=None)` |  |  |  |  |
| `FakeCamera.send` | [75–88](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/python/fake_camera.py#L75-L88) | `(text, why='manual')` |  |  | `log`, `FakeCamera._drop_locked` |  |
| `FakeCamera._drop_locked` | [90–101](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/python/fake_camera.py#L90-L101) | `()` |  |  |  |  |
| `FakeCamera._attach` | [103–110](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/python/fake_camera.py#L103-L110) | `(conn, peer)` |  |  | `log`, `FakeCamera._drop_locked` |  |
| `FakeCamera.server_loop` | [113–120](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/python/fake_camera.py#L113-L120) | `(server)` |  |  | `log`, `FakeCamera._attach` |  |
| `FakeCamera.client_loop` | [122–138](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/python/fake_camera.py#L122-L138) | `()` |  |  | `log`, `FakeCamera._attach` |  |
| `FakeCamera.reader` | [140–154](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/python/fake_camera.py#L140-L154) | `(conn, peer)` |  |  | `FakeCamera._drop_locked`, `log`, `FakeCamera.make_result` |  |
| `FakeCamera.interval_loop` | [156–163](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/python/fake_camera.py#L156-L163) | `()` |  |  | `FakeCamera.send`, `FakeCamera.make_result` |  |
| `FakeCamera.run` | [166–239](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/python/fake_camera.py#L166-L239) | `()` |  |  | `FakeCamera.make_result`, `FakeCamera.send`, `log`, `FakeCamera._drop_locked` |  |
| `main` | [242–259](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/python/fake_camera.py#L242-L259) | `()` |  |  | `FakeCamera` |  |

#### `python/mqtt_monitor.py`

77 lines · 0 classes, 0 methods, 4 functions · [source at 843a0d6](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/python/mqtt_monitor.py) · agents: [AG07](AG07_Conveyor_Opta_Firmware.md) · status: Tool · implemented

> MQTT monitor: prints every result the Opta publishes, and can publish a test message to check the broker without the Opta.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `make_client` | [25–29](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/python/mqtt_monitor.py#L25-L29) | `()` |  |  |  |  |
| `on_connect` | [32–37](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/python/mqtt_monitor.py#L32-L37) | `(client, userdata, flags, rc)` |  |  |  | `subscribe MQTT_TOPIC` |
| `on_message` | [40–47](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/python/mqtt_monitor.py#L40-L47) | `(client, userdata, msg)` |  |  |  |  |
| `main` | [50–73](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/python/mqtt_monitor.py#L50-L73) | `()` |  |  | `make_client` | `publish MQTT_TOPIC` |

#### `python/tcp_test_client.py`

300 lines · 1 classes, 5 methods, 13 functions · [source at 843a0d6](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/python/tcp_test_client.py) · agents: [AG07](AG07_Conveyor_Opta_Firmware.md) · status: Tool · implemented

> TCP test CLIENT for opta_tcp_server_test.ino (Opta = server, PC = client).


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| **class `Conn`** | [38–80](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/python/tcp_test_client.py#L38-L80) |  |  |  |  |  |
| `Conn.__init__` | [39–44](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/python/tcp_test_client.py#L39-L44) | `(host, port, timeout=3.0)` |  |  |  |  |
| `Conn.send_line` | [46–47](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/python/tcp_test_client.py#L46-L47) | `(text, terminator='\r\n')` |  |  |  |  |
| `Conn.read_line` | [49–64](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/python/tcp_test_client.py#L49-L64) | `(timeout)` |  |  |  |  |
| `Conn.read_reply` | [66–74](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/python/tcp_test_client.py#L66-L74) | `(timeout)` |  |  | `Conn.read_line` |  |
| `Conn.close` | [76–80](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/python/tcp_test_client.py#L76-L80) | `()` |  |  |  |  |
| `diagnose` | [83–91](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/python/tcp_test_client.py#L83-L91) | `(host, port, exc)` |  |  |  |  |
| `stats` | [94–99](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/python/tcp_test_client.py#L94-L99) | `(values)` |  |  |  |  |
| `test_connect` | [102–106](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/python/tcp_test_client.py#L102-L106) | `(a)` |  |  | `Conn` |  |
| `test_ping` | [109–120](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/python/tcp_test_client.py#L109-L120) | `(a)` |  |  | `Conn`, `stats` |  |
| `test_echo` | [123–135](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/python/tcp_test_client.py#L123-L135) | `(a)` |  |  | `Conn` |  |
| `test_parse` | [138–154](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/python/tcp_test_client.py#L138-L154) | `(a)` |  |  | `Conn` |  |
| `test_burst` | [157–170](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/python/tcp_test_client.py#L157-L170) | `(a)` |  |  | `Conn` |  |
| `test_led` | [173–181](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/python/tcp_test_client.py#L173-L181) | `(a)` |  |  | `Conn` |  |
| `test_reconnect` | [184–198](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/python/tcp_test_client.py#L184-L198) | `(a)` |  |  | `Conn`, `stats` |  |
| `test_info` | [201–206](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/python/tcp_test_client.py#L201-L206) | `(a)` |  |  | `Conn` |  |
| `test_soak` | [209–237](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/python/tcp_test_client.py#L209-L237) | `(a)` |  |  | `Conn`, `stats` |  |
| `listen` | [246–260](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/python/tcp_test_client.py#L246-L260) | `(a)` |  |  | `Conn`, `diagnose` |  |
| `main` | [263–296](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/python/tcp_test_client.py#L263-L296) | `()` |  |  | `listen`, `diagnose` |  |

#### `python/tcp_test_server.py`

345 lines · 2 classes, 7 methods, 12 functions · [source at 843a0d6](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/python/tcp_test_server.py) · agents: [AG07](AG07_Conveyor_Opta_Firmware.md) · status: Tool · implemented

> TCP test SERVER for opta_tcp_client_test.ino (Opta = TCP client, like with the camera).


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| **class `Link`** | [44–90](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/python/tcp_test_server.py#L44-L90) |  |  | One accepted connection from the Opta, with line reading. |  |  |
| `Link.__init__` | [47–50](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/python/tcp_test_server.py#L47-L50) | `(conn, peer)` |  |  |  |  |
| `Link.send_line` | [52–53](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/python/tcp_test_server.py#L52-L53) | `(text, terminator='\r\n')` |  |  |  |  |
| `Link.read_line` | [55–70](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/python/tcp_test_server.py#L55-L70) | `(timeout)` |  |  |  |  |
| `Link.read_reply` | [72–80](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/python/tcp_test_server.py#L72-L80) | `(timeout)` |  |  | `Link.read_line` |  |
| `Link.close` | [82–90](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/python/tcp_test_server.py#L82-L90) | `()` |  |  |  |  |
| **class `Server`** | [93–112](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/python/tcp_test_server.py#L93-L112) |  |  |  |  |  |
| `Server.__init__` | [94–101](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/python/tcp_test_server.py#L94-L101) | `(args)` |  |  |  |  |
| `Server.wait_for_opta` | [103–112](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/python/tcp_test_server.py#L103-L112) | `(timeout)` |  |  | `Link` |  |
| `stats` | [115–120](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/python/tcp_test_server.py#L115-L120) | `(values)` |  |  |  |  |
| `test_hello` | [124–126](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/python/tcp_test_server.py#L124-L126) | `(srv, args)` |  |  |  |  |
| `test_ping` | [129–138](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/python/tcp_test_server.py#L129-L138) | `(srv, args)` |  |  | `stats` |  |
| `test_echo` | [141–155](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/python/tcp_test_server.py#L141-L155) | `(srv, args)` |  |  |  |  |
| `test_parse` | [168–176](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/python/tcp_test_server.py#L168-L176) | `(srv, args)` |  |  |  |  |
| `test_burst` | [179–192](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/python/tcp_test_server.py#L179-L192) | `(srv, args)` |  |  |  |  |
| `test_led` | [195–201](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/python/tcp_test_server.py#L195-L201) | `(srv, args)` |  |  |  |  |
| `test_info` | [204–207](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/python/tcp_test_server.py#L204-L207) | `(srv, args)` |  |  |  |  |
| `test_reconnect` | [210–224](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/python/tcp_test_server.py#L210-L224) | `(srv, args)` |  |  | `stats` |  |
| `test_soak` | [227–253](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/python/tcp_test_server.py#L227-L253) | `(srv, args)` |  |  | `stats` |  |
| `console` | [264–286](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/python/tcp_test_server.py#L264-L286) | `(srv)` |  |  |  |  |
| `main` | [289–341](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/python/tcp_test_server.py#L289-L341) | `()` |  |  | `Server`, `console` |  |
<!-- END GENERATED -->

## C. Execution workflow

1. **Power-up.**
   - `setup()` configures the I/O, Ethernet (static IP) and the camera thread, plus the MQTT thread when `USE_MQTT` is set.
   - The drive gets 3 s and the camera 45 s of grace before warnings.
2. **Idle.** The belt is stopped and the green lamp is on.
3. **Cycle.** See the state machine. In `TRIGGER_NONE` mode (the default on `main`) the camera triggers itself. In `TRIGGER_TCP` mode the Opta sends `start` after settling; the README recommends this mode.
4. **Result.** The result is published as `{"x","y","theta","result","valid","cycle","raw"}` on `autonomous/product/Transformation`. Without a network, results queue in RAM: up to 16, then the oldest is dropped.
5. **Faults.** The motor stops, the alarm turns on, and the system waits for RESET from serial or the I6 button.
6. **Commands.** `STATUS` prints the state, warnings and counters; `SIM <msg>` injects a camera message; `TRIG` triggers manually.

## D. Communication

| Interface | Direction | Details |
|---|---|---|
| TCP camera link, port 8000 | client or server | Inbound: `x;y;theta;result;` per inspection. Outbound: `start` (TCP trigger) and, from FW 3.1 on the branch, `switch <product>` expecting `ok`. Keep-alive 3 s idle + 9 × 1 s. |
| MQTT, Wi-Fi (`MQTT_USE_ETHERNET = false`) | publish | Topic `autonomous/product/Transformation`, QoS 0, not retained, client id `opta-conveyor`, keep-alive 15 s, payload ≤ 256 bytes |
| Digital I/O | in/out | see the electrical table |
| Serial, 115200 baud ([L1199](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino#L1199)) | command console | commands above |

Example messages, from the driver docstring:

```json
{"x":12.500,"y":30.200,"theta":45.000,"result":"OK","valid":true,"cycle":5,"raw":"12.5;30.2;45.0;OK;"}
{"x":null,"y":null,"theta":null,"result":"NG","valid":false,"cycle":7,"raw":"garbage"}
```

**Not implemented.** The sketch has no subscriber for `conveyor/command`, which the CRA publishes, so those commands are advisory only. It also has no `age_ms` field and no output to the robot for "part at S3".

## E. Commands

Run the Python tools in the conveyor_agent checkout. The `.ino` files are uploaded with the Arduino IDE (the Opta board package).

| Purpose | Command | Source / verification |
|---|---|---|
| Install the Python tools | `pip install -r python/requirements.txt` | README L193 `FROM-DOCS` |
| Fake SC3000 when the camera is the TCP server (Opta client sketch; the PC takes the camera's address) | `python python/fake_camera.py --mode server` | README L170 `FROM-DOCS` |
| Fake SC3000 when the camera is the TCP client | `python python/fake_camera.py --mode client --host <Opta address>` | README L173 `FROM-DOCS` |
| TCP link test (Opta = server sketch) | `python python/tcp_test_client.py --host <Opta address>` | README L152 `FROM-DOCS` `NEEDS-HW` |
| TCP link test (Opta = client sketch) | `python python/tcp_test_server.py` | README L159 `FROM-DOCS` `NEEDS-HW` |
| Watch published results | `python python/mqtt_monitor.py` · `python python/mqtt_monitor.py --test` (also sends one fake result) | README L194–195 `FROM-DOCS` (script has hard-coded credentials) |
| Help of the bench tools | `python python/fake_camera.py --help` · `tcp_test_client.py --help` · `tcp_test_server.py --help` | `conv-*-help` checks `VERIFIED` |
| Serial console | Arduino IDE Serial Monitor: `STATUS`, `RESET`, `STOP`, `SIM 12.5;30.2;45.0;OK;`, `TRIG`, `VERSION`, `HELP` | `processCommand` `FROM-DOCS` `NEEDS-HW` |
| Host simulation of the sequence | `sh test/host_sim/run.sh` (**branch `claude/multi-product-switch-v1citz` only**) | KB 08 (ALL PASSED, client and server) `FROM-DOCS` |

## Status, limitations and open points

- **Main-branch defects.**
  - `USE_MQTT = false` is committed in the server sketch (known issue 3).
  - An old broker address appears in the `main` sketch and README (issue 4); everything else uses the site broker (address in `.env`).
- **Credentials in source.** Wi-Fi and MQTT credentials are committed in the sketches. Rotate them and move them to an uncommitted `secrets.h` (roadmap A5).
- **On-site work still needed.**
  - ATV12 `dEC` of 0.2–0.5 s (keep `SETTLE_MS` greater than `dEC`).
  - Measure the S2→S3 time.
  - Confirm that the Opta Wi-Fi reaches the broker.
  - Wire the safety circuit.
- **FW 3.1 not merged.** The multi-product program switch on the branch must be merged together with TSA PR #2, after the fail-open issue is fixed (roadmap B2, B3).
