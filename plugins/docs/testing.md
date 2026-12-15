# Testing plugin behaviour

A plugin has no build, so its tests check behaviour: does an installed copy,
given a small project, follow its contracts? An evaluation harness in
`evals/`, outside the installed plugin, answers that in four layers of
increasing cost. Only the first runs without a model.

## Layers

| Layer | Command | Needs | Supports the claim |
|---|---|---|---|
| Model-free tests | `make evals-test` (alias `make evals`) | `make evals-setup` (uv, locked) | The harness accepts its controls and rejects the mutations the tests exercise |
| Retained evidence | `make evals-evidence-test` | `EVALS_PROJECT_DIR` | A named old execution still verifies under its recorded inputs |
| Preflight | `make evals-plan [CASE=...]` | `EVALS_PROJECT_DIR` | The case, frozen package and job configuration match; nothing launched |
| Live run | `make evals-run` | `AUTH_FILE`, `REVIEW_FILE`, `EVALS_PROJECT_DIR`, owner authorization | This host, package, image and fixture produced this result under this verifier |

## The gate before done

### plugins:model-free-gate — the model-free tests pass before a change is reported done

`make evals-test` must pass before a change to the plugin or the harness is
reported done. It is the only standing gate; it needs no model and no
credentials.

Why: it is the one check every change can run, at no cost and with no
access.

Good:

```text
$ make evals-test
...
OK (412 tests)
```

Bad: A change to a skill is reported done after reading it through, with no
`make evals-test` run.

*Status:* decided
*Check:* review
*Applies:* plugin

### plugins:gate-proves-it-ran — the gate fails when its tests did not run

The gate proves its work ran: it discovers `test_*.py`, fails when the
retained-evidence inventory count of a group differs from its expected
number, fails the portable suite on any skip, and fails the evidence suite
when required evidence is missing.

Why: a suite that silently skips or finds fewer tests passes without
testing anything.

Good:

```python
if counts["retained"] != EXPECTED_RETAINED:
    raise SystemExit(f"retained inventory: {counts['retained']} != {EXPECTED_RETAINED}")
if result.skipped:
    raise SystemExit("portable suite must not skip")
```

Bad:

```python
@unittest.skipUnless(os.environ.get("EVALS_PROJECT_DIR"), "no project")
def test_retained_evidence(self): ...
```

*Status:* decided
*Check:* review
*Applies:* plugin

### plugins:tests-in-temp-home — tests run in a temporary home with a disposable project

The tests run in a temporary home directory for the plugin's data, with a
disposable project. Never point a test at the user's home or installation.

Why: a test that touches the user's real data can damage it, and passes or
fails depending on what is there.

Good:

```python
with tempfile.TemporaryDirectory() as home:
    env = {**os.environ, "NOTES_HOME": home}
    run_case(env, project=make_project(home))
```

Bad:

```python
run_case(os.environ, project=Path.home() / ".notes" / "projects" / "main")
```

*Status:* decided
*Check:* review
*Applies:* plugin

### plugins:register-every-test — every case with tests is in the gate

Add each new case that has `test_*.py` files to the `evals-test` recipe.
Where the Makefile lists test directories one by one, an unlisted one never
runs. Whether to discover them instead is open: see
[DECISIONS](../DECISIONS.md).

Why: an unregistered test never runs, so it guards nothing.

Good:

```make
evals-test:
	$(PY) -m unittest discover -s evals/notes/cases/smoke
	$(PY) -m unittest discover -s evals/notes/cases/handoff   # new case added
```

Bad:

```make
evals-test:
	$(PY) -m unittest discover -s evals/notes/cases/smoke
# evals/notes/cases/handoff/test_handoff.py exists and is not listed
```

*Status:* decided
*Check:* review
*Applies:* plugin

The gate does not read plugin Markdown for structure, so a broken front
matter or manifest passes it. See `plugins:lint` below.

### plugins:eval-per-skill — every skill has eval cases

Every skill a plugin ships has model-free eval cases before it ships, and at
least one live case before the plugin's next release. Agents are graded
through the skill that dispatches them. An agent that no skill dispatches has
cases of its own.

