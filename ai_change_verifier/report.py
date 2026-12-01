from __future__ import annotations

from .analyzer import Report
from .markdown import code_fence, code_span


def report_markdown(report: Report) -> str:
    lines = [
        "## PR Test Summary",
        "",
        f"**Comparing:** {code_span(report.base)} -> {code_span(report.head)}",
        f"**Verification status: {report.verification_status}**",
        "",
        "### Changed files",
        "",
    ]
    if not report.files:
        lines.append("No changed files.")
    else:
        lines.append("| Status | File | + | - |")
        lines.append("|---|---|---:|---:|")
        for item in report.files:
            lines.append(
                f"| {item.status} | {code_span(item.path, in_table=True)} "
                f"| {item.additions} | {item.deletions} |"
            )

    lines.extend(["", "### Verification findings", ""])
    if not report.findings:
        lines.append("No findings.")
    else:
        for finding in report.findings:
            lines.append(
                f"- **{finding.level.upper()}** - {finding.title}: {finding.detail}"
            )

    if report.test_result is not None:
        fence = code_fence(report.test_result)
        lines.extend(
            [
                "",
                "<details>",
                "<summary>Test output</summary>",
                "",
                f"{fence}text",
                report.test_result,
                fence,
                "</details>",
            ]
        )

    return "\n".join(lines)
