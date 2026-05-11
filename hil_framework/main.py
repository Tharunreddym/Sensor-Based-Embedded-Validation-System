from pathlib import Path
import argparse

from fault_injection import FaultInjectionRunner
from log_parser import UARTLogParser
from report_generator import ReportGenerator
from serial_manager import SerialManager
from validation_engine import ValidationEngine


def print_parser_summary(result) -> None:
    print("Embedded Validation Log Parser Summary")
    print("=" * 40)
    print(f"Total Test Cases: {result.total_test_cases}")
    print(f"PASS Count: {result.pass_count}")
    print(f"FAIL Count: {result.fail_count}")
    print(f"Temperature Samples: {len(result.temperatures)}")
    print(f"Humidity Samples: {len(result.humidities)}")

    print("\nParsed Test Case Results:")
    for test_id, test_result in sorted(result.test_cases.items()):
        print(f"{test_id}: {test_result.status} - {test_result.message}")


def print_validation_report(report) -> None:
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


def run_validation_from_lines(lines, scenario_name: str) -> None:
    parser = UARTLogParser()
    parsed_result = parser.parse_lines(lines)

    print_parser_summary(parsed_result)

    engine = ValidationEngine()

    expected_cases = {
        "TC_03": "PASS",
        "TC_04": "PASS",
        "TC_05": "PASS",
    }

    test_case_report = engine.validate_expected_test_cases(
        scenario_name=f"{scenario_name} - Test Case Validation",
        parsed_log=parsed_result,
        expected_cases=expected_cases,
    )

    sample_report = engine.validate_sensor_samples(
        scenario_name=f"{scenario_name} - Sensor Sample Availability",
        parsed_log=parsed_result,
        min_samples=1,
    )

    reports = [test_case_report, sample_report]

    for report in reports:
        print_validation_report(report)

    generator = ReportGenerator(reports_dir="reports")
    output_files = generator.generate_all_reports(reports)

    print("\nGenerated Report Files")
    print("=" * 40)
    for report_type, path in output_files.items():
        print(f"{report_type.upper()}: {path}")


def run_offline(log_file: Path) -> None:
    print(f"Running offline validation from log: {log_file}")

    if not log_file.exists():
        raise FileNotFoundError(f"Log file not found: {log_file}")

    lines = log_file.read_text(encoding="utf-8", errors="ignore").splitlines()
    run_validation_from_lines(lines, scenario_name="Offline UART Log Validation")


def run_live(port: str, duration: int, baud_rate: int) -> None:
    print("Running live STM32 UART validation")

    save_path = Path("logs/live_uart_capture.log")

    serial_manager = SerialManager(port=port, baud_rate=baud_rate)
    lines = serial_manager.capture_lines(
        duration_seconds=duration,
        save_path=save_path,
    )

    run_validation_from_lines(lines, scenario_name="Live STM32 Hardware Validation")


def run_fault_workflow(port: str, baud_rate: int, fault_type: str) -> None:
    runner = FaultInjectionRunner(port=port, baud_rate=baud_rate)

    if fault_type == "sda":
        runner.run_sda_fault_workflow()
    elif fault_type == "scl":
        runner.run_scl_fault_workflow()
    else:
        raise ValueError(f"Unsupported fault type: {fault_type}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Mini HIL-Style Embedded Validation Framework for STM32 Sensor Firmware"
    )

    parser.add_argument(
        "--mode",
        choices=["offline", "live", "fault"],
        default="offline",
        help="Run validation from saved log, live STM32 UART, or guided fault-injection workflow.",
    )

    parser.add_argument(
        "--log",
        default="logs/aht30_validation_uart_log.txt",
        help="Path to offline UART log file.",
    )

    parser.add_argument(
        "--port",
        default="COM7",
        help="STM32 ST-LINK Virtual COM port.",
    )

    parser.add_argument(
        "--baud",
        type=int,
        default=115200,
        help="UART baud rate.",
    )

    parser.add_argument(
        "--duration",
        type=int,
        default=20,
        help="Live UART capture duration in seconds.",
    )

    parser.add_argument(
        "--fault",
        choices=["sda", "scl"],
        default="sda",
        help="Fault-injection workflow to run when mode is fault.",
    )

    args = parser.parse_args()

    if args.mode == "offline":
        run_offline(Path(args.log))
    elif args.mode == "live":
        run_live(
            port=args.port,
            duration=args.duration,
            baud_rate=args.baud,
        )
    elif args.mode == "fault":
        run_fault_workflow(
            port=args.port,
            baud_rate=args.baud,
            fault_type=args.fault,
        )


if __name__ == "__main__":
    main()