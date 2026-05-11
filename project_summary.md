# HIL-Style Embedded Validation Bench for STM32 Sensor Firmware

## Project Overview

This project implements a HIL-style embedded validation bench for STM32-based sensor firmware using real hardware, Python automation, UART log parsing, guided fault injection, and automated validation reports.

The system uses an STM32 NUCLEO-F401RE board connected to an AHT30 temperature and humidity sensor over I2C. The STM32 firmware reads sensor data, prints structured PASS/FAIL validation logs over UART, and uses the LD2 LED as a heartbeat indicator.

A Python-based host validation framework captures UART output live from the STM32 board, parses validation messages, compares actual results against expected outcomes, and generates HTML, CSV, and JSON reports.

This project is inspired by HIL validation workflows, but it is not a full commercial automotive HIL bench like dSPACE, NI PXI/VeriStand, ETAS LABCAR, or Vector CANoe/VT System. Instead, it demonstrates the core embedded validation workflow using affordable hardware and automation.

---

## Objective

The main objective of this project is to move beyond a simple sensor-reading demo and build a repeatable embedded validation workflow that includes:

- Real STM32 hardware bring-up
- I2C sensor communication
- UART firmware instrumentation
- Structured PASS/FAIL validation logs
- Python-based live UART capture
- Automated log parsing
- Expected vs actual validation
- Guided SDA/SCL fault injection
- Recovery validation
- Automated HTML, CSV, and JSON evidence reports
- pytest-based regression testing

---

## Hardware Used

| Component | Purpose |
|---|---|
| STM32 NUCLEO-F401RE | Controller under test |
| AHT30 temperature/humidity sensor | Sensor under validation |
| Breadboard | Hardware prototyping |
| Jumper wires | Sensor and signal connections |
| USB cable | Power, flashing, and UART communication |
| PC/Laptop | Python validation host |

---

## Software and Tools Used

| Tool / Technology | Purpose |
|---|---|
| STM32CubeIDE | Firmware development and flashing |
| STM32CubeMX | Peripheral configuration |
| STM32 HAL | GPIO, UART, and I2C driver abstraction |
| Embedded C | STM32 firmware development |
| Python | Host-side validation automation |
| pyserial | Live UART capture from STM32 |
| pytest | Automated framework testing |
| HTML / CSV / JSON | Validation report outputs |
| Git / GitHub | Version control and portfolio showcase |
| IntelliJ IDEA Ultimate | Python framework development |

---

## Hardware Connections

| AHT30 Pin | STM32 NUCLEO-F401RE Pin |
|---|---|
| VCC / VIN | 3V3 |
| GND | GND |
| SCL | D15 / PB8 |
| SDA | D14 / PB9 |

---

## Firmware Functionality

The STM32 firmware performs the following:

- Initializes GPIO, UART2, and I2C1
- Detects the AHT30 sensor at I2C address `0x38`
- Sends AHT30 initialization command
- Reads temperature and humidity values
- Validates sensor values against expected operating range
- Prints structured PASS/FAIL test-case logs through UART
- Detects I2C read failures and communication timeouts
- Uses LD2 LED as a firmware heartbeat indicator

---

## Python Framework Functionality

The Python validation framework performs the following:

- Captures live UART logs from STM32 using `pyserial`
- Parses test case IDs such as `TC_01`, `TC_02`, `TC_03`
- Extracts temperature and humidity values
- Compares actual results against expected test outcomes
- Generates validation reports in HTML, CSV, and JSON formats
- Supports offline log validation
- Supports live STM32 UART validation
- Supports guided SDA/SCL fault injection workflows
- Includes pytest-based regression tests

---

## Validation Test Cases

| Test Case ID | Scenario | Expected Result | Status |
|---|---|---|---|
| TC_01 | AHT30 sensor detection | Sensor responds at I2C address `0x38` | PASS |
| TC_02 | AHT30 initialization | Initialization command succeeds | PASS |
| TC_03 | Temperature reading validation | Valid temperature value is printed | PASS |
| TC_04 | Humidity reading validation | Valid humidity value is printed | PASS |
| TC_05 | Sensor range validation | Temperature/humidity remain within valid range | PASS |
| TC_06 | I2C read failure detection | Read failure or timeout is detected | PASS |
| TC_07 | SDA disconnect fault | Sensor communication failure is detected | PASS |
| TC_08 | SCL disconnect fault | Sensor communication failure is detected | PASS |
| TC_09 | Reconnect recovery | System returns to PASS after reconnect | PASS |

---

## Automation Modes

### Offline Log Validation

Reads a saved UART log and generates reports.

```powershell
python -m hil_framework.main --mode offline --log logs\aht30_validation_uart_log.txt