# Contributing to python-tabulate

Thanks for considering a contribution! Please read these guidelines first.

## Ground Rules

1. **Open an issue first.** Every bug fix or feature PR must reference a valid
   issue with a minimal reproduction case. No issue, no PR.
2. **One concern per PR.** Don't bundle unrelated changes. Don't reformat
   unrelated code. Don't mix lint/CI changes with functional changes.
3. **Maintain 100% coverage.** CI enforces `--cov-fail-under=100` (statement +
   branch). Add tests for any code you touch.
4. **No unsolicited AI-generated PRs.** Automated/benchmark-farming submissions
   will be closed without review.
5. **Be conservative.** This library prioritizes stability and backward
   compatibility over new features. New formats or integrations need maintainer
   sign-off on the issue *before* opening a PR.

## Development Setup

```shell
pip install pytest pytest-cov numpy pandas "wcwidth>=0.6.0"
pytest --doctest-modules --ignore benchmark --doctest-glob="README.md" \
    --cov=tabulate --cov-branch --cov-fail-under=100
ruff check . && ruff format --check .
```

## Supported Python Versions

Python 3.11+ (see `requires-python` in `pyproject.toml`). Keep code compatible
with the minimum version — `ruff` is pinned with `target-version = "py311"`.

## Pull Request Checklist

- [ ] Links to a valid issue with reproduction steps
- [ ] Single concern (one bug fix or one feature)
- [ ] Tests added; 100% coverage maintained
- [ ] `ruff check` and `ruff format --check` pass
- [ ] CHANGELOG updated if user-facing behavior changes
