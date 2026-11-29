from pathlib import Path
import subprocess

from ai_change_verifier.analyzer import analyze


def git(repo: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True)


def test_analyze_reports_added_file_and_likely_test(tmp_path: Path) -> None:
    git(tmp_path, "init")
    git(tmp_path, "config", "user.email", "test@example.com")
    git(tmp_path, "config", "user.name", "Test")

    (tmp_path / "app.py").write_text("def add(a, b):\n    return a + b\n")
    (tmp_path / "test_app.py").write_text("def test_add():\n    assert True\n")
    git(tmp_path, "add", ".")
    git(tmp_path, "commit", "-m", "initial")
    base = subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=tmp_path, text=True
    ).strip()

    (tmp_path / "app.py").write_text("def add(a, b):\n    return a + b + 1\n")
    git(tmp_path, "add", "app.py")
    git(tmp_path, "commit", "-m", "change")
    head = subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=tmp_path, text=True
    ).strip()

    report = analyze(tmp_path, base, head)

    assert [item.path for item in report.files] == ["app.py"]
    assert any("Likely affected tests" == finding.title for finding in report.findings)


def test_test_command_failure_is_reported(tmp_path: Path) -> None:
    git(tmp_path, "init")
    git(tmp_path, "config", "user.email", "test@example.com")
    git(tmp_path, "config", "user.name", "Test")
    (tmp_path / "README.md").write_text("initial")
    git(tmp_path, "add", ".")
    git(tmp_path, "commit", "-m", "initial")
    base = subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=tmp_path, text=True
    ).strip()
    (tmp_path / "README.md").write_text("changed")
    git(tmp_path, "add", ".")
    git(tmp_path, "commit", "-m", "change")
    head = subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=tmp_path, text=True
    ).strip()

    report = analyze(tmp_path, base, head, "python -c 'raise SystemExit(3)'")

    assert any(finding.title == "Tests failed" for finding in report.findings)
