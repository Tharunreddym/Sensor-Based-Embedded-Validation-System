# Project Summary

## Title
Sensor-Based Embedded Validation System using STM32 and AHT30

## Objective
To build and validate an STM32-based embedded system that reads temperature and humidity data from an AHT30 sensor over I2C and reports validation results through UART.

## Completed Milestones
- Created clean STM32 HAL project.
- Verified GPIO using LD2 LED blink.
- Configured UART2 and validated serial logging through Tera Term.
- Configured I2C1 using PB8/PB9.
- Connected and detected AHT30 sensor at I2C address 0x38.
- Read temperature and humidity successfully.
- Added validation test case logs.
- Tested SDA disconnect fault.
- Tested SCL disconnect fault.
- Verified recovery after reconnect.
- Captured UART evidence logs.
- Saved working source code backup.

## Final Result
The system successfully performs sensor communication, real-time data acquisition, validation logging, fault detection, and recovery testing.
