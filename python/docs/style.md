# Python style

No tool checks style in planar; every rule here is checked in review. The
counts in brackets are from planar's 413 tracked `.py` files (see
[sources](sources.md)).

## Naming

| Kind | Convention | Example |
|---|---|---|
| Modules and files | `snake_case.py` | `eval_context.py`, `clean_work_release.py` |
| Shipped scripts | `kebab-case.py` allowed (run, never imported) | `introspect-digest.py` |
| Functions, methods, variables | `snake_case` [0 camelCase defs] | `resolve`, `case_inventory` |
| Module-private helpers | Leading underscore | `_path`, `_yaml`, `_common` |
| Classes and exceptions | `PascalCase` | `Context`, `MissingEvidence` |
| Module constants | `UPPER_SNAKE` | `EXPECTED`, `CODEX_VERSION` |
| Tests | `test_<module>.py`, `test_<behavior>` methods | `test_symlink_mismatch_and_layout` |

Name exceptions for what went wrong (`Contradiction`, `Incomplete`,
`MissingEvidence`), not `Error1` or the module name.

## Formatting

- Indent with four spaces; no tabs, no trailing whitespace, newline at end
  of file. [All 413 files comply.]
- Use single quotes for strings; triple double quotes for docstrings.
  [57 054 single vs 176 double.]
- Use f-strings for interpolation. [628 lines; `%` or `.format` in 22 files.]
- **Observed, not a rule:** planar has no line-length limit (396 files have a
  line over 100 columns), writes 4 763 one-line compound statements
  (`if x: return y`) and 2 489 lines with `;`-joined statements, and mixes
  `a=b` and `a = b` (144 files mostly dense, 269 mostly spaced). The shipped
  scripts are the exception: longest lines 106 and 130, few semicolons.
  Whether to adopt a formatter and a line limit is
  [DECISIONS.md](../DECISIONS.md) item 1–2. Until then, **proposed:** match the
  surrounding file, and write new modules in the spaced style of planar's
  [`plugins/planar/scripts/watchdog.py`](https://github.com/locusipse/planar/blob/planar-plugin-v0.1.0/plugins/planar/scripts/watchdog.py)
  (tag `planar-plugin-v0.1.0`).

## Imports

- Put imports at the top: standard library, then third-party (`harbor`,
  `yaml`), then first-party modules, one `import` per line.
- Import inside a function only for an optional or version-dependent module,
  and handle its absence:
  ```python
  try:
      from compression import zstd
  except ImportError:
      die(f'unrecognised: {path}: compressed log needs Python 3.14 or later')
  ```
- **Observed:** 709 function-local imports, 25 comma-joined `import a, b`
  lines, and order within a group that is not alphabetical. A sorter would
  settle this ([DECISIONS.md](../DECISIONS.md) item 2).

## Data

- Pass plain `dict`, `list` and `str` for records that are written as JSON;
  validate their shape at the boundary with `isinstance` and explicit keys.
- Use `@dataclass(frozen=True)` for an immutable value with identity, as
  `eval_context.Context` does, and derive its digest from `asdict`.
- Use pydantic only where a third-party API already hands you its models
  (Harbor's, in `experiments/schema2_projection.py`). Choosing a model
  library for new code is [DECISIONS.md](../DECISIONS.md) item 5.
- Use `pathlib.Path` for paths [1 229 lines in 290 files; `os.path` in 11].
- Use timezone-aware time: `datetime.now(timezone.utc)` [67 lines; 0 naive
  `now()` or `utcnow()`].

## Errors

- Raise `ValueError`, or a module-local subclass of it, for input that breaks
  a contract [2 591 `raise ValueError`; every custom exception class derives
  from `ValueError`]. One line is enough: `class Incomplete(ValueError): pass`.
- Message: lower case, what is wrong and which input:
  `raise ValueError(f'{label} must be an absolute path or ~/ path')`.
- Chain translated exceptions: `raise ValueError(...) from exc` [224 sites].
- Catch the specific exceptions you expect, as a tuple:
  `except (OSError, yaml.YAMLError) as exc:`.
- Catch `BaseException` only to record a terminal state or clean up, then
  re-raise (`launch.py`: write `launcher-terminal.json`, `raise`).
- **Observed exception:** `except Exception: return False` in
  `lost_input_disposition.py` and `capture.py` turns any bug into a negative
  answer. Do not copy it; review it ([DECISIONS.md](../DECISIONS.md) item 8).

## Files and evidence

- Create a record that must not be overwritten with
  `os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)`, then `flush`
  and `os.fsync` [O_EXCL in 40 files, fsync in 26].
- Replace a file atomically by writing a sibling and `os.replace`.
- Serialize JSON that is hashed or compared with
  `json.dumps(value, sort_keys=True, separators=(',', ':'))`; hash with
  `hashlib.sha256`. Human-facing JSON uses `indent=2, sort_keys=True`.
- Reject symlinks and `..` where a path names evidence
  (`candidate.inventory`, `eval_context._path`).
- Write only inside the output root the caller selected; never into the
  working tree or a host temporary directory for anything that must persist.

## Child processes

- Pass an argument list; never `shell=True` [0 uses].
- Pass `check=True`, or test `returncode` and raise with a message.
- Pass `capture_output=True, text=True` when you parse the output.
- **Proposed:** pass `timeout=` on every call. Planar does on about half
  (76 of ~160 call lines); the watchdog script is the model for bounding
  long steps.

## Command-line entry points

- Build the parser in `main()` with `argparse.ArgumentParser(description=__doc__)`;
  use subparsers for several commands (`experiments/cli.py`).
- Report usage errors with `parser.error(...)`; fatal errors with
  `raise SystemExit('message')` or a `die()` that prints to stderr.
- End with `if __name__ == '__main__': sys.exit(main())` and return an `int`.
- Print results to stdout, as JSON when a script reads them; diagnostics to
  stderr. Document every exit code in the module docstring
  (`watchdog.py`: 121 refused command line, 122 not started, 124 hard limit,
  125 idle limit).
- Read configuration from flags and named `PLANAR_*` environment variables;
  refuse when a required one is missing (`eval_test_suite.py`).

## Logging

Planar does not use `logging` for its own output; it prints JSON records and
writes evidence files. It creates `logging.getLogger(...)` only to satisfy a
Harbor API. **Proposed:** keep that until a long-running service needs log
levels ([DECISIONS.md](../DECISIONS.md) item 9).
