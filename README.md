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

## Install

```bash
python -m pip install .
```

## Use locally

```bash
ai-change-verifier --base origin/main --head HEAD
ai-change-verifier --base origin/main --head HEAD --test-command "pytest"
ai-change-verifier --base HEAD^ --head HEAD --format json
```

## GitHub Actions

Set `AI_VERIFIER_TEST_COMMAND` to your test command in the repository's Actions variables. If unset, the report is **UNVERIFIED** and the workflow does not run tests.

```yaml
- uses: actions/checkout@v4
  with:
    fetch-depth: 0
- run: python -m pip install .
- run: |
    ai-change-verifier \
      --base "origin/${{ github.base_ref }}" \
      --head "${{ github.sha }}" \
      --test-command "pytest" \
      --output ai-change-verifier.md \
      --summary "$GITHUB_STEP_SUMMARY"
```

## Help validate the idea

Have you had a real pull request where AI-generated or hand-written code passed review but failed later? [Share what happened and how you caught it](https://github.com/rabahmokhbi/GH_TOKEN/issues/new?template=use-case-feedback.yml). Concrete examples help prioritize the next feature.

## License

This project is licensed under the [MIT License](LICENSE).
