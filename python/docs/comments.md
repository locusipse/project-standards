# Docstrings, type hints and comments

Document what a caller relies on and why the code is the way it is. Python has
no Doxygen here: the contract lives in docstrings, and no tool checks them in
planar. Review enforces this page.

## Module docstrings

- Begin every non-test module with a docstring. [306 of 413 files have one;
  most of the 107 without are tests.] One line is enough for an internal
  module; say what it does and what it refuses or never does:
  ```python
  """Canonical package inventory for the T-044 smoke; performs no model calls."""
  ```
- Name the spec section or task the module implements, by its identifier:
  `"""Explicit Planar evaluation project and evidence selection (TS-19.10)."""`
  [spec identifiers in 58 files, task identifiers `T-0nn` in 120.]
- A script run by people or agents carries its whole manual in the module
  docstring, as planar's spec plugin's
  [`plugins/planar/scripts/watchdog.py`](https://github.com/locusipse/planar/blob/planar-plugin-v0.1.0/plugins/planar/scripts/watchdog.py)
  does (tag `planar-plugin-v0.1.0`):
  1. one-line summary;
  2. the spec sections it implements;
  3. its constraints (standard library only, what it reads and writes);
  4. a usage synopsis for each command;
  5. what each command does, its defaults and limits;
  6. every exit code.
  Pass `description=__doc__` to `argparse` so `--help` shows the summary.
- A test module's docstring, when present, states what the tests prove and
  how they stay isolated (`test_watchdog.py`: runs the script only in a
  subprocess with `-B`, never imports it, no test skips). **Proposed:**
  require one in every test module ([DECISIONS.md](../DECISIONS.md) item 7).

## Function and class docstrings

- Write a docstring when the contract is not obvious from the name: what the
  function accepts, what it returns, what it refuses and with which
  exception. [524 of 3 425 functions, 33 of 364 classes have one.]
- Write it as one sentence stating the result, e.g. from
  `guarded_docker.py`:
  `"""The row of the per-row verifier directory: the launcher record's row, which must equal PLANAR_T046_ROW."""`
- **Proposed:** every public function (no leading underscore) of a library
  module gets a docstring. Planar does not meet this today.

## Type hints

- **Observed:** planar barely annotates: 100 of 4 155 parameters and 53 of
  3 425 return values. The 28 files that do annotate start with
  `from __future__ import annotations` and annotate entry functions:
  `def inventory(root: Path) -> dict:` in `candidate.py`.
- No type checker is configured, so hints are documentation, not a contract.
- **Proposed:** annotate the parameters and return type of every public
  function of a library module, and dataclass fields always. Whether to add a
  checker, and which, is [DECISIONS.md](../DECISIONS.md) item 3. Until one
  runs in the gate, do not claim hints are verified.
- On Python 3.12+ use built-in generics and `X | None`; the
  `__future__` import is unnecessary for new code unless a forward reference
  needs it.

## Comments

- Explain why, in one line above the statement:
  ```python
  # Keep nested test fixtures canonical even when TMPDIR names a symlink.
  tempfile.tempdir = str(Path(tempfile.gettempdir()).resolve())
  ```
- Use `# noqa: <code>` only with the code and only where the line is
  intentional (`import` after a `sys.path` change: `# noqa: E402`). Planar
  has four such files; no linter currently reads them.
- No commented-out code, no banners, no comments that restate the code.

## Documents beside the code

- Keep the workspace's commands, inputs and outputs in its `README.md`
  (`evals/README.md`), and the design in `docs/` (`docs/evals/harness.md`;
  both planar at tag `planar-plugin-v0.1.0`).
- Update them in the same change as a command, flag, output or exit code
  (planar `AGENTS.md`, "Documentation"). See
  [general/documentation.md](../../general/documentation.md).
