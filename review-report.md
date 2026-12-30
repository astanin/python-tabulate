# Maintainer review: `astanin/python-tabulate`

## Snapshot and scope

- **Review date:** 2026-12-29 (UTC).
- **Reviewed baseline:** `master` at `268615a5c27dc40e5c22454c07b44d5c50410da0`.
- **Repository:** [astanin/python-tabulate](https://github.com/astanin/python-tabulate).
- **Backlog snapshot:** 80 open issues and 100 open pull requests; all 100 open PRs targeted `master`.
- **Scope:** project health, Python-version support, test/coverage readiness, contribution governance, backlog triage, and a focused review of PR #498.
- **Change control:** this report is the only intended file addition. No source code, issue, or existing PR was modified during the review.

This is an evidence review, not a merge approval. GitHub state and CI results can change after the snapshot; the independent reviewer should repeat the linked checks before making a decision.

## Executive findings

1. **Python support needs a deliberate update.** The project declares Python 3.10–3.14, while upstream Python 3.15 is stable and Python 3.10 reached end-of-life on 2026-10-01. Add 3.15 through packaging, tox, and CI; make any 3.10 removal an explicit compatibility/release decision.
2. **The test suite is green locally, but the proposed 100% coverage gate is not met.** On Python 3.12.16, 382 tests passed and 1 skipped, with 92% branch-aware coverage. The CI workflow uploads coverage but has no `--cov-fail-under=100` gate.
3. **PR #498 addresses a confirmed, potentially high-severity denial of service.** A 96-byte OSC 8 input exceeded a 5-second local timeout on the baseline. The proposed regex is a promising minimal fix, but the PR should receive changes before merging: compatibility semantics need review, the timing test is fragile, and no CI checks or reviews are reported.
4. **The backlog needs deduplication before acceptance.** Several crashes and OSC 8 fixes have multiple competing PRs. Confirmed crashes and data-loss reports should be prioritized over new formats, integrations, and broad performance rewrites.
5. **There is no documented branching or AI-contribution policy.** The README asks for tests, an explanation, and documentation updates, but there is no `CONTRIBUTING.md`, PR template, security policy, or AI-specific rule. `dev/more-test-coverage` is a topic branch for open PR #421, not a shared development branch.

## 1. Current project state

| Area | Finding | Evidence |
|---|---|---|
| Packaging | `requires-python = ">=3.10"`; classifiers list 3.10 through 3.14. | `pyproject.toml:12-23` |
| Test environments | Tox lists `py310` through `py314`; GitHub Actions tests those versions on Linux, Windows, and macOS. | `tox.ini:10-20`; `.github/workflows/tabulate.yml:9-31` |
| Test style | Pytest runs unit tests, module doctests, and README doctests. CI installs NumPy, pandas, and `wcwidth`. | `pyproject.toml:51-52`; `.github/workflows/tabulate.yml:24-31` |
| Coverage | CI uses `--cov=tabulate --cov-branch --cov-report=xml` and uploads to Codecov. | `.github/workflows/tabulate.yml:27-34` |
| Lint | Pre-commit pins Ruff 0.15.4, while the development dependency is `ruff>=0.15.4` and tox installs unpinned `ruff`. | `.pre-commit-config.yaml:1-5`; `pyproject.toml:41-49`; `tox.ini:31-36` |
| Contribution guidance | Tests, an explanation, and corresponding documentation are requested. | `README.md:1209-1219` |
| Governance files | No repository or owner-level `.github` contribution, AI, security, code-of-conduct, issue, or PR-template policy was found. | Repository file inventory and GitHub community profile |

### Local verification

The full suite was run in a temporary environment, without writing bytecode or pytest cache files into the checkout:

```console
PYTHONPATH=. python -m pytest -q \
  --doctest-modules --ignore benchmark --doctest-glob="README.md" \
  --cov=tabulate --cov-branch --cov-report=term-missing
```

Environment: Python 3.12.16, pytest 9.2.0, pytest-cov 7.1.0, NumPy 2.6.0, pandas 3.1.2, and `wcwidth` 0.9.6.

| Result | Value |
|---|---:|
| Collected | 383 |
| Passed | 382 |
| Skipped | 1 |
| Total statements | 958 |
| Missed statements | 60 |
| Branches | 456 |
| Partial branches | 34 |
| Branch-aware coverage | **92%** |

Coverage by file was 91% for `tabulate/__init__.py`, 100% for `tabulate/cli.py`, and 0% for `tabulate/__main__.py`. Codecov comments on reviewed PRs reported approximately 90.18–90.20% project coverage; the comment on PR #421 reported 94.92% at that PR's head. These figures are not directly comparable because dependency sets, platforms, and aggregation differ, but none establishes the requested 100% baseline.

Ruff 0.15.4 passed both `ruff check` and `ruff format --check`. Ruff 0.17.8 reported 269 lint errors and a README formatting difference. This is a reproducibility/maintenance issue, not evidence that the pinned project checks currently fail.

## 2. Python-version support

The [Python developer guide](https://devguide.python.org/versions/) and [PEP 790](https://peps.python.org/pep-0790/) establish the following status at the review date:

| Python | Upstream status | Current project support |
|---|---|---|
| 3.10 | End-of-life since 2026-10-01 | Included |
| 3.11 | Security maintenance | Included |
| 3.12 | Security maintenance | Included |
| 3.13 | Security maintenance | Included |
| 3.14 | Bugfix maintenance | Included |
| 3.15 | Stable; released 2026-10-09 | **Not included** |
| 3.16 | Pre-release/feature development | Not included |

### Recommendations

- Add Python 3.15 to the `pyproject.toml` classifiers, tox environment list and GitHub mapping, and the Actions matrix. Run the complete matrix before advertising support.
- Keep Python 3.10 temporarily if backward compatibility is the priority, but document that it is upstream-EOL. If the project instead follows upstream-supported versions, raise the minimum to 3.11 in a deliberate release with a changelog entry and migration note; do not drop it silently.
- Treat Python 3.16 as optional prerelease coverage until its release, rather than adding it as a supported classifier now.
- **Do not merge PR #455 as-is.** [PR #455](https://github.com/astanin/python-tabulate/pull/455) adds 3.15, but also changes the lint Python version, removes the Ruff development dependency, and changes lint selection/ignores. Its description is empty and one `build (3.14)` check failed; the three 3.15 matrix jobs passed. Split the version update from lint-policy changes and rerun all checks. The failed job log could not be retrieved (HTTP 410), so its root cause remains unassessed.
- Pin the intended Ruff version consistently, or upgrade Ruff in a separate maintenance PR with all resulting fixes reviewed. PR #546 mentions pinning Ruff but bundles it with an automatic-column-width feature; that maintenance change should be separated.

## 3. Coverage and acceptance policy

The requested rule—100% coverage before new features or behavior modifications—is not currently enforced or satisfied.

### Recommended gate

1. Define whether 100% means line coverage, branch coverage, or both; whether it is per Python/OS job or aggregated; and how optional NumPy/pandas/`wcwidth` paths are handled.
2. Add coverage-only tests on an isolated development/topic branch until the agreed global baseline reaches 100%. Do not exclude difficult modules merely to make the metric pass.
3. Add a CI failure threshold such as `--cov-fail-under=100` only after the baseline and matrix semantics are agreed. Require 100% coverage of new and changed lines/branches for every subsequent PR.
4. Keep coverage reports and required-check enforcement visible to contributors. The branch-protection API returned HTTP 403 during this review, so repository-level enforcement could not be confirmed; the listed `main-rules` ruleset is disabled.

There is a policy tension between “100% before behavior changes” and “security issues and crashes must be fixed.” The maintainer should decide it explicitly. A reasonable compromise is a narrow, reviewed security/crash hotfix exception requiring 100% coverage of the changed code and a full-suite run, while all features and non-urgent behavior changes wait for the global 100% baseline.

## 4. Backlog triage

### Highest-priority correctness and security items

| Priority | Item | Assessment and recommended action |
|---|---|---|
| P0 | [PR #498: OSC 8 catastrophic backtracking](https://github.com/astanin/python-tabulate/pull/498) | Confirmed locally; see the focused review below. Track it as a security issue, independently review the patch, and run CI/coverage before merging. |
| P1 | [Issue #515: iterator rows with `headers="keys"`](https://github.com/astanin/python-tabulate/issues/515) | Reproduced `TypeError: object of type 'list_iterator' has no len()`. PRs #516 and #548 overlap; select the smallest compatible fix with a regression test. |
| P1 | [Issue #434: tuple `rowalign`](https://github.com/astanin/python-tabulate/issues/434) | Reproduced `TypeError: can only concatenate tuple (not "list") to tuple`. PRs #436, #437, #447, #468, and #472 overlap; deduplicate before review. |
| P1 | [Issue #428: `disable_numparse` with `maxcolwidths`](https://github.com/astanin/python-tabulate/issues/428) | Reproduced `ValueError` for `"80,443"`. Multiple PRs (#431, #471, #473, #506, and others) address overlapping paths; choose one coherent fix rather than stacking patches. |
| P1 | [PR #533: edge-case crashes](https://github.com/astanin/python-tabulate/pull/533) | Reproduced `OverflowError` for a float mixed with `10**400` and `TypeError` for bytes with `intfmt`. The PR bundles four changes, including numeric-parsing behavior; split and review them independently. |
| P1 | [Issue #508: grid rows dropped](https://github.com/astanin/python-tabulate/issues/508) and [issue #494: short headers drop columns](https://github.com/astanin/python-tabulate/issues/494) | Reported silent data loss; prioritize reproduction and regression coverage. PRs #509 and #504 are candidates for focused review, not automatic acceptance. |
| P1 | [Issue #429: pandas `NA`](https://github.com/astanin/python-tabulate/issues/429) | The reporter records a crash with Python 3.11, pandas 3.0.3, and pyarrow 24.0.0. The exact reported construction also reproduced `TypeError: boolean value of NA is ambiguous` locally with pandas 3.1.2 and pyarrow 27.0.0. An alternative DataFrame construction rendered `nan`, so preserve the exact dtype/construction in the regression test and cover supported dependency versions. PRs #432 and #522 overlap; select one minimal fix. |

Literal delimiter/escaping reports—including #499, #501, #552, and PRs #519, #524, #537, and #538—also deserve correctness review because they can split or corrupt rendered cells. They should be grouped by output format and assessed for markup-injection impact and backward-compatible escaping rules.

### Features and broad changes to defer

Unless the maintainer explicitly approves roadmap demand, defer new features such as [matrix format #551](https://github.com/astanin/python-tabulate/pull/551), [automatic widths #546](https://github.com/astanin/python-tabulate/pull/546), [footer rows #514](https://github.com/astanin/python-tabulate/pull/514), [Polars/Pydantic support #512](https://github.com/astanin/python-tabulate/pull/512), [SQLite CLI input #511](https://github.com/astanin/python-tabulate/pull/511), and [Typst output #439](https://github.com/astanin/python-tabulate/pull/439). A linked issue is useful evidence, but is not by itself maintainer approval or evidence of broad demand.

Performance PRs #435, #518, #543, and #547 need representative benchmarks, behavior-equivalence tests, and the coverage gate. Broad CLI robustness PR #544 also bundles several independent behavior changes and should be split.

## 5. Focused review: PR #498 OSC 8 ReDoS

**Verdict: confirmed security problem; promising fix direction, but request changes before merge.**

### Problem and reachability

At `tabulate/__init__.py:788-807`, the baseline OSC 8 parameter fragment is:

```python
(\w+=\w+:?)*
```

It permits adjacent `key=value` pairs without the specified colon separator. A run of word characters can be partitioned between adjacent repetitions in many ways. When the rest of the OSC 8 sequence is unterminated, Python's backtracking regex engine can take exponential time.

The expression is compiled for both strings and bytes at lines 806-807. It is used by `_strip_ansi()` at lines 1091-1094, by the whole-table ANSI search at line 2325, and by wrapping code at lines 2719 and 2770-2775. Consequently, an attacker-controlled header or cell can reach the expensive search during ordinary `tabulate()` calls; this is not limited to a rarely used helper.

The contributor classifies the issue as CWE-1333. Independently, the observed behavior is an algorithmic-complexity denial of service.

### Severity

**High availability risk when untrusted table content is processed; not a universal critical rating.** A small input can occupy a CPU worker, and repeated requests could exhaust a service. There is no evidence in the reviewed material of confidentiality impact, integrity impact, or code execution. Applications using only trusted local data have lower exposure, so a single CVSS score should not be assigned without deployment context.

Local baseline measurements on Python 3.12.16 showed rapid growth (timing is illustrative, not a portable benchmark):

| Payload | Bytes | Result inside `tabulate()` |
|---|---:|---:|
| `"\x1b]8;a=" + "aaaa=" * 6` | 37 | 0.0006 s |
| same, 8 repetitions | 47 | 0.0033 s |
| same, 10 repetitions | 57 | 0.0172 s |
| same, 12 repetitions | 67 | 0.1346 s |
| same, 14 repetitions | 77 | 1.2178 s |
| same, 18 repetitions | 96 | Exceeded a 5 s subprocess timeout |

### Proposed fix

[PR #498](https://github.com/astanin/python-tabulate/pull/498) changes the fragment to:

```diff
-(\w+=\w+:?)*
+(\w+=\w+(?::\w+=\w+)*:?)?
```

The new expression requires colons between parameter pairs, keeps the parameter group optional, and uses a non-capturing inner repetition. In an in-memory comparison of the old and new compiled patterns, the tested no-colon, colon, and long-word attack inputs completed quickly with the new pattern, including 500 kB inputs. This is a sanity check, not a proof that every possible input is linear-time.

Valid no-parameter, one-parameter, multi-parameter, and trailing-colon examples matched under both patterns and produced the same visible link text in the probe. Valid string and byte examples also matched under the proposed pattern.

### Compatibility findings

1. **Capture numbering is unchanged, but capture semantics are not identical.** For `id=docs:foo=bar`, the old repeated capturing group reports group 2 as `foo=bar` (the last repetition), while the new group reports `id=docs:foo=bar` (the complete parameter string). Internal callers inspected here use group 1 or group 4, so no internal break was demonstrated; nevertheless, the PR statement that capture groups are “unchanged” needs qualification and a regression test or an explicit compatibility decision.
2. **Previously accepted malformed input changes behavior.** For adjacent pairs without a colon (`id=docsfoo=bar`), the old pattern matched and stripped the link, while the proposed pattern did not match. This may be correct because the source comment and OSC 8 syntax call for colon-separated pairs, but it is a behavior change and should be documented and tested rather than described as fully backward-compatible.
3. **This is not a complete OSC 8 repair.** BEL terminators, punctuation in parameters, independent hyperlink sequences, and wrapping are addressed by overlapping PRs #443, #462, #475, #495, and #541. The selected final patch must preserve the ReDoS fix when those changes are combined.

### Test and process review

- The added test asserts `elapsed < 1.0` using `time.perf_counter()`. That is vulnerable to slow or loaded CI workers and covers only one payload. Prefer a portable subprocess timeout or a separately identified security benchmark, plus deterministic correctness assertions.
- Add cases for no parameters, one and multiple parameters, trailing colons, malformed/no-colon input, strings and bytes, and preservation of visible output. Explicitly assert the intended group-2 behavior if it matters to compatibility.
- The PR is based on the reviewed `master` commit and is mergeable, but GitHub reported **no checks, no reviews, and no linked issue**. Mergeability is not validation. Require the full supported Python/OS matrix, lint, coverage, and an independent security review.
- If the project adopts an issue-first contribution rule, document a security-reporting exception or create/link the appropriate security issue rather than bypassing governance silently.

## 6. Branching policy

No written branching policy was found. The default branch is `master`, and every open PR in the snapshot targets it.

| Branch | Tip commit | Committer timestamp (UTC) | Interpretation |
|---|---|---|---|
| `dev/more-test-coverage` | `38c5029` | 2026-03-11 08:45:25 | Newest branch-tip timestamp; head of open PR #421 |
| `master` | `268615a` | 2026-03-11 08:42:59 | Default branch |
| `dev/jsonl` | `5313627` | 2026-03-10 10:44:32 | Merged JSONL/CSV work |
| `dev-ci-github-actions` | `1de0982` | 2024-10-08 10:08:25 | Old CI work |

Thus `dev/more-test-coverage` is newest **by branch-tip commit timestamp**, but PR #421's December 4 update was PR activity, not a newer commit. It should not be treated as a general-purpose integration branch without reviewing its diff.

### Recommended policy

- Use a maintainer-owned `dev` integration branch, or fresh isolated `dev/<topic>`/review branches with PRs against that integration branch. Merge to `master` only through the agreed release process.
- Require a focused diff, linked issue or documented security exception, tests, documentation where applicable, CI, and coverage review before merging.
- Do not build unrelated work on PR #421's branch or modify an existing contributor's PR without coordination.
- Do not infer that `master` is unprotected: the protection query was inaccessible (HTTP 403), and the visible ruleset is disabled.

## 7. AI and contribution policy

### What exists now

There is no explicit AI-contribution policy in the repository or the owner's `.github` repository. The README's general contribution request is the only relevant written guidance found. There is also no documented policy on unsolicited PRs, paid contributions, or changes that conflict with project vision/roadmap.

A textual search of open issue/PR bodies and issue comments found AI/agent-related references in **7 issues and 29 PRs**. Examples include [issue #428](https://github.com/astanin/python-tabulate/issues/428) (“generated with AI”), [issue #460](https://github.com/astanin/python-tabulate/issues/460) (Codex assistance), [PR #432](https://github.com/astanin/python-tabulate/pull/432) (prepared by an AI agent), and [issue #508](https://github.com/astanin/python-tabulate/issues/508) (AI-assisted investigation). GitHub open-issue/PR searches returned no Claude matches. These searches do not establish authorship, cover every review comment or closed item, or justify rejecting a contribution solely because AI was used.

[Issue #494](https://github.com/astanin/python-tabulate/issues/494) also asks whether the maintainer would pay $50 for a fix, demonstrating why compensation/commercial contributions need an explicit policy.

### Recommended policy to consider

1. **Issue-first for ordinary changes:** require an issue or maintainer approval before unsolicited feature/refactor PRs. Always welcome reproducible security and crash reports, with a documented expedited path.
2. **AI disclosure and human accountability:** require contributors to disclose material AI assistance and identify the human who reviewed, tested, and takes responsibility for the diff. Decide explicitly whether agent names/co-authors and particular tools (including Claude) are permitted; do not rely on detection or attribution alone.
3. **Provenance and license:** require contributors to confirm they have the right to submit the code and that generated material does not introduce unknown license or confidentiality obligations.
4. **Roadmap control:** require maintainer approval for new formats, dependencies, public API changes, and broad refactors. Small, compatible security/crash fixes take precedence over vocal feature requests.
5. **Compensation:** state whether paid/bounty/commercial contributions are accepted and how they are reviewed; apply the rule consistently and prospectively.
6. **Publish the rules:** add `CONTRIBUTING.md`, a PR template, and `SECURITY.md`, then link them from the README. These are proposed rules, not restrictions that currently exist.

## 8. Prioritized action plan

1. **Governance and measurement first:** agree on the development-branch model, contribution/AI/paid-contribution rules, and the exact 100% coverage definition.
2. **Security hotfix:** independently validate and land a minimal ReDoS fix for #498 on an isolated development branch, with robust string/byte regressions, full CI, and explicit compatibility decisions.
3. **Crash and data-loss fixes:** reproduce and deduplicate #515, #434, #428, #429, #533, #508, and #494; prefer small backward-compatible patches with regression tests over bundled rewrites.
4. **Maintenance update:** add Python 3.15 and make Ruff reproducible in separate reviewable PRs; decide Python 3.10 support explicitly.
5. **Coverage completion:** reach the agreed global 100% baseline before accepting features or non-urgent behavior changes.
6. **Backlog cleanup:** consolidate duplicate PRs, defer low-demand features and broad performance work, and record maintainer decisions so contributors receive consistent answers.

## Independent reviewer checklist

- Repeat the local pytest/coverage command and compare the dependency versions and Codecov aggregation before relying on the percentage.
- Reproduce the #498 payload with a subprocess timeout; test the actual PR head, not only the in-memory pattern comparison used for this report.
- Decide whether no-colon OSC 8 input and group-2 capture semantics are compatibility requirements.
- Inspect the actual PR #498 CI runs and the failed PR #455 job; this review could not retrieve the latter's log.
- Confirm branch protection and required checks directly with a repository administrator.
- Treat AI-search counts as textual evidence only, and make the proposed governance rules an explicit maintainer decision.
