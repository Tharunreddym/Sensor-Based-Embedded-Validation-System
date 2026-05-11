from hil_framework.log_parser import UARTLogParser


def test_parser_extracts_pass_test_cases():
    log_text = """
    Sensor Validation System Started
    [TC_01 PASS] AHT30 detected at I2C address 0x38
    [TC_02 PASS] AHT30 initialization successful
    Temperature: 24.64 C | Humidity: 51.18 %
    [TC_03 PASS] Temperature reading valid
    [TC_04 PASS] Humidity reading valid
    [TC_05 PASS] Sensor data within valid operating range
    """

    parser = UARTLogParser()
    result = parser.parse_text(log_text)

    assert result.test_cases["TC_01"].status == "PASS"
    assert result.test_cases["TC_02"].status == "PASS"
    assert result.test_cases["TC_03"].status == "PASS"
    assert result.test_cases["TC_04"].status == "PASS"
    assert result.test_cases["TC_05"].status == "PASS"
    assert result.temperatures[0] == 24.64
    assert result.humidities[0] == 51.18


def test_parser_extracts_fault_test_cases():
    log_text = """
    Sensor Validation System Started
    [TC_01 FAIL] AHT30 not detected at I2C address 0x38
    [TC_02 FAIL] AHT30 initialization failed
    [TC_06 FAIL] AHT30 read failed or sensor timeout detected
    """

    parser = UARTLogParser()
    result = parser.parse_text(log_text)

    assert result.test_cases["TC_01"].status == "FAIL"
    assert result.test_cases["TC_02"].status == "FAIL"
    assert result.test_cases["TC_06"].status == "FAIL"
    assert result.fail_count == 3