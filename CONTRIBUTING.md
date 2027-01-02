# Contributing to python-tabulate

Thanks for considering a contribution! Please read these guidelines first.

## Ground Rules

1. **Open an issue first.** Every bug fix or feature PR must reference a valid
   issue with a minimal reproduction case and the affected version or commit
   hash. No issue, no PR.
2. **One concern per PR.** Don't bundle unrelated changes. Don't reformat
   unrelated code. Don't mix lint/CI changes with functional changes.
3. **Maintain 100% coverage.** CI enforces `--cov-fail-under=100` (statement +
   branch). Add tests for any code you touch. Do not modify uncovered lines of
   code. If a path lacks coverage (for example, under optional dependencies or
   platform branches), add tests covering its existing behavior first.
4. **Never modify existing tests to make a breaking or unrequested behavior
   change pass.** Tests encode the library's behavioral contract. Existing test
   assertions may only be updated when the linked issue proves the prior
   expectation was a bug and a maintainer approves. Changing or deleting
   existing tests to force acceptance of a breaking change is grounds for
   immediate rejection.
5. **A person must be the author.** We accept contributions made with the help
   of AI. We do not accept automated contributions.
   - The author of the commits and the PR must be a person. That person must
     understand the change, answer review comments, and be responsible for the
     change. An account handle is sufficient. A real name is not necessary.
   - We use the commit author field to update the list of contributors. We
     cannot credit an AI agent there. You may name the agent in a
     `Co-authored-by` trailer or in the PR description.
   - We may reject a contribution that has an AI agent or a bot as an author.
     We reject it if it also has no linked issue or breaks another rule in this
     document. We may do this automatically.
   - An automated contribution is one that an agent or a bot submits without a
     responsible person. The work to process these contributions is more than
     their average value. An issue with a minimal reproduction case is more
     useful.
   - Agents that a maintainer launched may create and merge PRs.
6. **Maintain backward compatibility.** Inputs that an older version
   accepted must still work in the new version. Do not raise new exceptions
   and do not silently ignore previously valid inputs. The same input must
   produce the same output. If an output change is unavoidable, document it
   as a breaking change in the CHANGELOG. Document known edge cases and
   their workarounds. Every breaking change requires a clear reason and
   explicit maintainer approval. New formats or integrations need maintainer
   sign-off on the issue *before* opening a PR.
7. **Write clearly.** Use simple, direct language (ASD-STE100 style) for
   comments, docs, and commit messages. Use ASCII only. No emoji or
   pseudo-graphics unless the change itself requires them (for example,
   emoji/CJK rendering fixes).
8. **No paid solicitations.** Unsolicited paid, bounty, or commercial fix
   proposals are not accepted.

## Licensing of Contributions

By submitting a contribution, you confirm that:

- You have the legal right to submit it (it is your own original work, or you
  have permission from the copyright holder).
- It can be distributed under the project's MIT license without encumbrance.
  No third-party patents, copyrights, trademarks, or contractual restrictions
  that would prevent free use, modification, or redistribution.
- Any third-party code included is properly attributed and license-compatible
  with MIT.

## Development Setup

```shell
pip install pytest pytest-cov numpy pandas "wcwidth>=0.6.0" "ruff==0.15.4" pyarrow
pytest --doctest-modules --ignore benchmark --doctest-glob="README.md" \
    --cov=tabulate --cov-branch --cov-fail-under=100
ruff check . && ruff format --check .
```

## Supported Python Versions

Python 3.11+ (see `requires-python` in `pyproject.toml`). Keep code compatible
with the minimum version. `ruff` is pinned with `target-version = "py311"`.

## Pull Request Checklist

- [ ] Links to a valid issue with reproduction steps and version/commit hash
- [ ] Single concern (one bug fix or one feature)
- [ ] Tests added; 100% coverage maintained
- [ ] No existing tests modified to accommodate breaking changes
- [ ] `ruff check` and `ruff format --check` pass
- [ ] CHANGELOG updated if user-facing behavior changes
- [ ] Backward compatibility maintained, or breaking change documented and
      approved by a maintainer
- [ ] I have the right to submit this code under the MIT license
- [ ] The commit author is a person who is responsible for this change (help from AI is permitted)
