# Validation Test Cases - Sensor-Based Embedded Validation System

## Project

**Sensor-Based Embedded Validation System using STM32 and AHT30**

## Test Case Summary

| Test Case ID | Test Scenario | Steps | Expected Result | Actual Result | Status |
|---|---|---|---|---|---|
| TC_01 | AHT30 sensor detection | Power the system and check I2C address 0x38 | Sensor should respond at address 0x38 | AHT30 detected at 0x38 | PASS |
| TC_02 | AHT30 initialization | Send initialization command to AHT30 | Initialization should complete successfully | Initialization successful | PASS |
| TC_03 | Temperature reading validation | Read temperature value from AHT30 | Temperature should be within valid operating range | Valid temperature printed | PASS |
| TC_04 | Humidity reading validation | Read humidity value from AHT30 | Humidity should be between 0% and 100% | Valid humidity printed | PASS |
| TC_05 | Sensor range validation | Validate temperature and humidity ranges | Sensor values should be within expected range | Values within valid range | PASS |
| TC_06 | AHT30 read failure detection | Disconnect communication line and attempt sensor read | Firmware should detect read failure or timeout | TC_06 failure logged | PASS |
| TC_07 | SDA disconnect fault | Disconnect SDA from D14/PB9 and reset board | Sensor detection should fail | TC_01/TC_02/TC_06 failures logged | PASS |
| TC_08 | SCL disconnect fault | Disconnect SCL from D15/PB8 and reset board | Sensor detection should fail | TC_01/TC_02/TC_06 failures logged | PASS |
| TC_09 | Reconnect recovery | Reconnect SDA/SCL and reset board | Sensor should return to normal PASS state | Sensor recovered and readings resumed | PASS |
| TC_10 | Environmental response | Breathe near sensor or warm sensor by hand | Humidity and/or temperature should increase | Humidity/temperature increased | PASS |

## Normal Operation Evidence

Example output:

```text
Sensor Validation System Started
[TC_01 PASS] AHT30 detected at I2C address 0x38
[TC_02 PASS] AHT30 initialization successful
Starting temperature and humidity readings...

Temperature: 24.96 C | Humidity: 51.32 %
[TC_03 PASS] Temperature reading valid
[TC_04 PASS] Humidity reading valid
[TC_05 PASS] Sensor data within valid operating range
```

## SDA/SCL Fault Evidence

Example output:

```text
Sensor Validation System Started
[TC_01 FAIL] AHT30 not detected at I2C address 0x38
[TC_02 FAIL] AHT30 initialization failed
Starting temperature and humidity readings...

[TC_06 FAIL] AHT30 read failed or sensor timeout detected
```

## Validation Conclusion

The STM32-based system successfully validates normal AHT30 sensor operation, detects I2C communication failures, and recovers after reconnecting the sensor lines.
