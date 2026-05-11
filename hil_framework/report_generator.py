"""
report_generator.py

Generates CSV, JSON, and HTML validation reports for the Embedded HIL framework.
"""

import csv
import json
from dataclasses import asdict
from datetime import datetime
from pathlib import Path

from validation_engine import ValidationReport


class ReportGenerator:
    def __init__(self, reports_dir: str | Path = "reports") -> None:
        self.reports_dir = Path(reports_dir)
        self.reports_dir.mkdir(parents=True, exist_ok=True)

    def generate_csv_report(self, reports: list[ValidationReport]) -> Path:
        output_path = self.reports_dir / "validation_summary.csv"

        with output_path.open("w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)

            writer.writerow(
                [
                    "Scenario",
                    "Check Name",
                    "Expected",
                    "Actual",
                    "Status",
                    "Details",
                ]
            )

            for report in reports:
                for check in report.checks:
                    writer.writerow(
                        [
                            report.scenario_name,
                            check.name,
                            check.expected,
                            check.actual,
                            check.status,
                            check.details,
                        ]
                    )

        return output_path

    def generate_json_report(self, reports: list[ValidationReport]) -> Path:
        output_path = self.reports_dir / "validation_results.json"

        data = {
            "generated_at": datetime.now().isoformat(timespec="seconds"),
            "overall_status": "PASS" if all(report.passed for report in reports) else "FAIL",
            "reports": [
                {
                    "scenario_name": report.scenario_name,
                    "passed": report.passed,
                    "pass_count": report.pass_count,
                    "fail_count": report.fail_count,
                    "total_checks": report.total_checks,
                    "checks": [asdict(check) for check in report.checks],
                }
                for report in reports
            ],
        }

        output_path.write_text(json.dumps(data, indent=2), encoding="utf-8")
        return output_path

    def generate_html_report(self, reports: list[ValidationReport]) -> Path:
        output_path = self.reports_dir / "validation_report.html"

        overall_status = "PASS" if all(report.passed for report in reports) else "FAIL"
        generated_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        html = self._build_html(reports, overall_status, generated_at)
        output_path.write_text(html, encoding="utf-8")

        return output_path

    def generate_all_reports(self, reports: list[ValidationReport]) -> dict[str, Path]:
        return {
            "csv": self.generate_csv_report(reports),
            "json": self.generate_json_report(reports),
            "html": self.generate_html_report(reports),
        }

    def _build_html(
            self,
            reports: list[ValidationReport],
            overall_status: str,
            generated_at: str,
    ) -> str:
        status_class = "pass" if overall_status == "PASS" else "fail"

        scenario_sections = ""

        for report in reports:
            scenario_status = "PASS" if report.passed else "FAIL"
            scenario_class = "pass" if report.passed else "fail"

            rows = ""

            for check in report.checks:
                row_class = "pass-row" if check.status == "PASS" else "fail-row"

                rows += f"""
                <tr class="{row_class}">
                    <td>{check.name}</td>
                    <td>{check.expected}</td>
                    <td>{check.actual}</td>
                    <td><span class="badge {check.status.lower()}">{check.status}</span></td>
                    <td>{check.details}</td>
                </tr>
                """

            scenario_sections += f"""
            <section class="card">
                <div class="scenario-header">
                    <h2>{report.scenario_name}</h2>
                    <span class="badge {scenario_class}">{scenario_status}</span>
                </div>

                <div class="metrics">
                    <div><strong>Total Checks:</strong> {report.total_checks}</div>
                    <div><strong>PASS:</strong> {report.pass_count}</div>
                    <div><strong>FAIL:</strong> {report.fail_count}</div>
                </div>

                <table>
                    <thead>
                        <tr>
                            <th>Check</th>
                            <th>Expected</th>
                            <th>Actual</th>
                            <th>Status</th>
                            <th>Details</th>
                        </tr>
                    </thead>
                    <tbody>
                        {rows}
                    </tbody>
                </table>
            </section>
            """

        return f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Embedded HIL Validation Report</title>
    <style>
        body {{
            font-family: Arial, sans-serif;
            background: #f4f7fb;
            margin: 0;
            padding: 0;
            color: #1f2937;
        }}

        .header {{
            background: linear-gradient(135deg, #0f172a, #1d4ed8);
            color: white;
            padding: 32px;
            text-align: center;
        }}

        .header h1 {{
            margin: 0;
            font-size: 34px;
        }}

        .header p {{
            margin-top: 10px;
            font-size: 16px;
            opacity: 0.9;
        }}

        .container {{
            max-width: 1100px;
            margin: 32px auto;
            padding: 0 20px;
        }}

        .summary {{
            background: white;
            border-radius: 14px;
            padding: 24px;
            box-shadow: 0 8px 24px rgba(15, 23, 42, 0.08);
            margin-bottom: 24px;
        }}

        .card {{
            background: white;
            border-radius: 14px;
            padding: 24px;
            box-shadow: 0 8px 24px rgba(15, 23, 42, 0.08);
            margin-bottom: 24px;
        }}

        .scenario-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            gap: 16px;
        }}

        .metrics {{
            display: flex;
            gap: 24px;
            margin: 16px 0;
            flex-wrap: wrap;
        }}

        table {{
            width: 100%;
            border-collapse: collapse;
            margin-top: 16px;
        }}

        th {{
            background: #0f172a;
            color: white;
            text-align: left;
            padding: 12px;
        }}

        td {{
            padding: 12px;
            border-bottom: 1px solid #e5e7eb;
        }}

        .badge {{
            padding: 6px 12px;
            border-radius: 999px;
            font-weight: bold;
            font-size: 13px;
        }}

        .pass {{
            background: #dcfce7;
            color: #166534;
        }}

        .fail {{
            background: #fee2e2;
            color: #991b1b;
        }}

        .pass-row {{
            background: #f8fff9;
        }}

        .fail-row {{
            background: #fff7f7;
        }}

        .footer {{
            text-align: center;
            color: #64748b;
            padding: 24px;
            font-size: 14px;
        }}
    </style>
</head>
<body>
    <div class="header">
        <h1>Embedded HIL Validation Report</h1>
        <p>STM32 AHT30 Sensor Validation Framework</p>
    </div>

    <div class="container">
        <section class="summary">
            <h2>Execution Summary</h2>
            <p><strong>Generated At:</strong> {generated_at}</p>
            <p><strong>Overall Status:</strong> <span class="badge {status_class}">{overall_status}</span></p>
            <p><strong>Framework:</strong> Python HIL Automation with UART Log Parsing</p>
        </section>

        {scenario_sections}
    </div>

    <div class="footer">
        Generated by Embedded HIL Validation Framework
    </div>
</body>
</html>
"""