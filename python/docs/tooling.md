# Build and tooling

The Python version, uv and dependencies, Make targets, the formatter, linter
and type checker, and where environments and output go.

## Python version

### python:requires-python — Declare the supported range in pyproject.toml

Declare the supported interpreter range in `pyproject.toml` with
`requires-python`.

Why: uv and installers refuse an interpreter outside the range instead of
failing later.

Good:

```toml
[project]
name = "stockcount"
version = "0.1.0"
requires-python = ">=3.12,<3.16"
dependencies = ["requests==2.32.3"]
```

Bad:

```toml
[project]
name = "stockcount"
version = "0.1.0"
dependencies = ["requests"]
```

*Status:* decided
*Check:* review (`python:requires-python`).

### python:lower-bound-features — Write for the lower bound; guard newer features

Write for the lower bound of the range (3.12). Use a newer feature only
behind an `ImportError` guard whose message names the version needed (see
`python:local-imports`).

Why: code that uses a newer feature unguarded breaks on an interpreter the
project says it supports.

Good:

```python
try:
    from compression import zstd
except ImportError:
    die('reading .zst input needs Python 3.14 or later')
```

Bad:

```python
from compression import zstd  # requires-python says >=3.12
```

*Status:* decided
*Check:* review (`python:lower-bound-features`).

### python:image-pin-digest — Container images pin the interpreter by digest

A container image that runs Python pins its base image by version and
digest.

Why: a tag can move; a digest names one image.

Good:

```dockerfile
FROM python:3.12.12-slim-bookworm@sha256:<digest>
```

Bad:

```dockerfile
FROM python:3-slim
```

*Status:* decided
*Check:* review (`python:image-pin-digest`).

### python:shipped-script-stdlib — A shipped script runs on the host's python3 with the standard library only

A script shipped to users runs on the host's `python3` through the shebang
`#!/usr/bin/env python3`, and imports only the standard library.

Why: a user's machine has no project environment to install dependencies
into.

Good:

```python
#!/usr/bin/env python3
"""Remove log files older than a limit."""
import argparse
import pathlib
```

Bad:

```python
#!/usr/bin/env python3
import click
```

*Status:* decided
*Check:* review (`python:shipped-script-stdlib`).

### python:python-version-file — A .python-version file pins the interpreter

Add a `.python-version` so uv and contributors use the same interpreter
([DECISIONS.md](../DECISIONS.md) item 4).

Why: the same interpreter everywhere removes one source of "works on my
machine".

Good:

```text
stockcount/.python-version   # contains: 3.12
```

Bad: no `.python-version`; each contributor's default `python3` is used.

*Status:* proposed
*Check:* review (`python:python-version-file`).

## Dependencies

### python:uv — Manage the environment with uv and commit uv.lock

