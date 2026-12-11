# Python conventions

How locusipse writes Python. The rules were read from planar at commit
`3beb9a9`, where the only Python in the organization was planar's: the
evaluation workspace under `evals/` (a uv project that is both a command-line
tool and a library of harness modules) and two standard-library helper
scripts shipped inside its spec plugin under `plugins/planar/scripts/`. Both
have since left planar's default branch with the spec plugin; their last
versions are at tag
[`planar-plugin-v0.1.0`](https://github.com/locusipse/planar/tree/planar-plugin-v0.1.0).
The baseline is CPython 3.12 or newer, with dependencies locked by uv. See
[Sources](docs/sources.md). Rules nobody has decided yet are marked
**proposed**; open questions are in [DECISIONS.md](DECISIONS.md).

## Doctrine

- Target CPython 3.12+. Lock dependencies with uv and run everything through
  `uv run --locked`; code shipped to users uses the standard library only.
- Prefer the standard library: `pathlib`, `json`, `hashlib`, `subprocess`,
  `argparse`, `unittest`. Third-party code enters only at a named boundary.
- Fail closed. Refuse unclear input with a specific exception and a message;
  never guess, and never treat a skip or a missing input as a pass.
- Make output reproducible: canonical JSON, SHA-256 digests, UTC timestamps,
  exclusive or atomic writes for anything recorded as evidence.
- Keep entry points thin: `main()` parses arguments, calls module functions,
  prints the result and returns an exit code.
- Run child processes from argument lists, never through a shell, and bound
  them with timeouts.
- Tests are model-free `unittest` cases beside the code; the gate counts what
  it ran and fails on unexpected skips.

## Layout

Two [shapes](../shapes/README.md) occur. A repository may contain both.

**Command-line tool and library in a uv project** (planar's `evals/`):

```text
<workspace>/                   # e.g. evals/; one uv project
├── pyproject.toml             # name, version, requires-python, pinned deps
├── uv.lock                    # committed; installs use --locked
├── README.md                  # commands, inputs, outputs
├── <package>/
│   ├── <area>/                # flat modules: launch.py, candidate.py, ...
│   │   ├── <module>.py
│   │   ├── test_<module>.py   # unit tests beside the module
│   │   └── fixtures/          # test data, if needed
│   └── cases/<case>/          # scenario data and its verifier modules
└── scripts/                   # shell helpers, if any
```

Planar has no `__init__.py` files and no `src/` directory; modules import each
other by bare name with the directory on `PYTHONPATH` (see
[DECISIONS.md](DECISIONS.md) before copying that).

**Standalone script shipped in a plugin** (planar's spec plugin,
`plugins/planar/scripts/` at tag `planar-plugin-v0.1.0`):

```text
plugins/<plugin>/scripts/
└── <tool-name>.py             # #!/usr/bin/env python3, stdlib only, one file
```

Tests for a shipped script live in the workspace (`evals/.../test_watchdog.py`)
and run it in a subprocess, never import it into the plugin tree.

### Where code belongs

| Code | Place | Example in planar |
|---|---|---|
| Argument parsing, `main()`, exit code | Bottom of the module it drives, or `cli.py` for subcommands | `adapters/launch.py` `main`, `experiments/cli.py` |
| Reusable harness logic | `<package>/<area>/<module>.py` | `adapters/candidate.py`, `adapters/eval_context.py` |
| Third-party wrappers | One module per boundary | `adapters/smoke_codex.py` (Harbor agent), `adapters/guarded_docker.py` |
| Scenario data, fixtures, verifiers | `<package>/cases/<case>/` | `cases/clean-work-review/` |
| Files copied into a container | `cases/<case>/tests/`, byte-identical to the source, checked by a test | `cases/clean-work-review/test_packaging.py` |
| Unit tests | `test_<module>.py` beside the module | `adapters/test_eval_context.py` |
| Opt-in controls needing Docker or hosts | `cases/<case>/controls/` | `cases/cross-host-handoff/controls/docker_transition.py` |
| Helper shipped to users | `plugins/<plugin>/scripts/<name>.py` | `scripts/watchdog.py` |

## Reference

| Document | Covers |
|---|---|
| [Style](docs/style.md) | Naming, formatting, imports, data, errors, files, processes, output |
| [Comments](docs/comments.md) | Module docstrings, function docstrings, type hints, comments |
| [Build and tooling](docs/tooling.md) | Python version, uv, dependencies, Make targets, formatter and linter status |
| [Testing](docs/testing.md) | Layout, unittest idioms, the suite runner, gates, opt-in controls |
| [Sources](docs/sources.md) | Which planar files each rule came from, exceptions, observed patterns |
| [Decisions](DECISIONS.md) | Open questions for the owner |

## Configurations

Planar has no formatter, linter or type-checker configuration: no
`[tool.*]` section in `pyproject.toml`, no `ruff.toml`, `setup.cfg`,
`mypy.ini` or `pytest.ini`. So this directory copies none, and the style
rules in [Style](docs/style.md) are enforced by review only until the owner
settles [DECISIONS.md](DECISIONS.md) items 1–3.

- [.gitignore](.gitignore) — the Python section of planar's root
  `.gitignore`, with its evals-specific paths removed. Copy it into a new
  repository's `.gitignore`.

What is checked mechanically today: `uv sync --locked` (lockfile matches
`pyproject.toml`) and the test runner's counts and skip policy
([Testing](docs/testing.md#the-gate)).
