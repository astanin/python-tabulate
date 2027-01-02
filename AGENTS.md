# AGENTS.md

**Authorization boundary:**

- If a maintainer launched you, you may create and merge PRs.
- If another person launched you, do not open a PR on your own. Help that
  person prepare the change. That person must review it, submit it, and be
  responsible for it.
- Set the commit author to the person who launched you. Do not use the name or
  email address of an agent. You may add the agent in a `Co-authored-by`
  trailer.
- See rule 5 in `CONTRIBUTING.md` for the full policy.

Guidance for AI coding agents working on this repository.

## Project

`python-tabulate` is a mature, popular Python library for pretty-printing
tabular data. It has zero mandatory runtime dependencies.

## Maintenance Priorities

1. Maintain 100% coverage before changing any uncovered code.
2. Fix security issues and crashes.
3. Maintain Python version support and backward compatibility.
4. Avoid unnecessary new features.

## Non-Negotiable Rules

1. **Never open a PR without a linked issue.** File an issue with a minimal
   reproduction case and the affected version or commit hash first.
   Maintainer-directed release, CI, or governance chores may omit an issue
   link when explicitly instructed by the maintainer.
2. **One concern per branch/PR.** No bundled changes, no drive-by reformatting.
3. **100% coverage is enforced.** Run tests with `--cov-fail-under=100` before
   pushing. Add tests for any code you touch. Do not modify uncovered lines of
   code. If a path lacks coverage (for example, under optional dependencies or
   platform branches), add tests covering its existing behavior first.
4. **Never modify existing tests to make a breaking or unrequested behavior
   change pass.** Tests encode the behavioral contract. Existing test
   assertions may only be updated when the linked issue proves the prior
   expectation was a bug and a maintainer approves. Altering tests to force
   acceptance is grounds for rejection.
5. **Don't add dependencies** unless explicitly requested.
6. **Don't introduce syntax newer than Python 3.11** (`target-version = "py311"`).
7. **Ensure you have the right to submit the code.** Contributions must be
   original or properly licensed, compatible with MIT, and free of third-party
   IP encumbrances.
8. **Use ASD-STE100 (Simplified Technical English)** for all comments,
   documentation, and commit messages. Use short sentences. Use active voice.
   Use simple, approved vocabulary. Avoid idioms, jargon, and ambiguous words.
   Write for non-native English speakers.
9. **Use ASCII only** in code, comments, documentation, and commit messages.
   No emoji, no pseudo-graphics (box-drawing characters, arrows), no non-ASCII
   symbols unless genuinely necessary for the change itself (for example, a
   fix for emoji or CJK rendering).
10. **Maintain backward compatibility.** Inputs that an older version
    accepted must still work in the new version. Do not raise new exceptions
    and do not silently ignore previously valid inputs. The same input must
    produce the same output. If an output change is unavoidable, document it
    as a breaking change in the CHANGELOG. Document known edge cases and
    their workarounds. Every breaking change requires a clear reason and
    explicit maintainer approval.
11. **Write CHANGELOG entries with one item per line.** Each entry must be
    a single line (or a single bullet). Do not wrap entries across multiple
    lines. This makes editing and merging easier and reduces conflicts.

## Commands

```shell
# Install dev dependencies
pip install pytest pytest-cov numpy pandas "wcwidth>=0.6.0" "ruff==0.15.4" pyarrow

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
- Unsolicited paid, bounty, or commercial fix proposals are not accepted.
