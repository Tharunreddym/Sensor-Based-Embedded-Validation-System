import os

from hil_framework.serial_manager import SerialManager
from hil_framework.log_parser import UARTLogParser
from hil_framework.validation_engine import ValidationEngine


def test_live_hardware_normal_operation():
    port = os.getenv("STM32_PORT")

    if not port:
        return

    serial_manager = SerialManager(port=port, baud_rate=115200)
    lines = serial_manager.capture_lines(duration_seconds=15)

    parser = UARTLogParser()
    parsed_log = parser.parse_lines(lines)

    engine = ValidationEngine()

    report = engine.validate_expected_test_cases(
        scenario_name="Live Hardware Normal Operation",
        parsed_log=parsed_log,
        expected_cases={
            "TC_03": "PASS",
            "TC_04": "PASS",
            "TC_05": "PASS",
        },
    )

    sample_report = engine.validate_sensor_samples(
        scenario_name="Live Sensor Sample Validation",
        parsed_log=parsed_log,
        min_samples=1,
    )

    assert report.passed is True
    assert sample_report.passed is True