Manage the environment with [uv](https://docs.astral.sh/uv/). Commit
`uv.lock`. Never install into the project environment with plain `pip`.

Why: the lock is the record of what was installed; `pip` changes the
environment without changing the lock.

Good:

```sh
uv add requests==2.32.3
git add pyproject.toml uv.lock
```

Bad:

```sh
.venv/bin/pip install requests
```

*Status:* decided
*Check:* review (`python:uv`).
*Detect:* search: directories with a `pyproject.toml` and no `uv.lock`;
`pip install` in `Makefile` and `scripts/`.

### python:pin-direct-deps — Pin direct dependencies exactly

Pin direct dependencies to one version (`==`). The lock pins the rest, with
hashes.

Why: an exact pin changes only when someone changes it.

Good:

```toml
dependencies = ["requests==2.32.3"]
```

Bad:

```toml
dependencies = ["requests>=2"]
```

*Status:* decided
*Check:* review (`python:pin-direct-deps`).
*Detect:* search: `>=|~=|\^|\*` in the dependency lists of `pyproject.toml`.

### python:locked — Install and run with --locked

Install with `uv sync --project <project> --locked` and run with
`uv run --project <project> --locked python <script>`.

Why: `--locked` fails when the lock no longer matches `pyproject.toml`, so
drift is caught.

Good:

```sh
uv run --project stockcount --locked python stockcount/stockcount/cli.py count
```

Bad:

```sh
uv run python stockcount/stockcount/cli.py count
```

*Status:* decided
*Check:* review (`python:locked`).
*Detect:* search: `uv (run|sync)\b` lines without `--locked` in `Makefile`,
`scripts/` and workflow files.

### python:runtime-version-check — Check a pinned version at run time when behaviour depends on it

When behaviour depends on the exact version of a dependency, check it at run
time and refuse to run with any other.

Why: a projection or format tied to one version is wrong under another, and
should stop rather than produce wrong output.

Good:

```python
if importlib.metadata.version('vendorlib') != '0.26.0':
    raise SystemExit('this projection needs vendorlib 0.26.0')
```

Bad:

```python
import vendorlib  # works with whatever is installed
```

*Status:* decided
*Check:* review (`python:runtime-version-check`).

## Make targets

### python:makefile — Expose the commands through the repository Makefile

Expose setup, test and other project commands as targets in the repository's
`Makefile`, each running the `uv … --locked` command.

Why: one entry point for people and agents, and the gate names a target, not
a command line.

Good:

```make
test:
	uv run --project stockcount --locked python -m unittest discover -s stockcount/stockcount
```

Bad: the README tells each contributor to type the `uv run` line by hand.

*Status:* decided
*Check:* review (`python:makefile`).

### python:make-target-names — setup, test and help targets

A new project has `setup`, `test` and `help` targets. When the repository
has more than one language, name them after the project
([DECISIONS.md](../DECISIONS.md) item 16).

Why: the same names in every repository mean nobody has to look them up.

Good:

```make
setup:  ## Install the locked environment
	uv sync --project stockcount --locked
```

Bad:

```make
install-deps-py:
	uv sync --project stockcount --locked
```

*Status:* proposed
*Check:* review (`python:make-target-names`).

## Formatter, linter, type checker

None is chosen yet ([DECISIONS.md](../DECISIONS.md) items 1–3), so this
guide names none as a rule.

### python:tool-config — A chosen tool is configured in pyproject.toml, pinned and run by the gate

When a formatter, linter or type checker is adopted:

1. Put its configuration in `pyproject.toml` under `[tool.<name>]` (or a
   copy in this directory), and pin the tool in the dev dependency group so
   `uv run --locked` runs the same version everywhere.
2. Add check targets (`fmt-check`, `lint`, `typecheck`) that fail on any
   finding, and a `fmt` target that rewrites.
3. Add them to the gate named in the repository's `AGENTS.md`.

Why: a tool run ad hoc, at whatever version is installed, records nothing
and enforces nothing.

Good:

```toml
[dependency-groups]
dev = ["ruff==0.8.4"]

[tool.ruff]
line-length = 100
```

Bad: contributors run `ruff` from their own installs; no target or config
exists.

*Status:* decided
*Check:* review (`python:tool-config`).

## Environment and outputs

### python:gitignore — Environments and caches stay out of git

Keep virtual environments, bytecode and tool caches out of git: copy
[.gitignore](../.gitignore).

Why: they are generated, machine-specific and large.

Good:

```text
.venv/
__pycache__/
.ruff_cache/
```

Bad: `git status` lists `.venv/` and `__pycache__/` as untracked.

*Status:* decided
*Check:* a repository check: the repository fails when a probe path for each
entry of [.gitignore](../.gitignore) is not ignored there
(`python:gitignore`). A repository uses Python when it tracks a `*.py` file.

### python:run-output-outside-tree — Run output goes outside the working tree

Keep run output out of the working tree: ignore any output directory the
project has, and write new runs to an output root the caller gives, or a
documented default outside the tree.

Why: results in the tree get committed by accident and mix with source.

Good:

```sh
stockcount run --output-root ~/runs/stockcount
```

Bad:

```sh
stockcount run   # writes ./results/ next to the source
```

*Status:* decided
*Check:* review (`python:run-output-outside-tree`).

### python:no-bytecode — No bytecode in a tree that is hashed or shipped

Run scripts that live in a tree that is hashed or shipped with `python -B`,
so no `__pycache__` is written into it.

Why: bytecode changes the tree's digest and ships files nobody wrote.

Good:

```python
subprocess.run([sys.executable, '-B', str(SCRIPT), 'prune', str(d)], check=True, timeout=30)
```

Bad:

```python
subprocess.run([sys.executable, str(SCRIPT), 'prune', str(d)], check=True)
```

*Status:* decided
*Check:* review (`python:no-bytecode`).
