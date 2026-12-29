# AGENTS.md

Guidance for AI coding agents working on this repository.

## Project

`python-tabulate` — a mature, popular Python library for pretty-printing
tabular data. Zero mandatory runtime dependencies. Priorities: stability,
backward compatibility, and broad Python version support over new features.

## Non-Negotiable Rules

1. **Never open a PR without a linked issue.** File an issue with a minimal
   reproduction first.
2. **One concern per branch/PR.** No bundled changes, no drive-by reformatting.
3. **100% coverage is enforced.** Run tests with `--cov-fail-under=100` before
   pushing. Add tests for any code you touch.
4. **Don't add dependencies** unless explicitly requested.
5. **Don't introduce syntax newer than Python 3.11** (`target-version = "py311"`).

## Commands

```shell
# Full test suite with coverage gate
pytest --doctest-modules --ignore benchmark --doctest-glob="README.md" \
    --cov=tabulate --cov-branch --cov-fail-under=100

# Lint (pinned version)
ruff check . && ruff format --check .
```

## Branch Naming

Use `dev/<short-description>` for topic branches. Never commit directly to
`master`.

## What Not To Do

- Don't add new table formats or third-party integrations without maintainer
  sign-off on an issue first.
- Don't reformat or modernize code outside the scope of your fix.
- Don't submit automated/benchmark-farming PRs — they will be closed.
