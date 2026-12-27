# Function reference: robot_scheduler

> **Generated** by `tools/gen_reference.py`. Do not edit by hand; run the generator again instead.  
> Source: [`raghulrajg/robot_scheduler`](https://github.com/raghulrajg/robot_scheduler) branch `main` at commit [`87a9610`](https://github.com/raghulrajg/robot_scheduler/tree/87a96102745dddee7678a397c6c6f596bf2bd578) (2026-10-13).  
> 3 source files · 496 lines · 11 classes · 23 methods · 0 functions. Line links open the exact lines on GitHub at that commit.

How to read the tables: **Inputs** is the call signature without `self` (default values that look like secrets are shown as `…`). **Output** is the return annotation, empty when the code has none. **Calls in this repository** lists functions of the same repository that the body calls (static analysis; dynamic calls are not seen). **MQTT** lists `publish`/`subscribe` calls in the body with their topic expression. Test files are listed compactly.

## Files

- [`lib/main.dart`](#libmaindart) (117 lines)
- [`lib/screens.dart`](#libscreensdart) (349 lines)
- [`test/widget_test.dart`](#testwidget_testdart) (30 lines)

## `lib/main.dart`

117 lines · 3 classes, 3 methods, 0 functions · [source at 87a9610](https://github.com/raghulrajg/robot_scheduler/blob/87a96102745dddee7678a397c6c6f596bf2bd578/lib/main.dart) · agents: [AG17](../../03_Agent_Documentation/Individual_Agent_Manuals/AG17_Operator_Mobile_App.md) · status: Implemented · no automated test


| Symbol | Lines | Inputs | Output | Purpose (from the docstring) | Calls in this repository | MQTT |
|---|---|---|---|---|---|---|
| **class `MockDatabase`** | [19](https://github.com/raghulrajg/robot_scheduler/blob/87a96102745dddee7678a397c6c6f596bf2bd578/lib/main.dart#L19) |  |  |  |  |  |
| `MockDatabase.init` | [30](https://github.com/raghulrajg/robot_scheduler/blob/87a96102745dddee7678a397c6c6f596bf2bd578/lib/main.dart#L30) | `()` |  | 1. Initialize from local storage |  |  |
| `MockDatabase.saveUser` | [47](https://github.com/raghulrajg/robot_scheduler/blob/87a96102745dddee7678a397c6c6f596bf2bd578/lib/main.dart#L47) | `(String username, Map<String, String> userData)` |  | 2. Save user to disk dynamically |  |  |
| **class `MqttConfig`** | [59](https://github.com/raghulrajg/robot_scheduler/blob/87a96102745dddee7678a397c6c6f596bf2bd578/lib/main.dart#L59) |  |  | Replaces the old rosbridge WebSocket setup (ws://&lt;ip&gt;:9090 with rosbridge "op": "advertise"/"publish" envelopes). |  |  |
| **class `RobotFleetApp`** | [67](https://github.com/raghulrajg/robot_scheduler/blob/87a96102745dddee7678a397c6c6f596bf2bd578/lib/main.dart#L67) | bases: StatelessWidget |  |  |  |  |
| `RobotFleetApp.build` | [74](https://github.com/raghulrajg/robot_scheduler/blob/87a96102745dddee7678a397c6c6f596bf2bd578/lib/main.dart#L74) | `(BuildContext context)` |  |  |  |  |

## `lib/screens.dart`

349 lines · 8 classes, 20 methods, 0 functions · [source at 87a9610](https://github.com/raghulrajg/robot_scheduler/blob/87a96102745dddee7678a397c6c6f596bf2bd578/lib/screens.dart) · agents: [AG17](../../03_Agent_Documentation/Individual_Agent_Manuals/AG17_Operator_Mobile_App.md) · status: Implemented · no automated test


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

## `test/widget_test.dart`

30 lines · 0 classes, 0 methods, 0 functions · [source at 87a9610](https://github.com/raghulrajg/robot_scheduler/blob/87a96102745dddee7678a397c6c6f596bf2bd578/test/widget_test.dart) · agents: [AG17](../../03_Agent_Documentation/Individual_Agent_Manuals/AG17_Operator_Mobile_App.md) · status: Implemented · no automated test

> This is a basic Flutter widget test. To perform an interaction with a widget in your test, use the WidgetTester utility in the flutter_test package. For example, you can send tap and scroll gestures. You can also use WidgetTester to find child widgets in the widget tree, read text, and verify that the values of widget properties are correct.


*No functions or classes (module-level code only).*
