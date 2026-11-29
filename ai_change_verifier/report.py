from __future__ import annotations

from .analyzer import Report


def report_markdown(report: Report) -> str:
    lines = [
        "## AI Change Verifier",
        "",
        f"**Comparing:** `{report.base}` -> `{report.head}`",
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
                f"| {item.status} | `{item.path}` | {item.additions} | {item.deletions} |"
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
        lines.extend(["", "<details>", "<summary>Test output</summary>", "", "```text", report.test_result, "```", "</details>"])

    return "\n".join(lines)
