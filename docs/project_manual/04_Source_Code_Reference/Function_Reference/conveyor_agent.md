# Function reference: conveyor_agent

> **Generated** by `tools/gen_reference.py`. Do not edit by hand; run the generator again instead.  
> Source: [`raghulrajg/conveyor_agent`](https://github.com/raghulrajg/conveyor_agent) branch `main` at commit [`843a0d6`](https://github.com/raghulrajg/conveyor_agent/tree/843a0d6a7ec60c282dba906b2ffc4b2aa322a988) (2026-10-12).  
> 8 source files · 4,169 lines · 4 classes · 22 methods · 141 functions. Line links open the exact lines on GitHub at that commit.

How to read the tables: **Inputs** is the call signature without `self` (default values that look like secrets are shown as `…`). **Output** is the return annotation, empty when the code has none. **Calls in this repository** lists functions of the same repository that the body calls (static analysis; dynamic calls are not seen). **MQTT** lists `publish`/`subscribe` calls in the body with their topic expression. Test files are listed compactly.

## Files

- [`arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino`](#arduinoopta_deploy_tcp_client_mqttopta_deploy_tcp_client_mqttino) (1270 lines)
- [`arduino/opta_deploy_tcp_server_mqtt/opta_deploy_tcp_server_mqtt.ino`](#arduinoopta_deploy_tcp_server_mqttopta_deploy_tcp_server_mqttino) (1270 lines)
- [`arduino/opta_tcp_client_test/opta_tcp_client_test.ino`](#arduinoopta_tcp_client_testopta_tcp_client_testino) (319 lines)
- [`arduino/opta_tcp_server_test/opta_tcp_server_test.ino`](#arduinoopta_tcp_server_testopta_tcp_server_testino) (325 lines)
- [`python/fake_camera.py`](#pythonfake_camerapy) (263 lines)
- [`python/mqtt_monitor.py`](#pythonmqtt_monitorpy) (77 lines)
- [`python/tcp_test_client.py`](#pythontcp_test_clientpy) (300 lines)
- [`python/tcp_test_server.py`](#pythontcp_test_serverpy) (345 lines)

## `arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino`

1270 lines · 0 classes, 0 methods, 45 functions · [source at 843a0d6](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_client_mqtt/opta_deploy_tcp_client_mqtt.ino) · agents: [AG07](../../03_Agent_Documentation/Individual_Agent_Manuals/AG07_Conveyor_Opta_Firmware.md) · status: Implemented · needs hardware validation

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

## `arduino/opta_deploy_tcp_server_mqtt/opta_deploy_tcp_server_mqtt.ino`

1270 lines · 0 classes, 0 methods, 45 functions · [source at 843a0d6](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_server_mqtt/opta_deploy_tcp_server_mqtt.ino) · agents: [AG07](../../03_Agent_Documentation/Individual_Agent_Manuals/AG07_Conveyor_Opta_Firmware.md) · status: Implemented · needs hardware validation

> CONVEYOR INSPECTION CONTROLLER + MQTT  -  Arduino Opta WiFi (AFX00002, M7) DEPLOY: Opta = TCP SERVER (camera = TCP client)  +  MQTT client Hardware - Arduino Opta WiFi - Hikrobot SC3000 vision sensor on Ethernet (TCP) - 3 x industrial proximity sensors, 24 V PNP, normally-open - Schneider ATV12H037M2 drive, 2-wire control, speed from AI1 Camera data (one message per inspection) x;y;theta;result;        e.g.  12.5;30.2;45.0;OK; - ',' is accepted instead of ';', the trailing separator and CR/LF are optional. result = OK / NG (also PASS / FAIL / 1 / 0, see OK_WORDS NG_WORDS). Anything that is no…


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `initInput` | [380–391](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_server_mqtt/opta_deploy_tcp_server_mqtt.ino#L380-L391) | `(DebouncedInput& in, uint8_t pin, bool activeHigh, unsigned long debounceMs, unsigned long now)` | `void` |  |  |  |
| `updateInput` | [393–405](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_server_mqtt/opta_deploy_tcp_server_mqtt.ino#L393-L405) | `(DebouncedInput& in, unsigned long now)` | `void` |  |  |  |
| `sensorStableFor` | [407–409](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_server_mqtt/opta_deploy_tcp_server_mqtt.ino#L407-L409) | `(const DebouncedInput& in, unsigned long ms, unsigned long now)` | `bool` |  |  |  |
| `sensorClearFor` | [411–413](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_server_mqtt/opta_deploy_tcp_server_mqtt.ino#L411-L413) | `(const DebouncedInput& in, unsigned long ms, unsigned long now)` | `bool` |  |  |  |
| `enterState` | [416–439](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_server_mqtt/opta_deploy_tcp_server_mqtt.ino#L416-L439) | `(State s, const char* reason)` | `void` |  |  |  |
| `raiseFault` | [441–447](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_server_mqtt/opta_deploy_tcp_server_mqtt.ino#L441-L447) | `(Fault f, const char* detail)` | `void` |  |  |  |
| `requestReset` | [449–465](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_server_mqtt/opta_deploy_tcp_server_mqtt.ino#L449-L465) | `(const char* source, Print& out)` | `void` |  |  |  |
| `requestStop` | [467–473](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_server_mqtt/opta_deploy_tcp_server_mqtt.ino#L467-L473) | `(const char* source, Print& out)` | `void` |  |  |  |
| `runStateMachine` | [475–522](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_server_mqtt/opta_deploy_tcp_server_mqtt.ino#L475-L522) | `(unsigned long now)` | `void` |  |  |  |
| `checkSafetyInputs` | [524–527](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_server_mqtt/opta_deploy_tcp_server_mqtt.ino#L524-L527) | `(unsigned long now)` | `void` |  |  |  |
| `updateMotor` | [530–543](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_server_mqtt/opta_deploy_tcp_server_mqtt.ino#L530-L543) | `(unsigned long now)` | `void` |  |  |  |
| `updateWarnings` | [545–557](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_server_mqtt/opta_deploy_tcp_server_mqtt.ino#L545-L557) | `(unsigned long now)` | `void` |  |  |  |
| `updateIndication` | [559–577](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_server_mqtt/opta_deploy_tcp_server_mqtt.ino#L559-L577) | `(unsigned long now)` | `void` |  |  |  |
| `fireCameraTrigger` | [579–586](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_server_mqtt/opta_deploy_tcp_server_mqtt.ino#L579-L586) | `(const char* source)` | `void` |  |  |  |
| `containsWord` | [589–606](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_server_mqtt/opta_deploy_tcp_server_mqtt.ino#L589-L606) | `(const char* msg, const char* word)` | `bool` |  |  |  |
| `wordInList` | [608–615](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_server_mqtt/opta_deploy_tcp_server_mqtt.ino#L608-L615) | `(const char* w, const char* const* list, size_t n)` | `bool` |  |  |  |
| `parseCameraMessage` | [618–656](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_server_mqtt/opta_deploy_tcp_server_mqtt.ino#L618-L656) | `(const char* msg, CamResult& r)` | `bool` | Parses "x;y;theta;result;" (',' also accepted, trailing separator optional). |  |  |
| `classifyResult` | [658–668](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_server_mqtt/opta_deploy_tcp_server_mqtt.ino#L658-L668) | `(const char* msg, const CamResult& r)` | `ResultClass` |  |  |  |
| `fmtFixed` | [671–676](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_server_mqtt/opta_deploy_tcp_server_mqtt.ino#L671-L676) | `(char* out, size_t size, float v)` | `void` | Formats a float with 3 decimals without relying on printf float support. |  |  |
| `acceptResult` | [678–725](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_server_mqtt/opta_deploy_tcp_server_mqtt.ino#L678-L725) | `(const char* msg, const char* source, unsigned long receivedAt)` | `void` |  |  |  |
| `resetRx` | [728–732](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_server_mqtt/opta_deploy_tcp_server_mqtt.ino#L728-L732) | `(LineRx& rx)` | `void` |  |  |  |
| `takeLine` | [734–740](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_server_mqtt/opta_deploy_tcp_server_mqtt.ino#L734-L740) | `(LineRx& rx, char* out, size_t outSize)` | `void` |  |  |  |
| `feedByte` | [744–760](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_server_mqtt/opta_deploy_tcp_server_mqtt.ino#L744-L760) | `(LineRx& rx, int ch, char* out, size_t outSize, unsigned long now)` | `bool` | Feeds one byte. |  |  |
| `frameTimeout` | [763–769](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_server_mqtt/opta_deploy_tcp_server_mqtt.ino#L763-L769) | `(LineRx& rx, char* out, size_t outSize, unsigned long now)` | `bool` | A message without terminator is complete after RX_FRAME_GAP_MS of silence. |  |  |
| `netPost` | [774–790](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_server_mqtt/opta_deploy_tcp_server_mqtt.ino#L774-L790) | `(NetMsgType type, unsigned long t, const char* fmt, ...)` | `void` | Only this thread touches the camera socket. |  |  |
| `netPop` | [792–800](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_server_mqtt/opta_deploy_tcp_server_mqtt.ino#L792-L800) | `(NetMsg& out)` | `bool` |  |  |  |
| `closeCameraSocket` | [804–811](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_server_mqtt/opta_deploy_tcp_server_mqtt.ino#L804-L811) | `(TCPSocket*& sock, const char* why)` | `void` |  |  |  |
| `configureCameraSocket` | [813–819](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_server_mqtt/opta_deploy_tcp_server_mqtt.ino#L813-L819) | `(TCPSocket* sock)` | `void` |  |  |  |
| `cameraTask` | [821–944](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_server_mqtt/opta_deploy_tcp_server_mqtt.ino#L821-L944) | `()` | `void` |  |  |  |
| `cameraConnected` | [946–948](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_server_mqtt/opta_deploy_tcp_server_mqtt.ino#L946-L948) | `()` | `bool` |  |  |  |
| `serviceCamera` | [950–956](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_server_mqtt/opta_deploy_tcp_server_mqtt.ino#L950-L956) | `(unsigned long now)` | `void` |  |  |  |
| `mqttEnqueue` | [961–974](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_server_mqtt/opta_deploy_tcp_server_mqtt.ino#L961-L974) | `(const char* payload)` | `void` | loop() only puts JSON payloads into mqttQ. |  |  |
| `mqttPeek` | [977–983](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_server_mqtt/opta_deploy_tcp_server_mqtt.ino#L977-L983) | `(char* out)` | `bool` | Copies the oldest payload without removing it (removed only after a good publish). |  |  |
| `mqttPopFront` | [985–989](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_server_mqtt/opta_deploy_tcp_server_mqtt.ino#L985-L989) | `()` | `void` |  |  |  |
| `publishResult` | [991–1010](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_server_mqtt/opta_deploy_tcp_server_mqtt.ino#L991-L1010) | `(const CamResult& r, bool isNg, const char* raw)` | `void` |  |  |  |
| `mqttTask` | [1012–1087](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_server_mqtt/opta_deploy_tcp_server_mqtt.ino#L1012-L1087) | `()` | `void` |  |  |  |
| `logEvent` | [1090–1100](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_server_mqtt/opta_deploy_tcp_server_mqtt.ino#L1090-L1100) | `(const char* kind, const char* fmt, ...)` | `void` |  |  |  |
| `serviceSerial` | [1102–1108](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_server_mqtt/opta_deploy_tcp_server_mqtt.ino#L1102-L1108) | `(unsigned long now)` | `void` |  |  |  |
| `checkEthernetLink` | [1110–1118](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_server_mqtt/opta_deploy_tcp_server_mqtt.ino#L1110-L1118) | `(unsigned long now)` | `void` |  |  |  |
| `warningText` | [1120–1128](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_server_mqtt/opta_deploy_tcp_server_mqtt.ino#L1120-L1128) | `(uint8_t w, char* out, size_t size)` | `void` |  |  |  |
| `buildStatus` | [1130–1142](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_server_mqtt/opta_deploy_tcp_server_mqtt.ino#L1130-L1142) | `(char* out, size_t size)` | `void` |  |  |  |
| `printHelp` | [1144–1149](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_server_mqtt/opta_deploy_tcp_server_mqtt.ino#L1144-L1149) | `(Print& out)` | `void` |  |  |  |
| `processCommand` | [1151–1190](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_server_mqtt/opta_deploy_tcp_server_mqtt.ino#L1151-L1190) | `(char* line, Print& out, const char* source)` | `void` |  |  |  |
| `setup` | [1193–1232](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_server_mqtt/opta_deploy_tcp_server_mqtt.ino#L1193-L1232) | `()` | `void` |  |  |  |
| `loop` | [1235–1270](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_deploy_tcp_server_mqtt/opta_deploy_tcp_server_mqtt.ino#L1235-L1270) | `()` | `void` |  |  |  |

## `arduino/opta_tcp_client_test/opta_tcp_client_test.ino`

319 lines · 0 classes, 0 methods, 9 functions · [source at 843a0d6](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_tcp_client_test/opta_tcp_client_test.ino) · agents: [AG07](../../03_Agent_Documentation/Individual_Agent_Manuals/AG07_Conveyor_Opta_Firmware.md) · status: Tool · implemented

> OPTA TCP CLIENT TEST  -  Arduino Opta WiFi (Ethernet port) Pair: python/tcp_test_server.py  (Opta = client, PC = server) The Opta connects as a TCP CLIENT to a TCP server, exactly like it will connect to the Hikrobot camera in the conveyor program. Two ways to use it 1) Link test with the PC PC Ethernet adapter: x.x.x.x / 255.255.0.0 (the camera's IP) PC runs:  python tcp_test_server.py The script runs PING / ECHO / PARSE / burst / reconnect tests. 2) Sniff the real camera Plug in the SC3000, set SNIFF_ONLY = true and upload. The Opta never transmits; it prints every byte the camera sen…


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `parseCam` | [77–108](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_tcp_client_test/opta_tcp_client_test.ino#L77-L108) | `(const char* msg, float* v, char* result, size_t resultSize)` | `bool` | Parses "x;y;theta;result;" (',' also accepted, trailing separator optional). |  |  |
| `fmtFixed` | [110–115](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_tcp_client_test/opta_tcp_client_test.ino#L110-L115) | `(char* out, size_t size, float v)` | `void` |  |  |  |
| `dumpBytes` | [117–134](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_tcp_client_test/opta_tcp_client_test.ino#L117-L134) | `(const uint8_t* data, int n)` | `void` |  |  |  |
| `closeSocket` | [136–145](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_tcp_client_test/opta_tcp_client_test.ino#L136-L145) | `(const char* why)` | `void` |  |  |  |
| `sendLine` | [147–159](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_tcp_client_test/opta_tcp_client_test.ino#L147-L159) | `(const char* text)` | `void` |  |  |  |
| `handleLine` | [161–217](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_tcp_client_test/opta_tcp_client_test.ino#L161-L217) | `(char* msg)` | `void` |  |  |  |
| `tryConnect` | [219–252](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_tcp_client_test/opta_tcp_client_test.ino#L219-L252) | `()` | `void` |  |  |  |
| `setup` | [254–271](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_tcp_client_test/opta_tcp_client_test.ino#L254-L271) | `()` | `void` |  |  |  |
| `loop` | [273–319](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_tcp_client_test/opta_tcp_client_test.ino#L273-L319) | `()` | `void` |  |  |  |

## `arduino/opta_tcp_server_test/opta_tcp_server_test.ino`

325 lines · 0 classes, 0 methods, 11 functions · [source at 843a0d6](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_tcp_server_test/opta_tcp_server_test.ino) · agents: [AG07](../../03_Agent_Documentation/Individual_Agent_Manuals/AG07_Conveyor_Opta_Firmware.md) · status: Tool · implemented

> OPTA TCP SERVER TEST  -  Arduino Opta WiFi (Ethernet port) Pair: python/tcp_test_client.py  (Opta = server, PC = client) - Static IP x.x.x.x / 255.255.0.0, TCP server on port 8000, up to 4 clients at the same time. - Every byte received is printed on the USB Serial Monitor (115200) as text + HEX. - Every received line is forwarded to the other clients as "FROM &lt;ip&gt;:&lt;port&gt; &lt;line&gt;". - Relays are NOT used: safe to run with the motor drive wired. PC Ethernet adapter: x.x.x.x / 255.255.0.0 PC runs:  python tcp_test_client.py --host x.x.x.x Line protocol (text, CR/LF or LF term…


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `parseCam` | [83–114](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_tcp_server_test/opta_tcp_server_test.ino#L83-L114) | `(const char* msg, float* v, char* result, size_t resultSize)` | `bool` | Parses "x;y;theta;result;" (',' also accepted, trailing separator optional). |  |  |
| `fmtFixed` | [116–121](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_tcp_server_test/opta_tcp_server_test.ino#L116-L121) | `(char* out, size_t size, float v)` | `void` |  |  |  |
| `clientCount` | [123–127](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_tcp_server_test/opta_tcp_server_test.ino#L123-L127) | `()` | `uint8_t` |  |  |  |
| `sendTo` | [129–138](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_tcp_server_test/opta_tcp_server_test.ino#L129-L138) | `(uint8_t idx, const char* text)` | `void` |  |  |  |
| `dumpBytes` | [140–158](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_tcp_server_test/opta_tcp_server_test.ino#L140-L158) | `(uint8_t idx, const uint8_t* data, size_t n)` | `void` |  |  |  |
| `closeSlot` | [160–167](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_tcp_server_test/opta_tcp_server_test.ino#L160-L167) | `(uint8_t idx, const char* why)` | `void` |  |  |  |
| `handleLine` | [169–220](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_tcp_server_test/opta_tcp_server_test.ino#L169-L220) | `(uint8_t idx, char* line)` | `void` |  |  |  |
| `acceptClients` | [222–248](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_tcp_server_test/opta_tcp_server_test.ino#L222-L248) | `(unsigned long now)` | `void` |  |  |  |
| `serviceClients` | [250–284](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_tcp_server_test/opta_tcp_server_test.ino#L250-L284) | `(unsigned long now)` | `void` |  |  |  |
| `setup` | [286–305](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_tcp_server_test/opta_tcp_server_test.ino#L286-L305) | `()` | `void` |  |  |  |
| `loop` | [307–325](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/arduino/opta_tcp_server_test/opta_tcp_server_test.ino#L307-L325) | `()` | `void` |  |  |  |

## `python/fake_camera.py`

263 lines · 1 classes, 10 methods, 2 functions · [source at 843a0d6](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/python/fake_camera.py) · agents: [AG07](../../03_Agent_Documentation/Individual_Agent_Manuals/AG07_Conveyor_Opta_Firmware.md) · status: Tool · implemented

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

## `python/mqtt_monitor.py`

77 lines · 0 classes, 0 methods, 4 functions · [source at 843a0d6](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/python/mqtt_monitor.py) · agents: [AG07](../../03_Agent_Documentation/Individual_Agent_Manuals/AG07_Conveyor_Opta_Firmware.md) · status: Tool · implemented

> MQTT monitor: prints every result the Opta publishes, and can publish a test message to check the broker without the Opta.


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| `make_client` | [25–29](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/python/mqtt_monitor.py#L25-L29) | `()` |  |  |  |  |
| `on_connect` | [32–37](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/python/mqtt_monitor.py#L32-L37) | `(client, userdata, flags, rc)` |  |  |  | `subscribe MQTT_TOPIC` |
| `on_message` | [40–47](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/python/mqtt_monitor.py#L40-L47) | `(client, userdata, msg)` |  |  |  |  |
| `main` | [50–73](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/python/mqtt_monitor.py#L50-L73) | `()` |  |  | `make_client` | `publish MQTT_TOPIC` |

## `python/tcp_test_client.py`

300 lines · 1 classes, 5 methods, 13 functions · [source at 843a0d6](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/python/tcp_test_client.py) · agents: [AG07](../../03_Agent_Documentation/Individual_Agent_Manuals/AG07_Conveyor_Opta_Firmware.md) · status: Tool · implemented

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

## `python/tcp_test_server.py`

345 lines · 2 classes, 7 methods, 12 functions · [source at 843a0d6](https://github.com/raghulrajg/conveyor_agent/blob/843a0d6a7ec60c282dba906b2ffc4b2aa322a988/python/tcp_test_server.py) · agents: [AG07](../../03_Agent_Documentation/Individual_Agent_Manuals/AG07_Conveyor_Opta_Firmware.md) · status: Tool · implemented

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
