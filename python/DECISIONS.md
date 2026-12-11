# Python: open decisions

Questions about the Python rules that are not settled. When one is decided,
the guide states the rule (or drops the *proposed* status) and this list
drops the item.

1. **Formatter.** None is chosen. Options: ruff format / black / none, keep
   review-only. If one is adopted: reformat an existing tree once, or only
   new and touched files?
2. **Linter, line length and import order.** None is chosen. Options: ruff
   with a chosen rule set and limit (88 / 100 / 120 / none); import sorting
   on or off.
3. **Type checker.** None is chosen. Options: mypy / pyright / none; if one,
   strict for new modules only, or for all public functions?
4. **Interpreter pin.** Options: add `.python-version` (the floor, or the
   newest supported); keep the floor at 3.12 or raise it to 3.14 (which
   allows `compression.zstd` without a guard).
5. **Data models.** Options: dataclasses for new records / TypedDict for
   JSON shapes / pydantic / plain dicts with explicit validation.
6. **Direct dependencies.** A package imported directly may arrive only as a
   dependency of another. Options: declare every directly imported package
   in `pyproject.toml` / accept transitive imports.
7. **Test naming and test docstrings.** Options: a `Test` suffix on
   `TestCase` classes required / forbidden / free; a test module docstring
   required or not.
8. **Broad `except Exception`.** Options: forbid outside top-level entry
   points / allow with a comment / leave to review.
9. **Logging.** Options: keep printed JSON for tools and require `logging`
   only for services / adopt `logging` everywhere.
10. **Portable tests that need host tools.** A test in the portable suite
    that skips without Docker or another host binary makes a gate that fails
    on skips require that tool. Options: move such tests to an opt-in or
    evidence suite / declare the tools required for the test target.
11. **Package layout and imports.** Options for new projects: a real package
    (`src/<pkg>/` or `<pkg>/` with `__init__.py`, run with `python -m`) /
    flat modules on `PYTHONPATH`, with no `sys.path.insert` or
    `spec_from_file_location`.
12. **Test runner.** Options: unittest with a runner that enforces counts
    and the skip policy / pytest with an equivalent plugin or flags.
13. **Subprocess timeouts.** Options: require `timeout=` on every call /
    require it only for calls that may block on the network or a child
    agent.
14. **File encoding.** Options: require `encoding='utf-8'` on every
    `read_text`, `write_text` and `open` / rely on UTF-8 mode (the default
    from Python 3.15).
15. **Duplicated verifier modules.** Byte-identical copies of a module
    across scenario bundles. Options: require a packaging test for every
    copied bundle / generate the copies when the bundle is frozen / accept
    them as frozen evidence.
16. **Make target names.** Options: `setup` / `test` / `help`;
    `py-setup` / `py-test`; a per-project prefix.
