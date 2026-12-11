# Testing plugin behaviour

A plugin has no build, so its tests check behaviour: does an installed copy,
given a small project, follow its contracts? Planar answers that with an
evaluation harness in `evals/`, outside the installed plugin, in four layers
of increasing cost. Only the first runs without a model.

## Layers

| Layer | Command | Needs | Supports the claim |
|---|---|---|---|
| Model-free tests | `make evals-test` (alias `make evals`) | `make evals-setup` (uv, locked) | The harness accepts its controls and rejects the mutations the tests exercise |
| Retained evidence | `make evals-evidence-test` | `EVALS_PROJECT_DIR` | A named old execution still verifies under its recorded inputs |
| Preflight | `make evals-plan [CASE=...]` | `EVALS_PROJECT_DIR` | The case, frozen package and job configuration match; nothing launched |
| Live run | `make evals-run` | `AUTH_FILE`, `REVIEW_FILE`, `EVALS_PROJECT_DIR`, owner authorization | This host, package, image and fixture produced this result under this verifier |

## The gate before done

- `make evals-test` must pass before a change to the plugin or the harness is
  reported done. It is the only standing gate; it needs no model and no
  credentials.
- It proves its work ran: `eval_test_suite.py` discovers `test_*.py`, fails
  when the retained-evidence inventory count of a group differs from its
  expected number, fails the portable suite on any skip, and fails the
  evidence suite when required evidence is missing.
- It runs in a temporary `PLANAR_HOME` with a disposable project. Never point
  a test at the user's home or installation.
- Add each new case that has `test_*.py` files to the `evals-test` recipe;
  the Makefile lists test directories one by one, so an unlisted one never
  runs. At `3beb9a9`, `cases/clean-retained-a-continuation/` has 11 test
  files and is not listed (**observed**).
- The gate does not read plugin Markdown for structure, so a broken front
  matter or manifest passes it. See [proposed plugin lint](#proposed-plugin-lint).

## Cases

A case is a frozen scenario: task, fixture, package bytes and verifier.

```text
evals/<plugin>/cases/<case>/
├── README.md            # what the case asks and what a pass means
├── task.toml            # Harbor task definition
├── instruction.md       # the prompt given to the host session
├── candidate.json       # sha256 inventory of every file under plugins/<plugin>/
├── fixture/             # PLANAR_HOME, project and repository the session starts from
├── tests/               # Dockerfile, test.sh, verify.py: the verifier image
├── <module>.py          # case logic
└── test_<module>.py     # model-free tests of that logic
```

- `candidate.json` (algorithm `sha256-json-inventory-v1`, from
  `adapters/candidate.py`) freezes the exact plugin bytes; a symlink or a
  non-regular file in the plugin is an error. Preflight refuses a case whose
  candidate no longer matches; it does not refreeze it.
- A case's frozen inputs and historical results are never edited. A new
  scenario or a new package is a new case or a new candidate.
- The verifier runs in its own container with networking disabled and writes
  `status.json` and `reward.txt`. Read the structured outcome, not only the
  reward: pass, behavioural failure, incomplete or error.
- Prefer exact observable evidence: file bytes, git status and HEAD, task
  records, native dispatch events. A session's own claim of success is not
  evidence.
- A source-level check that the candidate still contains the strings a case
  relies on (`installed-role-smoke-v2/compatibility.py`) is setup, not proof of
  behaviour (**observed**).

## Live runs

- A live run needs explicit owner authorization for that scope and an
  independent review gate that matches the case. The `gate-reviewer` role
  (or an independent reviewer in a fresh context, never the author) writes
  `reviews/gate-<subject>-<n>.md`; the run starts only after it ends
  `status: complete` and approves.
- A script, driver or kit reaches its gate with model-free stub tests already
  run, named with their command and result.
- Evidence goes to the selected project's `scratch/scratch-evals` or an
  explicit `EVALS_OUTPUT_ROOT`; ignored outputs and secrets stay out of
  commits.
- Report each result under its own host, host version, profile and scenario.
  A pass on one host is not a pass on the other.

## Coverage at the source

The spec plugin and the conductor have left planar; this is their coverage at
their last versions (tags `planar-plugin-v0.1.0` and `conductor-v0.1.1`).

- Planar's spec plugin: smoke, installed-role, interrupted-review, revision,
  retained and cross-host handoff cases; see planar's `docs/evals/README.md`
  at that tag.
- Conductor: no cases and no tests (**observed**).
- The TLA+ models in `docs/formal/` were design checks, not a standing gate.

## Proposed plugin lint

**Proposed:** a model-free `make lint` (or a check inside `make evals-test`)
that fails when:

- a `SKILL.md` or agent `name` differs from its directory or file name;
- a description does not start `<Plugin> plugin:` or is not one quoted string;
- an agent has neither `tools` nor `disallowedTools` (unless excepted);
- the Claude and root manifests differ in `name`, `version` or `description`;
- a marketplace entry and a `plugins/` directory do not match one to one;
- a skill, agent or reference has no `Implements` / `Provenance` line;
- a `${CLAUDE_PLUGIN_ROOT}/...` path does not resolve, or plugin content
  contains an absolute path under a user's home.

Planar has none of these checks today; each rule is currently held by review.
