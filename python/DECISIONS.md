# Python: decisions for the owner

Each item is a place where planar is inconsistent with itself, or a choice a
new Python project needs that planar does not settle. Evidence is from planar
`3beb9a9` ([sources](docs/sources.md)). Pick an option per item; the guide
then drops the **proposed** mark or adds the rule.

1. **Formatter.** None configured; files mix dense (`a=b`, `;`, one-line
   `if`) and spaced styles (144 vs 269 files). Options: ruff format / black /
   none, keep review-only. If one is adopted: reformat `evals/` once, or only
   new and touched files?
2. **Linter and line length.** None configured; `# noqa` in 4 files and
   `.ruff_cache/` in `.gitignore` suggest ad-hoc ruff. 396 of 413 files
   exceed 100 columns (longest 1 722). Options: ruff with a chosen rule set
   and limit (88 / 100 / 120 / none); import sorting on or off.
3. **Type checker.** None; 100 of 4 155 parameters annotated, 28 files use
   `from __future__ import annotations`. Options: mypy / pyright / none; if
   one, strict for new modules only, or for all public functions?
4. **Interpreter pin.** `requires-python = ">=3.12,<3.16"`, images pin
   3.12.12, no `.python-version`. Options: add `.python-version` (3.12, the
   floor, or newest supported); keep the floor at 3.12 or raise it to 3.14
   (enables `compression.zstd` without a guard).
5. **Data models.** One frozen dataclass; dicts everywhere else; pydantic
   only via Harbor. Options: dataclasses for new records / TypedDict for
   JSON shapes / pydantic / keep dicts with explicit validation.
6. **Direct dependencies.** `yaml` and `pydantic` are imported but arrive
   only through `harbor`. Options: declare every directly imported package
   in `pyproject.toml` / accept transitive imports.
7. **Test naming and test docstrings.** 71 of 208 `TestCase` classes end in
   `Test`/`Tests`; most test modules lack a docstring. Options: suffix
   required / forbidden / free; test module docstring required or not.
8. **Broad `except Exception`.** 23 sites, some returning `False` on any
   error (`lost_input_disposition.py`). Options: forbid outside top-level
   entry points / allow with a comment / leave to review.
9. **Logging.** Programs print JSON and write evidence files; `logging` is
   unused. Options: keep print/JSON for tools and require `logging` only for
   services / adopt `logging` everywhere.
10. **Portable tests that need host tools.** Two portable tests skip without
    Docker/Codex/Harbor binary, but the portable runner fails on skips.
    Options: move them to an opt-in or evidence suite / declare Docker and
    Codex required for `make evals-test`.
11. **Package layout and imports.** No `__init__.py`; imports by bare name via
    Makefile `PYTHONPATH`, `sys.path.insert` (60 files) and
    `spec_from_file_location` (26). Options for new projects: a real package
    (`src/<pkg>/` or `<pkg>/` with `__init__.py`, `python -m`) / keep flat
    modules on `PYTHONPATH`.
12. **Test runner.** unittest with a custom runner; pytest is ignored in
    `.gitignore` but never used. Options: unittest + a copy of the runner's
    count/skip policy / pytest with an equivalent plugin or flags.
13. **Subprocess timeouts.** About half of the `subprocess` calls pass
    `timeout=`. Options: require on every call / require only for calls that
    may block on the network or a child agent.
14. **File encoding.** 564 `read_text()` calls without `encoding=`; 13 pass
    it. Options: require `encoding='utf-8'` / rely on UTF-8 mode (default
    from Python 3.15).
15. **Duplicated verifier modules.** Byte-identical copies across cases
    (`safe_export.py` ×9), checked only for some cases. Options: require a
    packaging test for every copied bundle / generate the copies at freeze
    time / accept as frozen evidence.
16. **Make target names for a new project.** Planar prefixes `evals-`.
    Options: `setup`/`test`/`help` / `py-setup`/`py-test` / per-workspace
    prefix.
