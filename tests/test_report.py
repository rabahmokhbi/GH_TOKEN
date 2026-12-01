from ai_change_verifier.analyzer import ChangedFile, Finding, Report
from ai_change_verifier.report import report_markdown


def test_report_escapes_special_characters_in_file_paths() -> None:
    report = Report(
        base="base",
        head="head",
        files=[ChangedFile("src/api|`v1`.py", "modified", 2, 1)],
        findings=[],
        test_command=None,
        test_result=None,
        test_exit_code=None,
    )

    markdown = report_markdown(report)

    assert r"\|" in markdown
    assert "``src/api\\|`v1`.py``" in markdown


def test_report_uses_a_safe_fence_for_test_output() -> None:
    report = Report(
        base="base",
        head="head",
        files=[],
        findings=[Finding("info", "Tests passed", "Exit code: 0")],
        test_command="pytest",
        test_result="output before\n```\n# not a heading",
        test_exit_code=0,
    )

    markdown = report_markdown(report)

    assert "````text\noutput before\n```\n# not a heading\n````" in markdown
