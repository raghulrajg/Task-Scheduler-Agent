# AG17 — Operator mobile/desktop app (`robot_scheduler`, Flutter)

| Item | Value |
|---|---|
| Kind | Human-machine interface: a Flutter app that sends a natural-language prompt to the cell over MQTT. Send-only. |
| Repository · files | robot_scheduler @ `87a9610` (main): [`lib/main.dart`](https://github.com/raghulrajg/robot_scheduler/blob/87a96102745dddee7678a397c6c6f596bf2bd578/lib/main.dart) (116 lines: app, local user store, `MqttConfig`), [`lib/screens.dart`](https://github.com/raghulrajg/robot_scheduler/blob/87a96102745dddee7678a397c6c6f596bf2bd578/lib/screens.dart) (348 lines: Login, Sign-up, TOTP authorisation, Scheduler screen), [`pubspec.yaml`](https://github.com/raghulrajg/robot_scheduler/blob/87a96102745dddee7678a397c6c6f596bf2bd578/pubspec.yaml) (`mqtt_client ^10.0.0`, `otp ^3.2.0`, `shared_preferences ^2.5.5`). Platform folders for Android, iOS and Windows. The README is the Flutter template. |
| Status | `IMPLEMENTED` `UNTESTED`: it was **not built or run** in this documentation pass (no Flutter SDK, no device). Branch `claude/multi-product-switch-v1citz` is not merged. |

> **Credential notice.** `lib/main.dart` hard-codes the broker connection settings in `MqttConfig` and a TOTP admin secret (`MockDatabase.adminSecretKey`, L24). Their values are not reproduced here. Anything compiled into an app can be extracted from it; move these out of the source (see the [Maintenance guide](../../11_Developer_Reference/Maintenance_Guide.md)).

## A. Overview

```mermaid
flowchart LR
    classDef impl fill:#e6f4ea,stroke:#1e7b34,color:#0b3d1a
    classDef partial fill:#fff4e0,stroke:#b26a00,color:#4a2c00
    classDef ext fill:#e3eefc,stroke:#1c4fa0,color:#0d2a5c
    classDef store fill:#fffbe6,stroke:#8a7a00,color:#3d3600
    L["LoginScreen"]:::impl --> SCH["SchedulerScreen<br/>text field + Send"]:::impl
    L --> SU["SignUpScreen"]:::impl --> TOTP["TotpVerificationScreen<br/>admin TOTP (SHA-1, ±30 s)"]:::partial
    SU --> DB[("SharedPreferences<br/>'operator_users'")]:::store
    L --> DB
    SCH -->|"MQTT TCP 1883, QoS 1<br/>hmi/user_prompt (plain text)"| BR["broker"]:::ext
    BR --> RA["reasoning agent (AG01) or CRA (AG08)"]:::ext
```

*Figure: App screens and its single MQTT output.*

- **Login and sign-up are local**: operator accounts are stored on the device in `SharedPreferences` under `operator_users` ([`MockDatabase`](https://github.com/raghulrajg/robot_scheduler/blob/87a96102745dddee7678a397c6c6f596bf2bd578/lib/main.dart#L19-L27)). A new account needs an admin TOTP code that is checked against the current, previous and next 30-second window ([screens L150–157](https://github.com/raghulrajg/robot_scheduler/blob/87a96102745dddee7678a397c6c6f596bf2bd578/lib/screens.dart#L150-L157)). This is a convenience gate, not server-side authentication.
- **Sending**: the Scheduler screen publishes the text as **plain text** on `hmi/user_prompt` at QoS 1 (at least once) ([screens L279–290](https://github.com/raghulrajg/robot_scheduler/blob/87a96102745dddee7678a397c6c6f596bf2bd578/lib/screens.dart#L279-L290)). This matches the reasoning agent and the CRA. The app replaced an older rosbridge WebSocket (`ws://<ip>:9090`) design ([main L54–58](https://github.com/raghulrajg/robot_scheduler/blob/87a96102745dddee7678a397c6c6f596bf2bd578/lib/main.dart#L54-L58)).

## B. Source mapping

| Element | Purpose |
|---|---|
| [`MockDatabase`](https://github.com/raghulrajg/robot_scheduler/blob/87a96102745dddee7678a397c6c6f596bf2bd578/lib/main.dart#L19) | Local operator store (`_storageKey = 'operator_users'`) |
| [`MqttConfig`](https://github.com/raghulrajg/robot_scheduler/blob/87a96102745dddee7678a397c6c6f596bf2bd578/lib/main.dart#L59-L65) | Broker port 1883, `promptTopic = "hmi/user_prompt"` (host and credentials hard-coded; values withheld) |
| [`RobotFleetApp`](https://github.com/raghulrajg/robot_scheduler/blob/87a96102745dddee7678a397c6c6f596bf2bd578/lib/main.dart#L67) | App root |
| [`LoginScreen`](https://github.com/raghulrajg/robot_scheduler/blob/87a96102745dddee7678a397c6c6f596bf2bd578/lib/screens.dart#L10), [`SignUpScreen`](https://github.com/raghulrajg/robot_scheduler/blob/87a96102745dddee7678a397c6c6f596bf2bd578/lib/screens.dart#L73), [`TotpVerificationScreen`](https://github.com/raghulrajg/robot_scheduler/blob/87a96102745dddee7678a397c6c6f596bf2bd578/lib/screens.dart#L140) | Account screens |
| [`SchedulerScreen`](https://github.com/raghulrajg/robot_scheduler/blob/87a96102745dddee7678a397c6c6f596bf2bd578/lib/screens.dart#L215): [`_connectToBroker`](https://github.com/raghulrajg/robot_scheduler/blob/87a96102745dddee7678a397c6c6f596bf2bd578/lib/screens.dart#L232), [`_onDisconnected`](https://github.com/raghulrajg/robot_scheduler/blob/87a96102745dddee7678a397c6c6f596bf2bd578/lib/screens.dart#L274), [`_sendCommand`](https://github.com/raghulrajg/robot_scheduler/blob/87a96102745dddee7678a397c6c6f596bf2bd578/lib/screens.dart#L279), [`_logout`](https://github.com/raghulrajg/robot_scheduler/blob/87a96102745dddee7678a397c6c6f596bf2bd578/lib/screens.dart#L292) | Connection (client id `flutter_operator_<ms>`, keep-alive 60 s, auto-reconnect, clean start) and sending |

<!-- BEGIN GENERATED: functions APP:lib/*.dart -->
#### `lib/main.dart`

117 lines · 3 classes, 3 methods, 0 functions · [source at 87a9610](https://github.com/raghulrajg/robot_scheduler/blob/87a96102745dddee7678a397c6c6f596bf2bd578/lib/main.dart) · agents: [AG17](AG17_Operator_Mobile_App.md) · status: Implemented · no automated test


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| **class `MockDatabase`** | [19](https://github.com/raghulrajg/robot_scheduler/blob/87a96102745dddee7678a397c6c6f596bf2bd578/lib/main.dart#L19) |  |  |  |  |  |
| `MockDatabase.init` | [30](https://github.com/raghulrajg/robot_scheduler/blob/87a96102745dddee7678a397c6c6f596bf2bd578/lib/main.dart#L30) | `()` |  | 1. Initialize from local storage |  |  |
| `MockDatabase.saveUser` | [47](https://github.com/raghulrajg/robot_scheduler/blob/87a96102745dddee7678a397c6c6f596bf2bd578/lib/main.dart#L47) | `(String username, Map<String, String> userData)` |  | 2. Save user to disk dynamically |  |  |
| **class `MqttConfig`** | [59](https://github.com/raghulrajg/robot_scheduler/blob/87a96102745dddee7678a397c6c6f596bf2bd578/lib/main.dart#L59) |  |  | Replaces the old rosbridge WebSocket setup (ws://&lt;ip&gt;:9090 with rosbridge "op": "advertise"/"publish" envelopes). |  |  |
| **class `RobotFleetApp`** | [67](https://github.com/raghulrajg/robot_scheduler/blob/87a96102745dddee7678a397c6c6f596bf2bd578/lib/main.dart#L67) | bases: StatelessWidget |  |  |  |  |
| `RobotFleetApp.build` | [74](https://github.com/raghulrajg/robot_scheduler/blob/87a96102745dddee7678a397c6c6f596bf2bd578/lib/main.dart#L74) | `(BuildContext context)` |  |  |  |  |

#### `lib/screens.dart`

349 lines · 8 classes, 20 methods, 0 functions · [source at 87a9610](https://github.com/raghulrajg/robot_scheduler/blob/87a96102745dddee7678a397c6c6f596bf2bd578/lib/screens.dart) · agents: [AG17](AG17_Operator_Mobile_App.md) · status: Implemented · no automated test


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| **class `LoginScreen`** | [10](https://github.com/raghulrajg/robot_scheduler/blob/87a96102745dddee7678a397c6c6f596bf2bd578/lib/screens.dart#L10) | bases: StatefulWidget |  | 1. OPERATOR LOGIN SCREEN |  |  |
| `LoginScreen.createState` | [13](https://github.com/raghulrajg/robot_scheduler/blob/87a96102745dddee7678a397c6c6f596bf2bd578/lib/screens.dart#L13) | `()` |  |  |  |  |
| **class `_LoginScreenState`** | [16](https://github.com/raghulrajg/robot_scheduler/blob/87a96102745dddee7678a397c6c6f596bf2bd578/lib/screens.dart#L16) | bases: State&lt;LoginScreen&gt; |  |  |  |  |
| `_LoginScreenState._login` | [20](https://github.com/raghulrajg/robot_scheduler/blob/87a96102745dddee7678a397c6c6f596bf2bd578/lib/screens.dart#L20) | `()` |  |  |  |  |
| `_LoginScreenState.dispose` | [32](https://github.com/raghulrajg/robot_scheduler/blob/87a96102745dddee7678a397c6c6f596bf2bd578/lib/screens.dart#L32) | `()` |  |  |  |  |
| `_LoginScreenState.build` | [39](https://github.com/raghulrajg/robot_scheduler/blob/87a96102745dddee7678a397c6c6f596bf2bd578/lib/screens.dart#L39) | `(BuildContext context)` |  |  |  |  |
| **class `SignUpScreen`** | [73](https://github.com/raghulrajg/robot_scheduler/blob/87a96102745dddee7678a397c6c6f596bf2bd578/lib/screens.dart#L73) | bases: StatefulWidget |  | 2. NEW OPERATOR SIGN UP SCREEN |  |  |
| `SignUpScreen.createState` | [76](https://github.com/raghulrajg/robot_scheduler/blob/87a96102745dddee7678a397c6c6f596bf2bd578/lib/screens.dart#L76) | `()` |  |  |  |  |
| **class `_SignUpScreenState`** | [79](https://github.com/raghulrajg/robot_scheduler/blob/87a96102745dddee7678a397c6c6f596bf2bd578/lib/screens.dart#L79) | bases: State&lt;SignUpScreen&gt; |  |  |  |  |
| `_SignUpScreenState._verifyAndProceed` | [85](https://github.com/raghulrajg/robot_scheduler/blob/87a96102745dddee7678a397c6c6f596bf2bd578/lib/screens.dart#L85) | `()` |  |  |  |  |
| `_SignUpScreenState.dispose` | [103](https://github.com/raghulrajg/robot_scheduler/blob/87a96102745dddee7678a397c6c6f596bf2bd578/lib/screens.dart#L103) | `()` |  |  |  |  |
| `_SignUpScreenState.build` | [112](https://github.com/raghulrajg/robot_scheduler/blob/87a96102745dddee7678a397c6c6f596bf2bd578/lib/screens.dart#L112) | `(BuildContext context)` |  |  |  |  |
| **class `TotpVerificationScreen`** | [140](https://github.com/raghulrajg/robot_scheduler/blob/87a96102745dddee7678a397c6c6f596bf2bd578/lib/screens.dart#L140) | bases: StatefulWidget |  | 3. ADMIN TOTP AUTHORIZATION SCREEN |  |  |
| `TotpVerificationScreen.createState` | [144](https://github.com/raghulrajg/robot_scheduler/blob/87a96102745dddee7678a397c6c6f596bf2bd578/lib/screens.dart#L144) | `()` |  |  |  |  |
| **class `_TotpVerificationScreenState`** | [147](https://github.com/raghulrajg/robot_scheduler/blob/87a96102745dddee7678a397c6c6f596bf2bd578/lib/screens.dart#L147) | bases: State&lt;TotpVerificationScreen&gt; |  |  |  |  |
| `_TotpVerificationScreenState._authorizeAccount` | [150](https://github.com/raghulrajg/robot_scheduler/blob/87a96102745dddee7678a397c6c6f596bf2bd578/lib/screens.dart#L150) | `()` |  |  |  |  |
| `_TotpVerificationScreenState.dispose` | [176](https://github.com/raghulrajg/robot_scheduler/blob/87a96102745dddee7678a397c6c6f596bf2bd578/lib/screens.dart#L176) | `()` |  |  |  |  |
| `_TotpVerificationScreenState.build` | [182](https://github.com/raghulrajg/robot_scheduler/blob/87a96102745dddee7678a397c6c6f596bf2bd578/lib/screens.dart#L182) | `(BuildContext context)` |  |  |  |  |
| **class `SchedulerScreen`** | [215](https://github.com/raghulrajg/robot_scheduler/blob/87a96102745dddee7678a397c6c6f596bf2bd578/lib/screens.dart#L215) | bases: StatefulWidget |  | 4. FLEET COMMAND DASHBOARD (MQTT) |  |  |
| `SchedulerScreen.createState` | [218](https://github.com/raghulrajg/robot_scheduler/blob/87a96102745dddee7678a397c6c6f596bf2bd578/lib/screens.dart#L218) | `()` |  |  |  |  |
| **class `_SchedulerScreenState`** | [221](https://github.com/raghulrajg/robot_scheduler/blob/87a96102745dddee7678a397c6c6f596bf2bd578/lib/screens.dart#L221) | bases: State&lt;SchedulerScreen&gt; |  |  |  |  |
| `_SchedulerScreenState.initState` | [227](https://github.com/raghulrajg/robot_scheduler/blob/87a96102745dddee7678a397c6c6f596bf2bd578/lib/screens.dart#L227) | `()` |  |  |  |  |
| `_SchedulerScreenState._connectToBroker` | [232](https://github.com/raghulrajg/robot_scheduler/blob/87a96102745dddee7678a397c6c6f596bf2bd578/lib/screens.dart#L232) | `()` |  |  |  |  |
| `_SchedulerScreenState._onDisconnected` | [274](https://github.com/raghulrajg/robot_scheduler/blob/87a96102745dddee7678a397c6c6f596bf2bd578/lib/screens.dart#L274) | `()` |  |  |  |  |
| `_SchedulerScreenState._sendCommand` | [279](https://github.com/raghulrajg/robot_scheduler/blob/87a96102745dddee7678a397c6c6f596bf2bd578/lib/screens.dart#L279) | `()` |  |  |  |  |
| `_SchedulerScreenState._logout` | [292](https://github.com/raghulrajg/robot_scheduler/blob/87a96102745dddee7678a397c6c6f596bf2bd578/lib/screens.dart#L292) | `()` |  |  |  |  |
| `_SchedulerScreenState.build` | [298](https://github.com/raghulrajg/robot_scheduler/blob/87a96102745dddee7678a397c6c6f596bf2bd578/lib/screens.dart#L298) | `(BuildContext context)` |  |  |  |  |
| `_SchedulerScreenState.dispose` | [344](https://github.com/raghulrajg/robot_scheduler/blob/87a96102745dddee7678a397c6c6f596bf2bd578/lib/screens.dart#L344) | `()` |  |  |  |  |
<!-- END GENERATED -->

## C–D. Workflow and communication

Login → Scheduler screen → connect to the broker → type a need → **Send** → "Command Sent" message. The app subscribes to nothing, so it shows **no reply, no plan and no progress**.

> **Consequence (code reading).** With `REQUIRE_CONFIRMATION=1` (the value in the simulation examples and Compose file), the reasoning agent waits for a confirmation on `hmi/confirm` that this app cannot send. Use the web GUI or `fleetctl` to confirm, or run with confirmation off. The plain-TCP connection has no TLS.

## E. Commands

The standard Flutter commands apply; none was run here. The repository README is the unmodified Flutter template and documents no command, so these are tagged `FROM-CONFIG` (standard Flutter commands for the project's `pubspec.yaml`).

| Purpose | Command (in `robot_scheduler`) | Tag |
|---|---|---|
| Fetch packages | `flutter pub get` | `FROM-CONFIG` |
| Run on a connected device | `flutter run` | `FROM-CONFIG` `NEEDS-HW` (a phone or desktop) |
| Build Android APK | `flutter build apk` | `FROM-CONFIG` |
| Build Windows | `flutter build windows` | `FROM-CONFIG` `WINDOWS-UNTESTED` |
| Watch what it sends | `mosquitto_sub -h <broker> -t hmi/user_prompt -v` | `FROM-CONFIG` |

## Limitations

- Never built or run in this pass; behaviour is documented from the source only.
- Send-only: no feedback or confirmation path.
- Hard-coded broker settings and TOTP secret in the source.
