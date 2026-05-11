"""
validation_engine.py

Compares parsed UART log results against expected validation requirements.

This module decides whether the embedded system passed or failed a validation scenario.
"""

from dataclasses import dataclass, field

from hil_framework.log_parser import ParsedLogResult


@dataclass
class ValidationCheck:
    name: str
    expected: str
    actual: str
    status: str
    details: str


@dataclass
class ValidationReport:
    scenario_name: str
    checks: list[ValidationCheck] = field(default_factory=list)

    @property
    def passed(self) -> bool:
        return all(check.status == "PASS" for check in self.checks)

    @property
    def pass_count(self) -> int:
        return sum(1 for check in self.checks if check.status == "PASS")

    @property
    def fail_count(self) -> int:
        return sum(1 for check in self.checks if check.status == "FAIL")

    @property
    def total_checks(self) -> int:
        return len(self.checks)


class ValidationEngine:
    def validate_expected_test_cases(
            self,
            scenario_name: str,
            parsed_log: ParsedLogResult,
            expected_cases: dict[str, str],
    ) -> ValidationReport:
        report = ValidationReport(scenario_name=scenario_name)

        for test_id, expected_status in expected_cases.items():
            if test_id not in parsed_log.test_cases:
                report.checks.append(
                    ValidationCheck(
                        name=test_id,
                        expected=expected_status,
                        actual="MISSING",
                        status="FAIL",
                        details=f"{test_id} was not found in the UART log.",
                    )
                )
                continue

            actual_status = parsed_log.test_cases[test_id].status

            if actual_status == expected_status:
                status = "PASS"
                details = f"{test_id} matched expected status {expected_status}."
            else:
                status = "FAIL"
                details = (
                    f"{test_id} expected {expected_status}, "
                    f"but actual status was {actual_status}."
                )

            report.checks.append(
                ValidationCheck(
                    name=test_id,
                    expected=expected_status,
                    actual=actual_status,
                    status=status,
                    details=details,
                )
            )

        return report

    def validate_sensor_samples(
            self,
            scenario_name: str,
            parsed_log: ParsedLogResult,
            min_samples: int = 1,
    ) -> ValidationReport:
        report = ValidationReport(scenario_name=scenario_name)

        temperature_count = len(parsed_log.temperatures)
        humidity_count = len(parsed_log.humidities)

        report.checks.append(
            ValidationCheck(
                name="Temperature Samples",
                expected=f">= {min_samples}",
                actual=str(temperature_count),
                status="PASS" if temperature_count >= min_samples else "FAIL",
                details=f"Found {temperature_count} temperature sample(s).",
            )
        )

        report.checks.append(
            ValidationCheck(
                name="Humidity Samples",
                expected=f">= {min_samples}",
                actual=str(humidity_count),
                status="PASS" if humidity_count >= min_samples else "FAIL",
                details=f"Found {humidity_count} humidity sample(s).",
            )
        )

        return report