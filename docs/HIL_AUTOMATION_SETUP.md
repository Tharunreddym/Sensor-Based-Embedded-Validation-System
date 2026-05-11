# HIL-Style Embedded Validation Bench Setup

## Project Title

**HIL-Style Embedded Validation Bench for STM32 Sensor Firmware**

## Overview

This project extends STM32 AHT30 sensor firmware into a host-driven embedded validation bench.

It is inspired by HIL validation workflows, but it is not a full commercial automotive HIL bench like dSPACE, NI PXI/VeriStand, ETAS LABCAR, or Vector CANoe/VT System. Instead, it demonstrates the core embedded validation workflow using affordable hardware and Python automation.

## Validation Architecture

```text
STM32 NUCLEO-F401RE + AHT30 Sensor
        |
        | UART over ST-LINK Virtual COM Port
        v
Python HIL-Style Validation Bench
        |
        |-- Live UART Capture using pyserial
        |-- UART Log Parsing
        |-- Expected vs Actual Validation
        |-- Guided Fault Injection Workflow
        |-- pytest Regression Tests
        |-- HTML / CSV / JSON Reports
```

## Hardware Setup

| AHT30 Sensor Pin | STM32 NUCLEO-F401RE Pin |
|---|---|
| VCC / VIN | 3V3 |
| GND | GND |
| SCL | D15 / PB8 |
| SDA | D14 / PB9 |

## Python Environment Setup

From the project root:

```powershell
python -m venv .venv
.\.venv\Scriptsctivate
pip install -r requirements.txt
```

Verify installation:

```powershell
python --version
pip list
```

## Offline Validation Mode

Offline mode reads a saved UART log file and generates validation reports.

```powershell
python -m hil_framework.main --mode offline --log logsht30_validation_uart_log.txt
```

## Live UART Validation Mode

Live mode captures real-time UART output directly from the STM32 board.

Before running:

1. Connect STM32 through USB.
2. Keep AHT30 connected.
3. Close Tera Term.
4. Confirm LD2 heartbeat LED is blinking.
5. Confirm the ST-LINK COM port, for example COM7.

Run:

```powershell
python -m hil_framework.main --mode live --port COM7 --duration 20
```

Generated files:

```text
logs/live_uart_capture.log
reports/validation_summary.csv
reports/validation_results.json
reports/validation_report.html
```

## Guided Fault Injection Workflow

### SDA Fault Test

```powershell
python -m hil_framework.main --mode fault --fault sda --port COM7
```

Workflow:

1. Disconnect AHT30 SDA from STM32 D14/PB9.
2. Press RESET on STM32.
3. Python captures failure logs.
4. Reconnect SDA.
5. Press RESET again.
6. Python captures recovery logs.

Expected failure result:

```text
[TC_01 FAIL] AHT30 not detected at I2C address 0x38
[TC_02 FAIL] AHT30 initialization failed
[TC_06 FAIL] AHT30 read failed or sensor timeout detected
```

Expected recovery result:

```text
[TC_03 PASS] Temperature reading valid
[TC_04 PASS] Humidity reading valid
[TC_05 PASS] Sensor data within valid operating range
```

### SCL Fault Test

```powershell
python -m hil_framework.main --mode fault --fault scl --port COM7
```

Workflow:

1. Disconnect AHT30 SCL from STM32 D15/PB8.
2. Press RESET on STM32.
3. Python captures failure logs.
4. Reconnect SCL.
5. Press RESET again.
6. Python captures recovery logs.

## pytest Regression Tests

Run all framework tests:

```powershell
pytest
```

Expected result:

```text
5 passed
```

Run live hardware pytest:

```powershell
$env:STM32_PORT="COM7"
pytest tests	est_live_hardware.py -v
```

## Generated Reports

| Report | Purpose |
|---|---|
| `reports/validation_report.html` | Visual validation evidence |
| `reports/validation_summary.csv` | Tabular test result summary |
| `reports/validation_results.json` | Machine-readable validation output |

## Generated Logs

| Log File | Purpose |
|---|---|
| `logs/live_uart_capture.log` | Live normal operation UART capture |
| `logs/live_sda_disconnect_fault.log` | SDA disconnect failure capture |
| `logs/live_sda_recovery.log` | SDA reconnect recovery capture |
| `logs/live_scl_disconnect_fault.log` | SCL disconnect failure capture |
| `logs/live_scl_recovery.log` | SCL reconnect recovery capture |

## Notes

- Close Tera Term before running Python live mode.
- Only one program can use the COM port at a time.
- If recovery logs are missing after reconnecting SDA/SCL, power cycle the STM32 board and rerun the workflow.
- I2C can lock if SDA/SCL lines are disconnected and reconnected while powered.
