# Maintainer review: `astanin/python-tabulate`

## Snapshot and scope

- **Review date:** 2026-12-29 (UTC), updated with independent second-pass verification and maintainer policy decisions.
- **Reviewed baseline:** `master` at `268615a5c27dc40e5c22454c07b44d5c50410da0` (compared against `v0.10.0` at `3b4cd50` and `dev/more-test-coverage` at `38c5029`).
- **Repository:** [astanin/python-tabulate](https://github.com/astanin/python-tabulate).
- **Backlog snapshot:** 80 open issues and 100 open pull requests targeting `master` (plus Draft PR #553 tracking this report).
- **Scope:** project health, `0.11.0` breaking-change inventory, test/coverage readiness, Python-version support, contribution governance, backlog triage, and a focused review of PR #498.
- **Change control:** this report is the only intended file on `vibe/dev-review-c5e2cc`. No source code, issue, or existing PR was modified during the review.

## Executive findings

1. **Strict maintenance execution order (maintainer policy):**
   - **Phase 1:** Reach **100% test coverage first**, blocking any changes to uncovered lines of code until they are covered.
   - **Phase 2:** Fix security issues, crashes, silent data-loss bugs, and accidental regressions.
   - **Phase 3:** Update support for recent Python versions (add Python 3.15 while maintaining backward compatibility across existing supported versions, including Python 3.10).
2. **100% coverage is much closer than `master` alone indicates.** On Python 3.12.16, `master` passes 382 tests (1 skipped) at **92%** branch-aware coverage (60 missed statements, 34 partial branches). However, the maintainer's own topic branch `dev/more-test-coverage` ([PR #421](https://github.com/astanin/python-tabulate/pull/421), `38c5029`) already reaches **96%** branch-aware coverage (404 passed, 1 skipped) with only **25 missed statements** and **23 partial branches** remaining.
3. **`master` already contains breaking changes for `0.11.0` (58 commits since `v0.10.0`) plus unintended regressions.** Intentional breaking changes (dropping `youtrack`, aliasing `github` to `pipe`, escaping `|` in `pipe`/`github`, always emitting `text-align: left` in `html`/`unsafehtml`/`moinmoin`, moving the CLI entry point to `tabulate.cli:_main`, requiring `wcwidth>=0.6.0` for `[widechars]`, and PEP 604 annotations requiring Python `>=3.10` at import time) make `0.11.0` a breaking release and must be thoroughly documented. Accidental regressions introduced in `v0.10.0..master`—notably post-padding `|` escaping that misaligns `pipe`/`github` columns, `DataRow` losing `namedtuple` unpacking/indexing/hashability, `tabulate._main` disappearing, and `cli._main` closing `sys.stdout` on in-process runs—should be repaired or explicitly decided before release.
4. **PR #498 confirms a high-availability OSC 8 ReDoS issue, but cannot be accepted as-is.** A 96-byte OSC 8 payload hangs `tabulate()` in exponential backtracking. However, [PR #498](https://github.com/astanin/python-tabulate/pull/498) has **no linked valid issue** (referencing only PRs #443 and #495), rejects valid hyphenated/empty OSC 8 parameters (`id=doc-1`, `id=`), uses a fragile wall-clock timing assertion (`elapsed < 1.0`), and has no CI checks. File a valid security/bug tracking issue and land a clean linear-time fix in Phase 2 once 100% coverage is enforced.
5. **Strict PR rejection rules eliminate most backlog noise.** Branch and burst analysis shows the majority (~65–75+) of open PRs are unsolicited AI/agent submissions (`batch21-*`, `big20-*`, `codex/*`, `patchpilot/*`, `cook/*`, and date-stamped multi-PR bursts). Under maintainer policy, **unsolicited AI contributions**, **PRs changing two or more unrelated things** (e.g., #455, #495, #533, #544, #546), **fix PRs that do not reference a valid issue** (e.g., #420, #447, #468 citing unrelated #440, #498, #533, #544), and **PRs changing project vision or unrelated code lines** must be rejected.

## 1. Current project state

| Area | Finding | Evidence |
|---|---|---|
| Packaging | `requires-python = ">=3.10"`; classifiers list 3.10 through 3.14; build backend migrated from `setuptools` to `flit_scm`. | `pyproject.toml:1-25` |
| Test environments | Tox lists `py310` through `py314`; GitHub Actions tests those versions on Linux, Windows, and macOS. | `tox.ini:10-20`; `.github/workflows/tabulate.yml:9-31` |
| Test style | Pytest runs unit tests, module doctests, and README doctests. CI installs NumPy, pandas, and `wcwidth>=0.6.0`. | `pyproject.toml:51-52`; `.github/workflows/tabulate.yml:24-31` |
| Coverage | CI uses `--cov=tabulate --cov-branch --cov-report=xml` and uploads to Codecov, with no failure threshold yet. | `.github/workflows/tabulate.yml:27-34` |
| Lint | Pre-commit pins Ruff `v0.15.4`, while `pyproject.toml` specifies `ruff>=0.15.4` and `tox -e lint` installs unpinned `ruff`. | `.pre-commit-config.yaml:1-5`; `pyproject.toml:41-49`; `tox.ini:31-36` |
| Contribution guidance | README requests tests, an explanation, and documentation updates (`README.md:1257-1271` also has stale lint/doctest commands). | `README.md:1209-1271` |
| Governance files | No `CONTRIBUTING.md`, `SECURITY.md`, PR template, or issue templates exist yet; `main-rules` ruleset (`2009736`) is disabled. | Repository inventory and GitHub rulesets API |

### Local verification (`master` vs. `dev/more-test-coverage`)

Both `master` (`268615a`) and the maintainer's coverage branch `dev/more-test-coverage` (`38c5029`, [PR #421](https://github.com/astanin/python-tabulate/pull/421)) were verified locally in an isolated virtual environment without writing bytecode or cache files into the checkout:

```console
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=. python -m pytest -q \
  --doctest-modules --ignore benchmark --doctest-glob="README.md" \
  --cov=tabulate --cov-branch --cov-report=term-missing
```

Environment: Python 3.12.16, pytest 9.2.0, pytest-cov 7.1.0, NumPy 2.6.0, pandas 3.1.2, pyarrow 27.0.0, and `wcwidth` 0.9.6.

| Metric | `master` (`268615a`) | `dev/more-test-coverage` (`38c5029`) |
|---|---:|---:|
| Collected | 383 | 405 |
| Passed | 382 | 404 |
| Skipped | 1 (`test_output.py:2843`) | 1 (`test_output.py:2843`) |
| Total statements | 958 | 946 |
| Missed statements | 60 | **25** |
| Total branches | 456 | 454 |
| Partial branches | 34 | **23** |
| Branch-aware coverage | **92%** | **96%** |

On `master`, file coverage is 91% for `tabulate/__init__.py`, 100% for `tabulate/cli.py`, and 0% for `tabulate/__main__.py`. On `dev/more-test-coverage` (which adds `test/test_no_wcwidth.py`, bytes/wrapping/format tests, and `# pragma: no cover` on import/entrypoint guards), `tabulate/cli.py` and `tabulate/__main__.py` are at 100%, leaving only 25 missed statements in `tabulate/__init__.py` (primarily defensive `TypeError`/`ValueError` guards, older `wcwidth` fallback without `wcwidth.width`, colored-float fallback, DataFrame multi-index name list handling, and the completely untested sequence-valued `intfmt` branch at lines 2352–2354).

Ruff `0.15.4` passed both `ruff check` and `ruff format --check` cleanly. Unpinned newer Ruff (`0.17.8`) reports lint and README formatting differences, confirming why Ruff must be pinned consistently across pre-commit, `pyproject.toml`, and `tox.ini`.

## 2. Unreleased `0.11.0` breaking changes and regressions (`v0.10.0..master`)

There are 58 commits on `master` since `v0.10.0` (`3b4cd50`, tagged 2026-03-04). Because several merged changes alter output formats, public types, or entry points, **`0.11.0` will be a breaking release**. Every retained breaking change must be explicitly documented in `CHANGELOG`, `README.md`, and release notes, while unintended regressions should be repaired in Phase 2 (after reaching 100% test coverage).

### Intentional breaking and behavioral changes to document for `0.11.0`

| Change on `master` | Compatibility impact | Required `0.11.0` documentation / action |
|---|---|---|
| **`youtrack` format removed** (`_table_formats["youtrack"]`) | Intentional breaking change: YouTrack changed its upstream table markup format, making the legacy `youtrack` wiki format obsolete (`tablefmt="youtrack"` is no longer in `tabulate_formats`). | Already noted in `CHANGELOG`; explain in release notes that YouTrack changed its table format and recommend `github` / `pipe` Markdown tables instead. |
| **`github` format aliased to `pipe`** (`_table_formats["github"] = _table_formats["pipe"]`) | `tablefmt="github"` now emits alignment colons (`\|:---\|---:\|`) instead of plain dashes (`\|---\|---\|`), and both `github` and `pipe` now backslash-escape literal `\|` characters. | Document both the separator-row change in `github` and backslash pipe-escaping in `github` and `pipe` (watch for callers that pre-escaped pipes). |
| **Explicit `text-align: left` in `html`, `unsafehtml`, and `moinmoin`** (`ebd50a7`) | Left-aligned cells now emit ` style="text-align: left;"` in HTML and `<style="text-align: left;">` in `moinmoin` (previously omitted). | `CHANGELOG` currently mentions only HTML; update `CHANGELOG` to also document `moinmoin`. |
| **`asciidoc` trailing whitespace stripped** (`3aa568c`) | Removes trailing spaces on `asciidoc` lines (fixes #408); snapshot tests expecting trailing spaces will differ. | Document under `asciidoc` output improvements in `CHANGELOG`. |
| **Direct `Decimal` formatting** (`tabulate/__init__.py:1351-1352`) | `Decimal` values use `format(val, floatfmt)` directly rather than converting via `float(val)`, preserving exact precision. | Document exact `Decimal` formatting behavior and format-specifier expectations. |
| **CLI moved to `tabulate.cli:_main` with new `--read` / `--headers` options** (`c327d6c`, `b47acc1`) | Console script entry point changed from `tabulate:_main` to `tabulate.cli:_main`; `--header` is deprecated in favor of `--headers` (`-1` kept); invalid `-f` or `-r` exits with code `3`. | Document `--header` deprecation, exit code `3`, and CSV/JSONL `--headers` syntax limitations (`,` and `:` in JSONL header mappings). |
| **Build backend & optional dependency floor** (`6050bef`, `pyproject.toml:1-31`) | Build backend is now `flit_scm:buildapi` (`flit_core>=3.12`, `flit_scm`); `tabulate[widechars]` now requires `wcwidth>=0.6.0`. | Document downstream packager build-dependency change (`flit_core` + `flit_scm`) and `wcwidth>=0.6.0`. |
| **Hard Python `>=3.10` import floor** (`2f7f69d`, `46c9fe3`) | Runtime PEP 604 union syntax (`rowfmt: DataRow \| Callable`) raises `TypeError` on Python <3.10 at import time (whereas `0.10.0` still ran on 3.9 despite metadata). | Document that Python `<3.10` can no longer import `tabulate`, and pin Ruff `target-version = "py310"` so future lint passes cannot raise the floor further. |

### Unintended regressions in `v0.10.0..master` to repair or explicitly decide before `0.11.0`

1. **Post-padding `|` escaping misaligns `pipe` and `github` tables (`46c9fe3`, `e6a24aa`):** `_build_simple_row()` (`tabulate/__init__.py:2507-2524`) applies `rowfmt.escape_map` *after* column widths and padding are computed. Every escaped `|` adds one extra `\` character without reducing padding or widening other rows/headers, causing misaligned vertical bars (already visible in `test_regression.py:596-600`, where the separator line is 15 chars wide while header/data rows are 16 chars wide; related to open [issue #244](https://github.com/astanin/python-tabulate/issues/244) for `latex`). Escaping must happen before width calculation, or this regression must be fixed in Phase 2 before shipping `0.11.0`.
2. **`DataRow` `namedtuple` compatibility break (`46c9fe3`):** Replacing `DataRow = namedtuple("DataRow", ["begin", "sep", "end"])` with a mutable 4-field `@dataclass` (`escape_map: dict = None`) broke 3-tuple unpacking (`begin, sep, end = fmt.datarow`), positional indexing (`fmt.datarow[0]`), `_replace()`, passing raw 3-tuples to `_build_simple_row()`, and hashability of `DataRow` and `TableFormat`. Subclassing `namedtuple("DataRow", ["begin", "sep", "end"])` with an optional `.escape_map` attribute attached in `__new__` (or explicitly documenting `DataRow` as a breaking API change if `@dataclass` is kept) should be addressed in Phase 2.
3. **Top-level `tabulate._main` symbol removed (`b47acc1`):** Callers or stale entry-point wrappers importing `from tabulate import _main` now fail with `ImportError`. Re-exporting `_main` (or a thin wrapper) in `tabulate/__init__.py` preserves compatibility at near-zero cost; otherwise document its removal.
4. **In-process CLI closes `sys.stdout` (`c327d6c`):** `with sys.stdout if outfile == "-" else open(outfile, "w") as out:` in `tabulate/cli.py:165` closes `sys.stdout` upon exiting the `with` block when `_main()` is called in-process with default stdout (`contextlib.nullcontext(sys.stdout)` avoids this).

## 3. Coverage and acceptance policy (Phase 1 priority)

Maintainer policy resolves any ordering ambiguity explicitly:

> **First, reach 100% test coverage, blocking any changes to uncovered LOC; then fix security issues and crashes; then update for recent Python versions.**

### Phase 1 execution plan

1. **Start from `dev/more-test-coverage` (PR #421):** Rebase the maintainer's 5 commits on `dev/more-test-coverage` (`38c5029`) onto `master` (`268615a`).
2. **Cover the remaining 25 statements and 23 partial branches without modifying uncovered production code:**
   - Add targeted unit tests for sequence-valued `intfmt` (`tabulate/__init__.py:2352-2354`), non-iterable `tabular_data` `TypeError` paths (`1480-1481`, `1504-1505`), malformed dict-like inputs (`1496`), multi-level DataFrame `index.name` lists (`1488`), empty list-of-dicts headers (`1547`), `NumPy` multi-element `_bool()` `ValueError` (`1424-1425`), colored-float formatting `ValueError`/`TypeError` fallback (`1345-1346`), `_asciidoc_row` invalid arity (`305`), `_CustomTextWrap` `width <= 0` (`2806`) and `width < 1` (`2748`), `_build_row(rowfmt=None)` / `_build_line(linefmt=None)` (`2534`, `2584`), and older-`wcwidth` fallback (`1116`, via monkeypatching `wcwidth` without `.width`).
   - Do **not** alter any uncovered lines of production code during Phase 1. Use `# pragma: no cover` only on genuinely unreachable import/entrypoint guards agreed by the maintainer.
3. **Enforce `--cov-fail-under=100` in CI:** Once both statement and branch coverage hit 100% across the combined test suite (including `test_no_wcwidth.py`), add `--cov-fail-under=100` to CI so no subsequent Phase 2 or Phase 3 PR can drop below 100%.

## 4. Backlog triage and strict PR compliance audit (Phase 2 priority)

### Mandatory PR acceptance gates

Per maintainer policy, every external PR must pass **all** of the following checks before code review:

1. **No unsolicited AI/agent contributions** and no changes altering project direction, vision, or unrelated lines.
2. **Single-concern rule:** Any PR that simultaneously changes two or more unrelated things **must be rejected**.
3. **Valid-issue rule:** Any fix PR that does not reference a valid issue **cannot be accepted**; the linked issue must provide a clear minimal reproduction case and the relevant commit/version reference so the problem is verified independently and alternative fixes can be considered.
4. **100% coverage rule:** No changes to uncovered LOC; 100% line and branch coverage must be maintained.

### Audit of highest-priority security, crash, and correctness items

| Priority | Problem / valid issue | Verification status | Existing PR compliance audit & recommended action |
|---|---|---|---|
| **P0** | **OSC 8 ReDoS** (`tabulate/__init__.py:798`) | Confirmed: 96-byte payload hangs `tabulate()` (>2.5 s subprocess timeout). Line 798 is covered. | **[PR #498](https://github.com/astanin/python-tabulate/pull/498) cannot be accepted as-is** (cites only PRs #443/#495—**no valid issue**; rejects valid hyphenated/empty OSC 8 params; uses flaky `elapsed < 1.0` test; no CI checks). Competing PRs **#495** (multi-concern, no issue, **still vulnerable to ReDoS**), **#475** (swallows adjacent BEL links, **still vulnerable to ReDoS**), and **#443** (removes capture groups) must also be rejected. **Action:** Open a maintainer tracking issue and land a clean linear-time fix in Phase 2. |
| **P1** | **[Issue #515](https://github.com/astanin/python-tabulate/issues/515): iterator rows with `headers="keys"`** | Confirmed `TypeError: object of type 'list_iterator' has no len()` at `tabulate/__init__.py:1573`. | PRs #516 and #548 both cite #515, but both come from multi-PR automated agent accounts (`thejedi433`, `OnlineBunker`). **Action:** Prefer a minimal 2-line maintainer fix + regression test referencing #515 in Phase 2. |
| **P1** | **[Issue #434](https://github.com/astanin/python-tabulate/issues/434): tuple `rowalign`** | Confirmed `TypeError: can only concatenate tuple (not "list") to tuple` in `_expand_iterable`. | **Reject #447** (`patchpilot/*` bot branch, no issue linked in body, no tests), **#437** (no tests), and **#468** (hallucinates unrelated [issue #440](https://github.com/astanin/python-tabulate/issues/440) *"Empty line handling fix"* instead of #434). PRs #436 and #472 cite #434; verify provenance or write a 1-line maintainer fix (`list(original)`). |
| **P1** | **[Issue #428](https://github.com/astanin/python-tabulate/issues/428) / [#448](https://github.com/astanin/python-tabulate/issues/448): `disable_numparse` with `maxcolwidths`** | Confirmed `ValueError: invalid literal for int() with base 10: '80,443'` (`numparse` passed positionally into `has_invisible` of `_type`). | **Reject #420** (no linked issue). Multiple overlapping AI/external PRs (#431, #449, #471, #473, #506) touch the same lines in `_wrap_text_to_colwidths`; write or select one minimal single-purpose fix referencing #428/#448 after Phase 1. |
| **P1** | **[Issue #429](https://github.com/astanin/python-tabulate/issues/429): pandas `NA` (`float32[pyarrow]`) with `maxcolwidths`** | Confirmed `TypeError: boolean value of NA is ambiguous` on pandas 3.1.2 + pyarrow 27.0.0. | **Reject #432** (explicitly self-described as prepared by an AI agent); #522 duplicates #432. **Action:** Land a minimal maintainer fix + regression test preserving the exact `float32[pyarrow]` DataFrame construction in Phase 2. |
| **P1** | **[Issue #508](https://github.com/astanin/python-tabulate/issues/508): grid formats silently drop rows across multiple `SEPARATING_LINE`s** | Confirmed silent data loss: `[['A'], SEPARATING_LINE, ['B'], SEPARATING_LINE, ['C'], ['D']]` drops `'C'` in `grid`. | PR #509 cites #508 (from multi-PR account `OnlineBunker`). **Action:** Land a focused fix + regression test referencing #508 in Phase 2. |
| **P1** | **[Issue #494](https://github.com/astanin/python-tabulate/issues/494): short `headers` silently drop trailing columns in ragged tables** | Confirmed silent data loss: `tabulate([['a'], ['b', 'KEEP']], headers=['tail'])` drops `'KEEP'`. | Issue #494 solicits a $50 payment; PR #504 cites #494. **Action:** Decline paid/bounty terms per policy and land a clean maintainer fix + regression test referencing #494 in Phase 2. |
| **P1** | **Edge-case crashes surfaced in [PR #533](https://github.com/astanin/python-tabulate/pull/533)** | Confirmed 3 crashes on `master`: `[1.5]` + `[10**400]` (`OverflowError`), `[[b"123"]]` + `intfmt=","` (`TypeError`), and `bytes` cell next to ANSI string (`TypeError`, touches uncovered lines `1345-1346`). | **Reject PR #533** under **both** rules: it bundles **four** unrelated changes (three crash fixes plus changing `_isnumber` semantics for `"+inf"`/`"+Infinity"`) and **refers to no valid issue**. **Action:** File separate valid issues for the reproducible crashes and fix them atomically after Phase 1 covers lines `1345-1346`. |
| **P1** | **Post-padding escaping misaligns `pipe`, `github`, and `latex` ([issue #244](https://github.com/astanin/python-tabulate/issues/244))** | Confirmed on `master`: `e6a24aa` extended #244's post-padding width bug to `pipe` and `github` (backslash-escaping `\|` after padding adds 1 char to row width). | [PR #445](https://github.com/astanin/python-tabulate/pull/445) references valid issue #244; evaluate or write a minimal maintainer fix before `0.11.0` so `github`/`pipe` tables align properly. |

### PRs to reject immediately under policy

- **Multi-concern / bundled PRs (must be rejected):** [PR #455](https://github.com/astanin/python-tabulate/pull/455) (Python 3.15 + lint Python bump + Ruff config/dependency removal; also no linked issue and failing `lint` CI), [PR #495](https://github.com/astanin/python-tabulate/pull/495) (BEL terminator + param regex; no issue, leaves ReDoS), [PR #533](https://github.com/astanin/python-tabulate/pull/533) (4 bundled changes, no issue), [PR #544](https://github.com/astanin/python-tabulate/pull/544) (bundled CLI overhaul + `showindex` separating-line fix, no issue), [PR #546](https://github.com/astanin/python-tabulate/pull/546) (auto-column-width feature bundled with Ruff version pinning).
- **Linter / style-churn sweeps touching unrelated lines:** [PR #423](https://github.com/astanin/python-tabulate/pull/423), [PR #454](https://github.com/astanin/python-tabulate/pull/454).
- **Unapproved new features and broad hot-path rewrites:** [Typst #439](https://github.com/astanin/python-tabulate/pull/439), [SQLite CLI #511](https://github.com/astanin/python-tabulate/pull/511), [Polars/Pydantic #512](https://github.com/astanin/python-tabulate/pull/512), [callable floatfmt #513](https://github.com/astanin/python-tabulate/pull/513), [footer rows #514](https://github.com/astanin/python-tabulate/pull/514), [auto widths #546](https://github.com/astanin/python-tabulate/pull/546), [matrix format #551](https://github.com/astanin/python-tabulate/pull/551), and broad performance rewrites (#435, #518, #543, #547).

Literal delimiter/escaping reports (#499, #501, #552) should be evaluated conservatively by format after Phase 1 and Phase 2 crashes are resolved, ensuring any escaping rule does not silently break backward compatibility or column width calculations.

## 5. Focused review: PR #498 OSC 8 ReDoS

**Verdict: confirmed security/availability defect; reject PR #498 under the valid-issue rule and land a cleaner maintainer fix under a tracked issue in Phase 2.**

### Problem and reachability

At `tabulate/__init__.py:788-807`, the baseline OSC 8 parameter fragment is:

```python
(\w+=\w+:?)*
```

Because `:?` is optional inside a repeated group, an unterminated sequence such as `"\x1b]8;a=" + "aaaa=" * N` permits exponentially many partitions across repetitions. The pattern is compiled for both `str` and `bytes` (`lines 806-807`) and reached during ordinary `tabulate()` calls via `_strip_ansi()` (`lines 1091-1094`), whole-table ANSI detection (`line 2325`), and `_CustomTextWrap` (`lines 2719, 2770-2775`). Note that line 798 and `_strip_ansi()` are already covered by existing tests, though Phase 1 global 100% coverage still runs first per maintainer policy.

### Severity

**High availability risk when untrusted table content is formatted** (CWE-1333 algorithmic-complexity DoS; no confidentiality, integrity, or code-execution impact). Local Python 3.12.16 baseline measurements:

| Payload | Bytes | Result inside `tabulate()` |
|---|---:|---:|
| `"\x1b]8;a=" + "aaaa=" * 6` | 37 | 0.0006 s |
| same, 8 repetitions | 47 | 0.0033 s |
| same, 10 repetitions | 57 | 0.0172 s |
| same, 12 repetitions | 67 | 0.1346 s |
| same, 14 repetitions | 77 | 1.2178 s |
| same, 18 repetitions | 96 | Exceeded subprocess timeout (>2.5 s / >5 s) |

### Review of PR #498 and technical recommendation

[PR #498](https://github.com/astanin/python-tabulate/pull/498) proposes `(\w+=\w+(?::\w+=\w+)*:?)?`. While that eliminates the missing-colon ambiguity:

1. **Policy disqualifier:** PR #498 does **not** reference a valid issue (only PRs #443 and #495) and has zero CI checks or reviews.
2. **Overly restrictive parameter alphabet:** `\w+=\w+` rejects valid, widely emitted OSC 8 parameters containing hyphens, dots, or empty values (e.g., `id=gcc-warning-1` from GCC/Clang/Rich/systemd, or `id=`). Replacing the parameter submatch with a bounded non-backtracking character class such as `([^\x1b;\x07]*)` (or printable ASCII excluding `;`) runs in guaranteed linear time with zero nested quantifiers, preserves all 4 capture group numbers (`group(1)` full sequence, `group(2)` params, `group(3)` URI, `group(4)` link text), and handles real-world OSC 8 parameters without backtracking.
3. **Capture-group & malformed-input semantics:** Moving from `(...)*` to a single group changes `group(2)` from "last `k=v` pair" to "full params string" (internal code only uses `group(1)` and `group(4)`), and stops stripping malformed colon-less adjacent pairs (`id=docsfoo=bar`). Both behaviors should be locked down with explicit unit tests on `str` and `bytes`.
4. **Test design:** Replace `assert elapsed < 1.0` (`time.perf_counter()`) with deterministic regex/output assertions across empty, single, multi-param, hyphenated, trailing-colon, malformed, `str`, and `bytes` inputs, paired with a generous subprocess timeout (`e.g., 2–5 s` on an `N >= 24` payload that would otherwise take hours).

## 6. Python-version and tooling update (Phase 3 priority)

Per [PEP 790](https://peps.python.org/pep-0790/) and the [Python developer guide](https://devguide.python.org/versions/):

| Python | Upstream status (2026-12) | Current `master` | Target after Phase 3 |
|---|---|---|---|
| 3.10 | End-of-life since 2026-10-01 | Included | **Keep supported** (backward compatibility) |
| 3.11 | Security maintenance | Included | Included |
| 3.12 | Security maintenance | Included | Included |
| 3.13 | Security maintenance | Included | Included |
| 3.14 | Bugfix maintenance | Included | Included |
| 3.15 | Stable (released 2026-10-09) | **Not included** | **Add in Phase 3** |
| 3.16 | Pre-release / development | Not included | Optional prerelease CI only |

### Recommendations

- **Execute after Phase 1 (100% coverage) and Phase 2 (security/crashes).**
- **Keep Python 3.10 supported** (`requires-python = ">=3.10"`): `tabulate` has zero mandatory runtime dependencies, so keeping 3.10 preserves backward compatibility at minimal cost. Set `target-version = "py310"` under `[tool.ruff]` and avoid `pyupgrade` sweeps that introduce newer syntax.
- **Add Python 3.15 cleanly in a dedicated single-purpose PR** updating `pyproject.toml` classifiers, `tox.ini` (`envlist`, `[gh]`, `py315`/`py315-extra`), and `.github/workflows/tabulate.yml`.
- **Reject PR #455 (root cause verified):** Inspection of PR #455's check metadata and diff confirmed that its failed `build (3.14)` check was the **`lint` workflow**, not `pytest`. Based on an older commit, PR #455 silently reverted `"B"` and `"C4"` from `[tool.ruff.lint]`, deleted `"ruff>=0.15.4"` from `pyproject.toml`, and removed `"E721"` from `ignore` (clashing with `type(x) is ...` checks in `tabulate/__init__.py`) while `tox -e lint` ran unpinned `ruff`. Because it bundles unrelated lint/dependency edits with Python 3.15 and lacks a linked issue, it must be rejected.
- **Pin Ruff `==0.15.4` consistently** across `.pre-commit-config.yaml`, `pyproject.toml`, and `tox.ini` in a standalone tooling PR (rejecting PR #546, which bundles Ruff pinning with an auto-width feature).

## 7. Branching policy

| Branch | Tip commit | Author & timestamp (UTC) | Verified status |
|---|---|---|---|
| `vibe/dev-review-c5e2cc` | `1683dca`+ | Maintainer review (2026-12-29) | Draft PR #553 holding this review report only |
| `dev/more-test-coverage` | `38c5029` | Sergey Astanin (2026-03-11 08:45:25) | **Maintainer-owned** coverage branch (PR #421); reaches 96% coverage |
| `master` | `268615a` | Sergey Astanin (2026-03-11 08:42:59) | Default branch (58 commits ahead of `v0.10.0`) |
| `dev/jsonl` | `5313627` | Sergey Astanin (2026-03-10 10:44:32) | Already merged into `master` via PR #419 (can be deleted) |
| `dev-ci-github-actions` | `1de0982` | Maintainer (2024-10-08 10:08:25) | Stale CI branch (can be archived/deleted after inspection) |

### Recommended branching model

- **Rebase and finish `dev/more-test-coverage` (PR #421) for Phase 1**, as it is already maintainer-authored (`astanin`) and contains clean, coverage-only work.
- Use short-lived `dev/<topic>` branches (or a maintainer-owned `dev` integration branch) for Phase 2 and Phase 3 changes, merging to `master` only when CI, lint, and `--cov-fail-under=100` pass.
- Enable and configure the currently disabled `main-rules` GitHub ruleset on `master` to require passing status checks (`pytest` matrix, `lint`, and 100% coverage) and block accidental force-pushes.

## 8. Contribution and AI governance

### Evidence from the current backlog

No `CONTRIBUTING.md`, `SECURITY.md`, or PR template currently exists. While a keyword search of open threads matches explicit AI mentions in 7 issues and 29 PRs, an audit of **branch names, commit timestamps, and submission bursts** across all 100 open PRs targeting `master` shows a much larger automated wave: roughly **65–75+ open PRs** exhibit automated agent/benchmark-farming signatures (`batch21-tabulate-245`, `big20-20261123-bde6-*`, `codex/*`, `patchpilot/*`, `cook/*`, date-stamped branches like `*-20261027` / `*-20261123`, hallucinated issue numbers such as PR #468 citing #440, and 3–4 simultaneous PRs per new account). [Issue #494](https://github.com/astanin/python-tabulate/issues/494) also solicits a $50 bounty for a bug fix.

### Mandatory contribution rules to publish (`CONTRIBUTING.md`, PR template, `SECURITY.md`)

1. **No unsolicited AI contributions:** Unsolicited AI/agent-generated PRs and automated benchmark/farming submissions are not accepted and will be closed without review.
2. **Valid issue required for all PRs:** Fix PRs that do not reference a valid issue cannot be accepted. Every bug issue must include a clear minimal reproduction case and the relevant commit/version reference so the defect can be verified independently and alternative fixes can be considered before choosing an implementation. Feature or refactoring PRs additionally require explicit maintainer sign-off on the issue *before* a PR is opened. (Document a private reporting path in `SECURITY.md` via GitHub Private Vulnerability Reporting, after which a tracking issue with a verified repro and commit reference is recorded for the fix.)
3. **Strict single-concern & minimal-diff rule:** Contributions that simultaneously change two or more unrelated things, reformat unrelated code lines, or alter linter/CI configuration alongside functional changes will be rejected.
4. **100% test coverage gate:** No changes to uncovered lines of code are permitted. Every PR must maintain 100% statement and branch coverage and include focused regression tests.
5. **Conservative scope & no unsolicited bounties:** `tabulate` prioritizes stability, backward compatibility, and support across Python versions over new table formats or third-party integrations. Unsolicited paid/bounty proposals are not accepted.

## 9. Prioritized action plan

1. **Publish governance & clean up non-compliant PRs:**
   - Add `CONTRIBUTING.md`, `.github/pull_request_template.md`, and `SECURITY.md` codifying the rules above, and enable the `main-rules` ruleset on `master`.
   - Bulk-close PRs that violate the single-concern rule (#455, #495, #533, #544, #546), lack a valid issue (#420, #447, #468, #498, #533, #544), come from unsolicited AI agent bursts, or add unapproved features/rewrites.
   - Delete merged/stale remote branches (`dev/jsonl`, and `dev-ci-github-actions` once verified unneeded) and close Draft PR #553 once this report has served its purpose (do not merge internal triage notes into `master`).
2. **Phase 1 — Reach 100% test coverage (blocking uncovered LOC modifications):**
   - Pin Ruff `==0.15.4` consistently in `tox.ini`, `pyproject.toml`, and `.pre-commit-config.yaml` (with `target-version = "py310"`).
   - Rebase `dev/more-test-coverage` (PR #421) onto `master`, write tests for the remaining 25 uncovered statements and 23 partial branches in `tabulate/__init__.py` without modifying uncovered logic, merge to `master`, and enforce `--cov-fail-under=100` in CI.
3. **Phase 2 — Fix security issues, crashes, silent data loss, and `0.11.0` regressions:**
   - Open a valid tracking issue for OSC 8 ReDoS and land a linear-time fix (e.g., `([^\x1b;\x07]*)` params) with `str`/`bytes` correctness tests and a subprocess timeout regression test.
   - Land atomic, single-issue fixes with regression tests for #515, #434, #428/#448, #429, #508, #494, and separately filed issues for the three verified #533 crash cases.
   - Fix `0.11.0` regressions before release: pre-padding character escaping for `pipe`/`github`/`latex` (#244), `DataRow` tuple/hashability backward compatibility (or explicit breaking-change documentation), `tabulate._main` re-export, and `cli.py` `sys.stdout` context handling.
4. **Phase 3 — Update for recent Python versions:**
   - Add Python 3.15 to `pyproject.toml`, `tox.ini`, and `.github/workflows/tabulate.yml` while keeping Python 3.10–3.14 green across Linux, Windows, and macOS.
5. **Phase 4 — Document `0.11.0` breaking changes & release:**
   - Audit and complete `CHANGELOG` and `README.md` (including `youtrack` removal, `github` → `pipe` alias + `\|` escaping, `html`/`unsafehtml`/`moinmoin` `text-align: left`, `Decimal` formatting, CLI `--headers` / exit code `3` / entry point, `flit_scm` build backend, `wcwidth>=0.6.0`, and Python `>=3.10` import floor; plus updating stale `README.md:1257-1271` contributor commands) before tagging `v0.11.0`.

## Independent verification summary

- **Coverage & Ruff verified:** Reproduced `master` (382 passed, 1 skipped, 92% branch-aware coverage) and verified `dev/more-test-coverage` (404 passed, 1 skipped, 96% branch-aware coverage, 25 missed statements); confirmed Ruff `0.15.4` passes cleanly.
- **OSC 8 ReDoS & P1 crashes verified:** Reproduced the 96-byte OSC 8 timeout via subprocess, verified all cited P1 crashes and data-loss bugs (#515, #434, #428, #429, #508, #494, #533), and identified competing OSC 8 PR flaws (#443, #475, #495).
- **PR #455 failure & PR compliance verified:** Confirmed PR #455 failed in the `lint` workflow due to reverting `[tool.ruff.lint]` rules (`E721`, `B`, `C4`) and `ruff>=0.15.4`; audited candidate PRs for missing/invalid issue references and multi-concern bundling.
- **`v0.10.0..master` diff audited:** Inventoried all 58 unreleased commits for `0.11.0` breaking changes and caught the post-padding `|` escaping misalignment, `DataRow` tuple break, `tabulate._main` removal, `moinmoin` changelog omission, and `cli.py` `sys.stdout` close bug.
- **Remaining administrator action:** Confirm and enable branch protection / the `main-rules` ruleset (`2009736`) directly in GitHub repository settings once the 100% coverage check is active.
