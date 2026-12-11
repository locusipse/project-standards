# Sources and scope

Extracted on 2026-12-06 from the clean local checkout of
[locusipse/planar](https://github.com/locusipse/planar) at commit
[`3beb9a99af9f82f6f92f8543bd3296eb64b193a9`](https://github.com/locusipse/planar/tree/3beb9a99af9f82f6f92f8543bd3296eb64b193a9).
All paths below are relative to that revision. Planar was then the only
Python in the organization: 413 tracked `.py` files, 411 under `evals/` and two
under `plugins/planar/scripts/`. The evaluation workspace and the spec plugin
have since left planar's default branch; their last versions are at tag
[`planar-plugin-v0.1.0`](https://github.com/locusipse/planar/tree/planar-plugin-v0.1.0).
Counts were taken with `git grep` and an `ast` walk over every tracked file;
nothing was executed in planar.

No owner decision about Python exists yet. Rules restating planar's
`AGENTS.md`, its Makefile or its config are sourced; rules generalized from
consistent code are sourced to that code; everything else is marked
**proposed** in the guide or listed in [DECISIONS.md](../DECISIONS.md).

## Source map

| Rule (guide section) | Source |
|---|---|
| Python ≥3.12, <3.16; pinned direct dependency | `evals/pyproject.toml` |
| uv, committed lock, `--locked` everywhere | `evals/uv.lock`, `Makefile` (`evals-setup`, `evals-test`, `evals-evidence-test`, `evals-plan`, `evals-run`), `AGENTS.md` "Development commands" |
| Interpreter pinned by digest in images | `evals/planar/cases/*/tests/Dockerfile`, `cases/cross-host-handoff/agent-image/Dockerfile` |
| Shipped scripts: stdlib only, shebang, manual in docstring, exit codes | `plugins/planar/scripts/watchdog.py`, `plugins/planar/scripts/introspect-digest.py` |
| Version-guarded optional import | `introspect-digest.py` (`compression.zstd`) |
| Runtime version check of dependencies | `evals/planar/experiments/schema2_projection.py` |
| Layout: flat modules per area, tests beside | `git ls-files evals/planar/{adapters,experiments}` |
| Case directories, `tests/` as verifier bundle, byte-identical copies | `evals/planar/cases/clean-work-review/` and `test_packaging.py`; `docs/evals/harness.md` |
| Opt-in controls | `cases/cross-host-handoff/controls/docker_transition.py`, `cases/installed-role-smoke-v2/controls/` |
| Naming | All files (0 camelCase function definitions; 982 `UPPER_SNAKE` constants; 411 `_private` functions) |
| Quotes, f-strings, four spaces, no trailing whitespace | All files (57 054 single-quoted vs 176 double-quoted strings; 0 tab-indented files; 0 files with trailing whitespace) |
| `ValueError` and its subclasses for contract failures | All files (2 591 `raise ValueError`; `Contradiction`, `Incomplete`, `MissingEvidence`, `InvalidBehavior`, `PacketError` all derive from `ValueError`) |
| `raise … from exc`; specific `except` tuples | 224 chained raises; `evals/planar/adapters/eval_context.py` `_yaml` |
| `BaseException` only to record and re-raise | `evals/planar/adapters/launch.py` (lines 779, 1059), `smoke_claude.py`, `lost_input_disposition.py` |
| Frozen dataclass with digest | `evals/planar/adapters/eval_context.py` `Context` |
| pathlib, UTC time | 290 files use `Path(`; 37 files use `datetime.now(timezone.utc)`, none naive |
| Canonical JSON and SHA-256 | `evals/planar/adapters/candidate.py`, `eval_context.py` `digest` (203 `sort_keys=True` lines) |
| Exclusive and atomic writes | `evals/planar/adapters/guarded_docker.py` (`O_EXCL`, `fsync`); `watchdog.py` and `handoff_agent.py` (`os.replace`) |
| Subprocess argument lists, `check=True` | 118 of 133 `subprocess.run(` calls open with `[`; 0 `shell=True`; 85 `check=True` |
| Entry points | `adapters/launch.py` `main`, `experiments/cli.py`, `adapters/candidate.py` |
| Module docstrings citing specs | 306 of 413 files have a docstring; 58 cite spec IDs, 120 cite task IDs; `eval_context.py`, `candidate.py`, `watchdog.py` |
| Docs updated with behaviour | `AGENTS.md` "Documentation" |
| unittest, temp dirs, env isolation, `assertRaisesRegex`, `subTest` | `evals/planar/adapters/test_eval_context.py`, `test_watchdog.py`; counts in [testing](testing.md) |
| Explicit discovery, counts, skips fail | `evals/planar/adapters/eval_test_suite.py`; `evals/README.md` |
| Run output outside the tree | `.gitignore`; `evals/README.md` output roots |
| `.gitignore` copy | Root `.gitignore`, Python sections |

## Exceptions in the code

- **Shipped scripts are named `kebab-case.py`** (`introspect-digest.py`).
  They are run, never imported, so the module-name rule does not bite.
- **Duplicate modules.** `safe_export.py` exists in 9 identical copies,
  `candidate.py` in 5, `check_provenance.py` in 2, plus per-case copies of
  `native.py`, `capture.py`, `boundary.py` and others. They are frozen
  verifier inputs for Harbor cases; `test_packaging.py` checks some of them.
  Each case also redefines its own `MissingEvidence` / `InvalidBehavior`
  (12 copies each) so that it stays self-contained.
- **Broad catches returning a value:** `except Exception: return False` in
  `adapters/lost_input_disposition.py` (lines 435, 473) and
  `cases/cross-host-handoff/capture.py`.
- **Portable tests that skip** when Docker, Codex or the Harbor executable
  is missing (`test_portable_native_path.py`, `test_launch_claude.py`),
  although the portable runner fails on skips.
- **Python 3.14 feature in a script that the workspace pins to 3.12:**
  guarded, see `introspect-digest.py`.

## Observed patterns, not rules

- No line-length limit: 396 of 413 files have a line over 100 columns; the
  median file's longest line is 173 columns, the longest 1 722.
- Dense statements: 4 763 one-line compound statements, 2 489 lines joining
  statements with `;`, 144 files mostly without spaces around `=`.
- Imports: 709 function-local imports; 25 comma-joined `import` lines;
  groups not sorted.
- Module loading: no `__init__.py`; modules found through `PYTHONPATH` set in
  the Makefile, `sys.path.insert` (60 files) and
  `importlib.util.spec_from_file_location` (26 files).
- Type hints in 28 files only (100 of 4 155 parameters annotated).
- Only one dataclass; records are dicts. `pydantic` appears only as Harbor's
  models.
- `logging` is not used for the program's own output.
- `encoding=` is passed in 13 lines; 564 `read_text()` calls rely on the
  default encoding.
- Test classes: 71 of 208 end in `Test`/`Tests`.
- Leftover tool traces: `.ruff_cache/`, `.mypy_cache/`, `.pytest_cache/` in
  `.gitignore` and `# noqa` in four files, with no tool configured.

## Evidence boundaries

Not every file was read; counts are textual and approximate (a call spread
over several lines may hide its `timeout=`). The eval workspace is
development tooling around one product, under heavy evidence and provenance
requirements; some of its habits (frozen copies, per-case exception
classes, evidence-gated suites) follow from that and are recorded here, not
prescribed for every Python project. Re-extract against a new planar
revision before changing a rule, and record the revision here.
