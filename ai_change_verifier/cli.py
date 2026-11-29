from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import sys

from .analyzer import analyze
from .report import report_markdown


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="ai-change-verifier",
        description="Produce verification evidence for code changes.",
    )
    parser.add_argument("--base", default="HEAD^", help="Base git revision")
    parser.add_argument("--head", default="HEAD", help="Head git revision")
    parser.add_argument("--test-command", help="Test command to execute in the repository")
    parser.add_argument("--format", choices=("markdown", "json"), default="markdown")
    parser.add_argument("--output", help="Write output to this file")
    parser.add_argument(
        "--summary",
        help="Append a Markdown report to this file (defaults to GITHUB_STEP_SUMMARY)",
    )
    args = parser.parse_args(argv)

    root = Path.cwd()
    try:
        report = analyze(root, args.base, args.head, args.test_command)
    except RuntimeError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 2

    output = (
        report_markdown(report)
        if args.format == "markdown"
        else json.dumps(report.to_dict(), indent=2)
    )
    if args.output:
        Path(args.output).write_text(output + "\n", encoding="utf-8")
    else:
        print(output)

    summary_path = args.summary or os.environ.get("GITHUB_STEP_SUMMARY")
    if summary_path:
        try:
            with Path(summary_path).open("a", encoding="utf-8") as summary:
                summary.write(report_markdown(report) + "\n")
        except OSError as error:
            print(f"Error writing Actions summary: {error}", file=sys.stderr)
            return 2

    return 1 if any(item.level == "error" for item in report.findings) else 0
