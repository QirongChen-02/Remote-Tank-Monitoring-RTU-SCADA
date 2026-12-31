# TankWatch | Remote Tank Monitoring & RTU Simulation

TankWatch is a read-only SCADA project for two simulated oilfield tank stations. **Ignition Perspective** displays level, pressure, valve position and communication quality from two **Python RTUs** over **Modbus TCP**.

[Watch the 77-second replay](docs/demo.mp4) · [Run the lab](docs/user-guide.md) · [View the test report](docs/fat-test-report.pdf)

![Ignition Perspective dashboard showing Station A at 65.00% and 120.0 kPa and Station B at 42.00% and 85.0 kPa](docs/scada-overview.png)

*Ignition Perspective running in the Windows VM. Both stations report Good quality.*

## Is the level steady or has the station stopped updating?

At a steady 65%, Station A can still send a fresh sample every second. Watch **Heartbeat** and **Last valid sample**. If the counter stops changing for 10 seconds, TankWatch marks the data **Stale** even if the RTU still answers Modbus requests.

An advancing heartbeat confirms that the RTU is publishing. A stuck level sensor requires a separate check.

| Condition | Operator display |
| --- | --- |
| Valid zero level | **Good** with a numeric reading of **0.00%** |
| Frozen heartbeat | **Stale** after 10 seconds. The last valid time stays visible. |
| Failed Modbus read | **Offline**. Measurements and valve state are hidden. |
| Connection restored | **Waiting** until a new heartbeat arrives with valid data |
| Open request with closed feedback | **Feedback timeout** after 5 seconds. Communication can remain **Good**. |

## Fault demonstration

| [Valve timeout](docs/valve-failure.png) · 00:23 | [Communication loss](docs/communication-failure.png) · 00:47 |
| --- | --- |
| ![Station A reports Closed despite an Open request](docs/valve-failure.png) | ![Station A is offline while Station B continues updating](docs/communication-failure.png) |
| The request and limit switches disagree while fresh data continues to arrive. | Station A loses communication. Station B continues to report live values. |

**Six local checks passed** across scaling, valid zero, heartbeat freeze, valve timeout, communication loss and recovery. In the [recorded samples](tests/lab-trace.csv), Station A reconnected at heartbeat 126 and returned to **Good** at 127. Missing level and pressure values stayed blank.

The video and fault images replay data from two local Modbus TCP servers. The test ran the project logic with simulated Ignition Gateway APIs. Fault handling in the Windows VM still needs verification.

## System architecture

![Two Python RTUs supply read-only Modbus data to the Ignition Gateway for Perspective and CSV history](docs/system-architecture.png)

The lab runs in one isolated Windows VM. Python and PyModbus simulate both RTUs. The Ignition Gateway reads six points per station through the Modbus TCP driver and OPC UA. A one-second timer scales the readings, checks data freshness and records state changes.

| Station | Modbus TCP endpoint | Tag folder |
| --- | --- | --- |
| A · RTU_01 | `127.0.0.1:1502` | `[RTU_Tags]TankWatch/A` |
| B · RTU_02 | `127.0.0.1:1503` | `[RTU_Tags]TankWatch/B` |

[Instrument index and register map](docs/modbus-register-map.csv) · [LT-101 level loop](docs/instrument-loop-diagram.svg)

## Run the lab

Follow the [quick start guide](docs/user-guide.md) to start the simulator, import the Ignition project and open Perspective. Enter commands at the simulator’s `RTU >` prompt. The dashboard has no control outputs.

For a short demo, enter `B live`, then `A freeze`. Wait for A to show **Stale** while B keeps updating. Enter `A normal` and watch the last valid sample advance again. Use `B normal` to restore the default readings.

## Repository guide

| Folder | Contents |
| --- | --- |
| [simulator/](simulator/) | [Python RTU simulator](simulator/rtu.py) and [dependencies](simulator/requirements.txt) |
| [ignition/](ignition/) | [Importable project](ignition/Remote_Tank_Monitoring.zip), [tags](ignition/tags.json) and [monitoring logic](ignition/tanklogic.py) |
| [docs/](docs/) | Operating instructions, engineering drawings, screenshots, replay and acceptance report |
| [tests/](tests/) | CSV trace from 71 scans per station |
