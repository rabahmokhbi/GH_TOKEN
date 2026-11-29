# AI Change Verifier

AI Change Verifier is an open-source CLI and GitHub Action that produces verification evidence for code changes. It identifies changed files, likely affected tests, sensitive paths, and test command results.

The goal is to provide actionable evidence rather than generic AI-generated review text.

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
      --output ai-change-verifier.md
```

## License

This project is licensed under the [MIT License](LICENSE).
