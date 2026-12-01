from pathlib import Path
import subprocess

from ai_change_verifier.analyzer import ChangedFile, analyze, likely_test_files
from ai_change_verifier.cli import main


def git(repo: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True)


def test_likely_test_files_uses_tracked_exact_names(tmp_path: Path) -> None:
    git(tmp_path, "init")
    git(tmp_path, "config", "user.email", "test@example.com")
    git(tmp_path, "config", "user.name", "Test")
    (tmp_path / "app.py").write_text("pass\n")
    (tmp_path / "test_app.py").write_text("pass\n")
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "app_test.py").write_text("pass\n")
    (tmp_path / "tests" / "test_application.py").write_text("pass\n")
    (tmp_path / ".venv").mkdir()
    (tmp_path / ".venv" / "test_app.py").write_text("pass\n")
    git(tmp_path, "add", "app.py", "test_app.py", "tests")
    git(tmp_path, "commit", "-m", "initial")

    results = likely_test_files(
        tmp_path, [ChangedFile("app.py", "modified", 1, 0)]
    )

    assert results == ["test_app.py", "tests/app_test.py"]


def test_analyze_reports_added_file_and_likely_test(
    tmp_path: Path, monkeypatch, capsys
) -> None:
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
    assert report.verification_status == "UNVERIFIED"
    assert report.to_dict()["verification_status"] == "UNVERIFIED"

    summary = tmp_path / "step-summary.md"
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("GITHUB_STEP_SUMMARY", str(summary))
    assert main(["--base", base, "--head", head]) == 0
    capsys.readouterr()
    assert "**Verification status: UNVERIFIED**" in summary.read_text()


def test_test_command_success_is_pass(tmp_path: Path, monkeypatch, capsys) -> None:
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

    report = analyze(tmp_path, base, head, "python -c 'print(\"tests passed\")'")

    assert report.verification_status == "PASS"
    assert report.test_exit_code == 0
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("GITHUB_STEP_SUMMARY", raising=False)
    assert main(
        [
            "--base", base, "--head", head,
            "--test-command", "python -c 'raise SystemExit(0)'",
        ]
    ) == 0
    capsys.readouterr()


def test_test_command_failure_is_reported(tmp_path: Path, monkeypatch, capsys) -> None:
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
    assert report.verification_status == "FAIL"
    assert report.test_exit_code == 3
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("GITHUB_STEP_SUMMARY", raising=False)
    assert main(
        [
            "--base", base, "--head", head,
            "--test-command", "python -c 'raise SystemExit(3)'",
        ]
    ) == 1
    capsys.readouterr()
