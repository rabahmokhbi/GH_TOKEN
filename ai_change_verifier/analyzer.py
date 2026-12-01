from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path
import re
import subprocess
from typing import Iterable

from .markdown import code_span


@dataclass(frozen=True)
class ChangedFile:
    path: str
    status: str
    additions: int
    deletions: int


@dataclass(frozen=True)
class Finding:
    level: str
    title: str
    detail: str


@dataclass(frozen=True)
class Report:
    base: str
    head: str
    files: list[ChangedFile]
    findings: list[Finding]
    test_command: str | None
    test_result: str | None
    test_exit_code: int | None

    @property
    def verification_status(self) -> str:
        if self.test_exit_code is None:
            return "UNVERIFIED"
        return "PASS" if self.test_exit_code == 0 else "FAIL"

    def to_dict(self) -> dict:
        report = asdict(self)
        report["verification_status"] = self.verification_status
        return report


def run_git(root: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", *args],
        cwd=root,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or f"git {' '.join(args)} failed")
    return result.stdout


def changed_files(root: Path, base: str, head: str) -> list[ChangedFile]:
    output = run_git(root, "diff", "--numstat", base, head)
    files: list[ChangedFile] = []
    for line in output.splitlines():
        parts = line.split("\t", 2)
        if len(parts) != 3:
            continue
        additions = int(parts[0]) if parts[0] != "-" else 0
        deletions = int(parts[1]) if parts[1] != "-" else 0
        path = parts[2]
        status_output = run_git(root, "diff", "--summary", base, head, "--", path)
        status = "modified"
        if "create mode" in status_output:
            status = "added"
        elif "delete mode" in status_output:
            status = "deleted"
        elif "rename from" in status_output:
            status = "renamed"
        files.append(ChangedFile(path, status, additions, deletions))
    return files


def is_source_file(path: str) -> bool:
    return Path(path).suffix.lower() in {
        ".py", ".js", ".jsx", ".ts", ".tsx", ".go", ".rs", ".java",
        ".c", ".cc", ".cpp", ".h", ".hpp", ".cs", ".rb", ".php", ".kt",
    }


def likely_test_files(root: Path, files: Iterable[ChangedFile]) -> list[str]:
    test_stems: set[str] = set()
    for item in files:
        if not is_source_file(item.path):
            continue
        stem = Path(item.path).stem.casefold()
        test_stems.update(
            {
                f"test_{stem}",
                f"{stem}_test",
                f"{stem}.test",
                f"{stem}.spec",
                f"test{stem}",
                f"{stem}test",
            }
        )

    if not test_stems:
        return []

    tracked_paths = run_git(root, "ls-files", "--cached").splitlines()
    return sorted(
        path for path in tracked_paths if Path(path).stem.casefold() in test_stems
    )


def analyze(root: Path, base: str, head: str, test_command: str | None = None) -> Report:
    files = changed_files(root, base, head)
    findings: list[Finding] = []

    if not files:
        findings.append(Finding("info", "No changed files", "The two revisions have identical file contents."))
    else:
        source_count = sum(is_source_file(item.path) for item in files)
        if source_count:
            tests = likely_test_files(root, files)
            if tests:
                findings.append(
                    Finding(
                        "info",
                        "Likely affected tests",
                        "Review these test files: " + ", ".join(code_span(path) for path in tests),
                    )
                )
            else:
                findings.append(
                    Finding(
                        "warning",
                        "No likely test files found",
                        "No test with a matching source filename was discovered.",
                    )
                )

        sensitive = [
            item.path for item in files
            if re.search(r"(auth|security|payment|billing|crypto|password|secret)", item.path, re.I)
        ]
        if sensitive:
            findings.append(
                Finding(
                    "warning",
                    "Sensitive paths changed",
                    "Changes require focused review: "
                    + ", ".join(code_span(path) for path in sensitive),
                )
            )

    test_result = None
    test_exit_code = None
    if test_command:
        completed = subprocess.run(
            test_command,
            cwd=root,
            shell=True,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            check=False,
        )
        test_result = completed.stdout.strip() or "(test command produced no output)"
        test_exit_code = completed.returncode
        level = "info" if completed.returncode == 0 else "error"
        title = "Tests passed" if completed.returncode == 0 else "Tests failed"
        findings.append(Finding(level, title, f"Exit code: {completed.returncode}"))
    else:
        findings.append(
            Finding(
                "warning",
                "Tests not run",
                "No test command was configured; verification status is UNVERIFIED.",
            )
        )

    return Report(base, head, files, findings, test_command, test_result, test_exit_code)
