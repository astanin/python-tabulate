# Contributing to python-tabulate

Thanks for considering a contribution! Please read these guidelines first.

## Ground Rules

1. **Open an issue first.** Every bug fix or feature PR must reference a valid
   issue with a minimal reproduction case. No issue, no PR.
2. **One concern per PR.** Don't bundle unrelated changes. Don't reformat
   unrelated code. Don't mix lint/CI changes with functional changes.
3. **Maintain 100% coverage.** CI enforces `--cov-fail-under=100` (statement +
   branch). Add tests for any code you touch.
4. **Never modify existing tests to make a breaking change pass.** Tests encode
   the library's behavioral contract. If a change breaks a test, the change is
   wrong — not the test. Changing or deleting existing tests to force acceptance
   of a breaking change is grounds for immediate rejection.
5. **Human-authored contributions only.** Non-maintainer PRs must be authored
   by a person who understands and can defend the change. Submissions generated
   by AI agents, bots, or automated tools — including high-volume automated
   submissions created to inflate contribution metrics — will be closed without
   review. Maintainers may use AI tools at their discretion.
6. **Be conservative.** This library prioritizes stability and backward
   compatibility over new features. New formats or integrations need maintainer
   sign-off on the issue *before* opening a PR.
7. **Write clearly.** Use simple, direct language (ASD-STE100 style) for
   comments, docs, and commit messages. Use ASCII only — no emoji or
   pseudo-graphics unless the change itself requires them (e.g., emoji/CJK
   rendering fixes).

## Licensing of Contributions

By submitting a contribution, you confirm that:

- You have the legal right to submit it (it's your own original work, or you
  have permission from the copyright holder).
- It can be distributed under the project's MIT license without encumbrance —
  no third-party patents, copyrights, trademarks, or contractual restrictions
  that would prevent free use, modification, or redistribution.
- Any third-party code included is properly attributed and license-compatible
  with MIT.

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
- [ ] No existing tests modified to accommodate breaking changes
- [ ] `ruff check` and `ruff format --check` pass
- [ ] CHANGELOG updated if user-facing behavior changes
- [ ] I have the right to submit this code under the MIT license
