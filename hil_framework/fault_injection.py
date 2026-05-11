"""
fault_injection.py

Guided manual fault-injection workflow for STM32 AHT30 validation.

This module guides the tester through:
1. Disconnecting SDA/SCL lines
2. Capturing live UART logs
3. Validating expected failure behavior
4. Reconnecting lines
5. Validating recovery behavior
"""

from pathlib import Path

from log_parser import UARTLogParser
from report_generator import ReportGenerator
from serial_manager import SerialManager
from validation_engine import ValidationEngine


class FaultInjectionRunner:
    def __init__(self, port: str = "COM7", baud_rate: int = 115200) -> None:
        self.port = port
        self.baud_rate = baud_rate
        self.parser = UARTLogParser()
        self.engine = ValidationEngine()
        self.report_generator = ReportGenerator(reports_dir="reports")

    def _capture_and_validate(
            self,
            scenario_name: str,
            duration_seconds: int,
            expected_cases: dict[str, str],
            log_path: Path,
    ) -> None:
        print("\n" + "=" * 70)
        print(f"Scenario: {scenario_name}")
        print("=" * 70)

        serial_manager = SerialManager(port=self.port, baud_rate=self.baud_rate)

        lines = serial_manager.capture_lines(
            duration_seconds=duration_seconds,
            save_path=log_path,
        )

        parsed_result = self.parser.parse_lines(lines)

        test_case_report = self.engine.validate_expected_test_cases(
            scenario_name=f"{scenario_name} - Expected Test Case Validation",
            parsed_log=parsed_result,
            expected_cases=expected_cases,
        )

        reports = [test_case_report]

        # Add sample validation only for recovery/normal scenarios.
        if any(status == "PASS" for status in expected_cases.values()):
            sample_report = self.engine.validate_sensor_samples(
                scenario_name=f"{scenario_name} - Sensor Sample Availability",
                parsed_log=parsed_result,
                min_samples=1,
            )
            reports.append(sample_report)

        for report in reports:
            self._print_report(report)

        output_files = self.report_generator.generate_all_reports(reports)

        print("\nGenerated Report Files")
        print("=" * 40)
        for report_type, path in output_files.items():
            print(f"{report_type.upper()}: {path}")

    def _print_report(self, report) -> None:
        print(f"\nValidation Scenario: {report.scenario_name}")
        print("=" * 40)
        print(f"Total Checks: {report.total_checks}")
        print(f"PASS: {report.pass_count}")
        print(f"FAIL: {report.fail_count}")
        print(f"Overall Result: {'PASS' if report.passed else 'FAIL'}")

        print("\nChecks:")
        for check in report.checks:
            print(
                f"{check.name}: {check.status} | "
                f"Expected={check.expected}, Actual={check.actual} | "
                f"{check.details}"
            )

    def run_sda_fault_workflow(self) -> None:
        print("\nSDA Fault Injection Workflow")
        print("=" * 70)
        print("This workflow validates behavior when SDA is disconnected.")
        print("Make sure Tera Term is closed before continuing.")

        input("\nStep 1: Keep sensor connected normally. Press Enter to continue...")

        input(
            "\nStep 2: Disconnect AHT30 SDA from STM32 D14/PB9. "
            "Then press STM32 RESET. Press Enter when ready..."
        )

        self._capture_and_validate(
            scenario_name="SDA Disconnect Fault",
            duration_seconds=12,
            expected_cases={
                "TC_01": "FAIL",
                "TC_02": "FAIL",
                "TC_06": "FAIL",
            },
            log_path=Path("logs/live_sda_disconnect_fault.log"),
        )

        input(
            "\nStep 3: Reconnect AHT30 SDA to STM32 D14/PB9. "
            "Power cycle or press RESET. Press Enter when ready..."
        )

        self._capture_and_validate(
            scenario_name="SDA Reconnect Recovery",
            duration_seconds=15,
            expected_cases={
                "TC_03": "PASS",
                "TC_04": "PASS",
                "TC_05": "PASS",
            },
            log_path=Path("logs/live_sda_recovery.log"),
        )

    def run_scl_fault_workflow(self) -> None:
        print("\nSCL Fault Injection Workflow")
        print("=" * 70)
        print("This workflow validates behavior when SCL is disconnected.")
        print("Make sure Tera Term is closed before continuing.")

        input("\nStep 1: Keep sensor connected normally. Press Enter to continue...")

        input(
            "\nStep 2: Disconnect AHT30 SCL from STM32 D15/PB8. "
            "Then press STM32 RESET. Press Enter when ready..."
        )

        self._capture_and_validate(
            scenario_name="SCL Disconnect Fault",
            duration_seconds=12,
            expected_cases={
                "TC_01": "FAIL",
                "TC_02": "FAIL",
                "TC_06": "FAIL",
            },
            log_path=Path("logs/live_scl_disconnect_fault.log"),
        )

        input(
            "\nStep 3: Reconnect AHT30 SCL to STM32 D15/PB8. "
            "Power cycle or press RESET. Press Enter when ready..."
        )

        self._capture_and_validate(
            scenario_name="SCL Reconnect Recovery",
            duration_seconds=15,
            expected_cases={
                "TC_03": "PASS",
                "TC_04": "PASS",
                "TC_05": "PASS",
            },
            log_path=Path("logs/live_scl_recovery.log"),
        )