A skill's model-free cases are Python tests under `evals/<plugin>/`, run by
`make evals-test`. At least, they check:

- **Its scripts.** Every script the skill runs, on fixtures.
- **Its graders.** The grader of every agent report the skill reads, on
  hand-written good and bad reports, so that a live failure is the agent's
  and not the grader's.
- **Its prompts.** Every fixed line of the prompts the skill gives its
  agents is still in the skill or its workflow.

Its live case is a case as [Cases](#cases) below describes. It runs only
under `plugins:live-run-authorization`.

Why: a skill without cases is checked only by reading it, and a change that
breaks it passes every gate.

Good:

```text
evals/notes/
├── test_tidy_script.py      # the tidy skill's script, on fixture notebooks
├── test_tidy_grader.py      # the tidy report grader, on good and bad reports
├── test_tidy_prompts.py     # each fixed prompt line is still in skills/tidy/
└── cases/tidy-live/         # one live case, run with authorization
```

Bad:

```text
plugins/notes/skills/tidy/SKILL.md   # shipped; nothing under evals/ exercises it
```

*Status:* decided
*Check:* review; a skill directory with no matching cases under `evals/` is a finding
*Applies:* plugin

## Cases

A case is a frozen scenario: task, fixture, package bytes and verifier.

```text
evals/<plugin>/cases/<case>/
├── README.md            # what the case asks and what a pass means
├── task.toml            # Harbor task definition
├── instruction.md       # the prompt given to the host session
├── candidate.json       # sha256 inventory of every file under plugins/<plugin>/
├── fixture/             # plugin home, project and repository the session starts from
├── tests/               # Dockerfile, test.sh, verify.py: the verifier image
├── <module>.py          # case logic
└── test_<module>.py     # model-free tests of that logic
```

### plugins:candidate-freezes-bytes — `candidate.json` freezes the exact plugin bytes, and preflight refuses a mismatch

`candidate.json` (algorithm `sha256-json-inventory-v1`) freezes the exact
plugin bytes; a symlink or a non-regular file in the plugin is an error.
Preflight refuses a case whose candidate no longer matches; it does not
refreeze it.

Why: a result is evidence only for the bytes that produced it.

Good:

```json
{
  "algorithm": "sha256-json-inventory-v1",
  "files": { "skills/capture/SKILL.md": "3f1c…", "references/note-format.md": "9ab0…" }
}
```

Bad: Preflight finds the candidate does not match and rewrites
`candidate.json` from the current plugin before launching.

*Status:* decided
*Check:* review
*Applies:* plugin

### plugins:frozen-cases-immutable — a case's frozen inputs and historical results are never edited

A case's frozen inputs and historical results are never edited. A new
scenario or a new package is a new case or a new candidate.

Why: editing a case after the fact changes what its old results claim.

Good: The capture skill changes; a new candidate `candidate-2.json` is
frozen and the old results stay with the old candidate.

Bad: The fixture is edited so that last month's failing run would now pass.

*Status:* decided
*Check:* review
*Applies:* plugin

### plugins:verifier-isolated — the verifier runs isolated and reports a structured outcome

The verifier runs in its own container with networking disabled and writes
`status.json` and `reward.txt`. Read the structured outcome, not only the
reward: pass, behavioural failure, incomplete or error.

Why: an isolated verifier cannot be influenced by the session, and a reward
of 0 does not say whether the plugin failed or the run broke.

Good:

```json
{ "outcome": "incomplete", "reason": "session ended before tasks.md was written" }
```

Bad:

```sh
[ "$(cat reward.txt)" = 1 ] && echo pass || echo "plugin failed"
```

*Status:* decided
*Check:* review
*Applies:* plugin

### plugins:observable-evidence — prefer exact observable evidence; a session's own claim is not evidence

Prefer exact observable evidence: file bytes, git status and HEAD, task
records, native dispatch events. A session's own claim of success is not
evidence. A source-level check that the candidate still contains the
strings a case relies on is setup, not proof of behaviour.

Why: the session can be wrong about what it did; the files and events
cannot.

Good:

```python
assert (project / "notes.md").read_text().endswith("- 2025-03-01T10:00:00Z buy seeds\n")
assert git(project, "status", "--porcelain") == ""
```

Bad:

```python
assert "Note recorded" in transcript
```

*Status:* decided
*Check:* review
*Applies:* plugin

## Live runs

### plugins:live-run-authorization — a live run needs owner authorization and an independent gate review

A live run needs explicit owner authorization for that scope and an
independent review gate that matches the case. A gate reviewer role (or an
independent reviewer in a fresh context, never the author) writes
`reviews/gate-<subject>-<n>.md`; the run starts only after it ends
`status: complete` and approves.

Why: a live run costs money and model time and produces evidence that is
hard to redo; a second reader catches a wrong case before it runs.

Good: The owner authorizes the `smoke` case on Claude Code; a fresh reviewer
writes `reviews/gate-smoke-1.md`, approves and ends `status: complete`; then
`make evals-run` starts.

Bad: The author of the case reviews it, then starts `make evals-run`.

*Status:* decided
*Check:* review
*Applies:* plugin

### plugins:stub-tests-before-gate — a script, driver or kit reaches its gate with stub tests already run

A script, driver or kit reaches its gate with model-free stub tests already
run, named with their command and result.

Why: the gate reviewer judges tested code, and a broken driver is caught
before it spends a live run.

Good:

```markdown
Stub tests: `python3 -m unittest evals/notes/driver/test_driver.py`, 18 passed.
```

Bad:

```markdown
The driver is new; it should work.
```

*Status:* decided
*Check:* review
*Applies:* plugin

### plugins:evidence-out-of-commits — evidence goes to scratch or an explicit output root, never into commits

Evidence goes to the selected project's `scratch/scratch-evals` or an
explicit `EVALS_OUTPUT_ROOT`; ignored outputs and secrets stay out of
commits.

Why: runs produce large outputs and may contain credentials; neither belongs
in history.

Good:

```sh
EVALS_OUTPUT_ROOT="$HOME/evals-out" make evals-run
```

Bad:

```sh
make evals-run && git add evals/notes/runs/ && git commit -m "add run output"
```

*Status:* decided
*Check:* review
*Applies:* plugin

### plugins:report-per-host — report each result under its own host, version, profile and scenario

Report each result under its own host, host version, profile and scenario.
A pass on one host is not a pass on the other.

Why: the hosts differ in dispatch, waiting and paths; a result on one says
nothing about the other.

Good:

```markdown
| Case | Host | Version | Profile | Result |
|---|---|---|---|---|
| smoke | Claude Code | 2.1.0 | default | pass |
| smoke | Codex CLI | 0.169.0 | default | incomplete |
```

Bad:

```markdown
smoke: pass (both hosts)
```

*Status:* decided
*Check:* review
*Applies:* plugin

## Plugin lint

### plugins:lint — a model-free lint checks plugin structure

A model-free `make lint` (or a check inside `make evals-test`) fails when:

- a `SKILL.md` or agent `name` differs from its directory or file name;
- a description does not start `<Plugin> plugin:` or is not one quoted string;
- an agent has neither `tools` nor `disallowedTools` (unless excepted);
- the Claude and root manifests differ in `name`, `version` or `description`;
- a marketplace entry and a `plugins/` directory do not match one to one;
- a skill, agent or reference has no `Implements` / `Provenance` line;
- a `${CLAUDE_PLUGIN_ROOT}/...` path does not resolve, or plugin content
  contains an absolute path under a user's home.

Until it exists, each rule is held by review.

Why: the model-free gate does not read plugin Markdown, so a broken front
matter or manifest passes it today.

Good:

```text
$ make lint
plugins/notes/skills/capture/SKILL.md: name "capture-note" != directory "capture"
plugins/notes/plugin.json: version 0.1.0 != .claude-plugin/plugin.json 0.2.0
make: *** [lint] Error 1
```

Bad:

```text
$ make evals-test
OK          # the mismatched manifests pass unnoticed
```

*Status:* proposed
*Check:* review
*Applies:* plugin
