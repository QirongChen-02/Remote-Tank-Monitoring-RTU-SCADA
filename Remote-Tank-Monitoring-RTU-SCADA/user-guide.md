# TankWatch | Quick start

Run the Python simulator and Ignition Gateway in the same Windows VM. Perspective is read-only. Enter all test commands at the simulator’s `RTU >` prompt.

## 1. Start the system

Open PowerShell in the extracted project folder. Run the first two lines only on first use.

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r simulator\requirements.txt
.\.venv\Scripts\python.exe simulator\rtu.py
```

Keep the terminal open. **If Ignition is already configured, skip to step 2.**

- In the Gateway, add Modbus TCP devices `RTU_01` and `RTU_02` at `127.0.0.1` on ports `1502` and `1503`, respectively. Use unit ID 1 and one-based addresses.
- Create the `RTU_Tags` provider. In Designer, import `ignition/tags.json` at its root.
- In the Gateway, import `ignition/Remote_Tank_Monitoring.zip` as `Remote_Tank_Monitoring`.

## 2. Check the dashboard

Open [TankWatch in Perspective](http://localhost:8088/data/perspective/client/Remote_Tank_Monitoring/) inside the VM. Wait for both stations to show **Good**.

| Station | Level | Pressure |
| --- | ---: | ---: |
| A | 65.00% | 120.0 kPa |
| B | 42.00% | 85.0 kPa |

A steady level can be valid. Check that **Heartbeat** and **Last valid sample** keep advancing.

## 3. Run a fault demo

Enter one command at a time. Wait for each result before continuing.

| Command | Expected result |
| --- | --- |
| `B live` | B keeps updating throughout the A tests. |
| `A zero` | A shows a valid 0.00%. |
| `A fault` | Open requested, Closed feedback. After 5 s, **Feedback timeout** appears while quality stays Good. |
| `A normal` | The valve alarm clears. |
| `A freeze` | The heartbeat stops. After 10 s, A shows **Stale**. |
| `A offline` | A shows **Offline** and hides its readings. |
| `A freeze` | A reconnects and shows **Waiting**. |
| `A normal` | A returns to **Good** on a fresh heartbeat. |
| `B normal` | B returns to its default values. |

## 4. Stop

Enter `quit` to stop both RTUs. Disable the TankWatch project in the Gateway to stop CSV logging. Re-enable it before the next run.
