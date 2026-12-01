# AI Change Verifier

**Know whether your code change was actually tested.** AI Change Verifier is a small CLI and GitHub Action for pull requests. It summarizes changed files, points out likely related tests and sensitive paths, and can run a test command you configure.

It reports **PASS** when the configured test command succeeds, **FAIL** when it fails, and **UNVERIFIED** when no test command is configured. GitHub Actions gets a Markdown report in the job summary.

> **Scope:** This tool does not generate tests or prove that code is correct. PASS means only that the configured command exited successfully.

## Example report

```markdown
## AI Change Verifier

**Comparing:** `origin/main` -> `HEAD`
**Verification status: PASS**

### Changed files

| Status | File | + | - |
|---|---|---:|---:|
| modified | `src/checkout.py` | 12 | 3 |

### Verification findings

- **INFO** - Likely affected tests: `tests/test_checkout.py`
- **INFO** - Tests passed: Exit code: 0
```

## Quick start: GitHub Actions

The Action runs on your GitHub-hosted runner, so it can use the tools and dependencies you have already installed. Check out full history so the base revision is available, install your project and test dependencies, then add:

```yaml
- uses: actions/checkout@v4
  with:
    fetch-depth: 0
- uses: actions/setup-python@v5
  with:
    python-version: "3.12"
- run: python -m pip install -r requirements.txt
- uses: rabahmokhbi/AI-Change-Verifier@main
  with:
    base: origin/${{ github.base_ref }}
    head: ${{ github.sha }}
    test-command: pytest
```

Replace the dependency-install step and test command with the ones your project uses. The Action adds a Markdown report to the job summary. If you omit `test-command`, the status is **UNVERIFIED**.

## Install for local use

```bash
git clone https://github.com/rabahmokhbi/AI-Change-Verifier.git
cd AI-Change-Verifier
python -m pip install .
```

## Use locally

```bash
ai-change-verifier --base origin/main --head HEAD
ai-change-verifier --base origin/main --head HEAD --test-command "pytest"
ai-change-verifier --base HEAD^ --head HEAD --format json
```

## Help validate the idea

Have you had a real pull request where AI-generated or hand-written code passed review but failed later? [Share what happened and how you caught it](https://github.com/rabahmokhbi/AI-Change-Verifier/issues/new?template=use-case-feedback.yml). Concrete examples help prioritize the next feature.

## License

This project is licensed under the [MIT License](LICENSE).
