# Build and tooling

## Python version

- Declare the supported range in `pyproject.toml`. Planar's evals:
  ```toml
  [project]
  name = "planar-evals"
  version = "0.1.0"
  requires-python = ">=3.12,<3.16"
  dependencies = ["harbor==0.26.0"]
  ```
- Write for the lower bound (3.12). Use a newer feature only behind an
  `ImportError` guard with a message naming the version, as
  `introspect-digest.py` does for `compression.zstd` (3.14).
- Container images that run Python pin the interpreter by digest:
  `FROM python:3.12.12-slim-bookworm@sha256:593bd06e…` (every case
  `Dockerfile`).
- A shipped script runs on the host's `python3` through its shebang
  `#!/usr/bin/env python3` and the standard library only.
- **Proposed:** add a `.python-version` so uv and contributors use the same
  interpreter; planar has none ([DECISIONS.md](../DECISIONS.md) item 4).

## Dependencies

- Manage the environment with [uv](https://docs.astral.sh/uv/). Commit
  `uv.lock`. Never install with plain `pip` into the project environment.
- Pin direct dependencies exactly (`harbor==0.26.0`). The lock pins the
  rest, with hashes.
- Install with `uv sync --project <workspace> --locked`; run with
  `uv run --project <workspace> --locked python <script>`. `--locked` fails
  when the lock no longer matches `pyproject.toml`, so drift is caught.
- Check a pinned version at run time when behaviour depends on it, and
  refuse otherwise (`schema2_projection.py` checks Harbor 0.26.0 and
  pydantic 2.14.3).
- **Observed gap:** planar imports `yaml` and `pydantic` directly but
  declares only `harbor`, which brings them in. Whether to declare every
  directly imported package is [DECISIONS.md](../DECISIONS.md) item 6.

## Make targets

Expose the commands through the repository `Makefile`, as planar did for its
evaluation workspace (tag `planar-plugin-v0.1.0`):

| Target | Runs |
|---|---|
| `evals-setup` | `uv sync --project evals --locked` |
| `evals-test` (and `evals`) | `uv run --project evals --locked python evals/planar/adapters/eval_test_suite.py portable <dir>`, once per test directory |
| `evals-evidence-test` | The same runner in `evidence` mode; requires `EVALS_PROJECT_DIR` |
| `evals-plan`, `evals-run` | `launch.py` preflight, and review-gated live execution |

For a new project, **proposed:** `setup`, `test` and `help` targets with the
same shape; name them after the workspace when the repository has more than
one language.

## Formatter, linter, type checker

Planar configures none of them. There is no `[tool.ruff]`, `[tool.black]`,
`[tool.mypy]`, `[tool.pyright]` or `[tool.pytest]` section, no standalone
config file, and no CI. The root `.gitignore` lists `.ruff_cache/`,
`.mypy_cache/` and `.pytest_cache/`, and four files carry `# noqa` codes, so
those tools have been run locally, but nothing records how.

This guide therefore names no formatter or linter as a rule. The choices are
[DECISIONS.md](../DECISIONS.md) items 1–3. When they are made:

1. Put the configuration in `pyproject.toml` under `[tool.<name>]` (or a
   copy in this directory) and pin the tool in the dev dependency group, so
   `uv run --locked` runs the same version everywhere.
2. Add check targets (`fmt-check`, `lint`, `typecheck`) that fail on any
   finding, and a `fmt` target that rewrites.
3. Add them to the gate named in the repository's `AGENTS.md`.

## Environment and outputs

- Keep environments and caches out of git: copy [.gitignore](../.gitignore).
- Keep run output out of the working tree. Planar ignores `/evals/jobs/`,
  `/evals/results/` and `/evals/.cache/`, and new runs write to the selected
  project's `scratch/scratch-evals` unless an output root is given
  explicitly (`evals/README.md`).
- Do not write bytecode into a tree that is hashed or shipped: run such
  scripts with `python -B` (`test_watchdog.py`).
