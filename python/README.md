# Python conventions

How we write Python: command-line tools and libraries in a uv project, and
standalone standard-library scripts shipped with a tool. The baseline is
CPython 3.12 or newer, with dependencies locked by uv. Rules not yet decided
are marked *Status:* proposed; open questions are in
[DECISIONS.md](DECISIONS.md).

## Doctrine

A summary of the rules in [docs/](docs/); each line names the entries it
summarizes.

- Target CPython 3.12+. Lock dependencies with uv and run everything through
  `uv run --locked`; code shipped to users uses the standard library only
  (`python:requires-python`, `python:locked`, `python:shipped-script-stdlib`).
- Prefer the standard library: `pathlib`, `json`, `hashlib`, `subprocess`,
  `argparse`, `unittest`. Third-party code enters only at a named boundary
  (`python:pydantic-at-boundary`, `python:unittest`).
- Fail closed. Refuse unclear input with a specific exception and a message;
  never guess, and never treat a skip or a missing input as a pass
  (`python:value-error`, `python:test-gate`).
- Make output reproducible: canonical JSON, SHA-256 digests, UTC timestamps,
  exclusive or atomic writes for anything recorded as evidence
  (`python:canonical-json`, `python:utc-time`, `python:exclusive-create`,
  `python:atomic-replace`).
- Keep entry points thin: `main()` parses arguments, calls module functions,
  prints the result and returns an exit code (`python:argparse-main`,
  `python:main-guard`).
- Run child processes from argument lists, never through a shell, and bound
  them with timeouts (`python:subprocess-args`, `python:subprocess-timeout`).
- Tests are model-free `unittest` cases beside the code; the gate counts what
  it ran and fails on unexpected skips (`python:test-beside-module`,
  `python:test-gate`).

## Layout

Two [shapes](../shapes/README.md) occur. A repository may contain both.

**Command-line tool and library in a uv project.** One uv project holds a
package of flat modules grouped by area, with unit tests beside each module.
The names below are invented.

```text
stockcount/                    # one uv project
├── pyproject.toml             # name, version, requires-python, pinned deps
├── uv.lock                    # committed; installs use --locked
├── README.md                  # commands, inputs, outputs
├── Makefile                   # setup, test, help
├── stockcount/
│   ├── cli.py                 # argparse, subcommands, main()
│   ├── counting/              # one area: flat modules
│   │   ├── tally.py
│   │   ├── test_tally.py      # unit tests beside the module
│   │   └── fixtures/          # test data, if needed
│   ├── storage/
│   │   ├── ledger_file.py
│   │   └── test_ledger_file.py
│   └── scenarios/<scenario>/  # scenario data and its verifier modules
└── scripts/                   # shell helpers, if any
```

Whether a new project uses a real package (`__init__.py`, `python -m`) or
flat modules on `PYTHONPATH` is open: see [DECISIONS.md](DECISIONS.md).

**Standalone script shipped with a tool.** One file, run through its
shebang, standard library only.

```text
tools/tidy-logs/
├── tidy-logs.py               # #!/usr/bin/env python3, stdlib only, one file
└── README.md
```

Tests for a shipped script live in the uv project beside it
(`stockcount/tools/test_tidy_logs.py`) and run it in a subprocess; they never
import it into the shipped tree (`python:subprocess-for-shipped-scripts`).

### Where code belongs

| Code | Place | Example |
|---|---|---|
| Argument parsing, `main()`, exit code | Bottom of the module it drives, or `cli.py` for subcommands | `stockcount/cli.py` |
| Reusable logic | `<package>/<area>/<module>.py` | `counting/tally.py` |
| Third-party wrappers | One module per boundary | `storage/s3_client.py` |
| Scenario data, fixtures, verifiers | `<package>/scenarios/<scenario>/` | `scenarios/empty-shelf/` |
| Files copied into a container | `scenarios/<scenario>/tests/`, byte-identical to the source, checked by a test | `scenarios/empty-shelf/test_packaging.py` |
| Unit tests | `test_<module>.py` beside the module | `counting/test_tally.py` |
| Opt-in controls needing Docker or hosts | `scenarios/<scenario>/controls/` | `scenarios/empty-shelf/controls/docker_run.py` |
| Helper shipped to users | `tools/<name>/<name>.py` | `tools/tidy-logs/tidy-logs.py` |

## Reference

| Document | Covers |
|---|---|
| [Style](docs/style.md) | Naming, formatting, imports, data, errors, files, processes, output |
| [Comments](docs/comments.md) | Module docstrings, function docstrings, type hints, comments |
| [Build and tooling](docs/tooling.md) | Python version, uv, dependencies, Make targets, formatter and linter |
| [Testing](docs/testing.md) | Layout, unittest idioms, the gate, opt-in controls |
| [Decisions](DECISIONS.md) | Open questions about the rules |

## Configurations

No formatter, linter or type checker is chosen yet
([DECISIONS.md](DECISIONS.md) items 1–3), so this directory ships no
configuration for one, and [Style](docs/style.md) is enforced by review.

- [.gitignore](.gitignore): the Python entries for a repository's
  `.gitignore`. Copy it in and add your own build and output paths.

What is checked mechanically: `uv sync --locked` (the lockfile matches
`pyproject.toml`) and the test runner's counts and skip policy
(`python:test-gate` in [Testing](docs/testing.md)).
