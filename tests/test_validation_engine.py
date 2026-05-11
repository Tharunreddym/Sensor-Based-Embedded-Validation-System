from hil_framework.log_parser import UARTLogParser
from hil_framework.validation_engine import ValidationEngine


def test_validation_engine_passes_expected_cases():
    log_text = """
    [TC_03 PASS] Temperature reading valid
    [TC_04 PASS] Humidity reading valid
    [TC_05 PASS] Sensor data within valid operating range
    Temperature: 24.64 C | Humidity: 51.18 %
    """

    parser = UARTLogParser()
    parsed_log = parser.parse_text(log_text)

    engine = ValidationEngine()

    report = engine.validate_expected_test_cases(
        scenario_name="Normal Operation",
        parsed_log=parsed_log,
        expected_cases={
            "TC_03": "PASS",
            "TC_04": "PASS",
            "TC_05": "PASS",
        },
    )

    assert report.passed is True
    assert report.pass_count == 3
    assert report.fail_count == 0


def test_validation_engine_detects_missing_case():
    log_text = """
    [TC_03 PASS] Temperature reading valid
    """

    parser = UARTLogParser()
    parsed_log = parser.parse_text(log_text)

    engine = ValidationEngine()

    report = engine.validate_expected_test_cases(
        scenario_name="Missing Case Test",
        parsed_log=parsed_log,
        expected_cases={
            "TC_03": "PASS",
            "TC_04": "PASS",
        },
    )

    assert report.passed is False
    assert report.fail_count == 1