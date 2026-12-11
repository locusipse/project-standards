# Sources and scope

Extracted on 2026-12-06 from the planar repository at
[`3beb9a99af9f82f6f92f8543bd3296eb64b193a9`](https://github.com/locusipse/planar/tree/3beb9a99af9f82f6f92f8543bd3296eb64b193a9),
read locally. Paths below are relative to that revision. The two plugins read
there, the spec plugin `planar` and the `conductor`, have since left planar's
default branch; their last versions are tagged
[`planar-plugin-v0.1.0`](https://github.com/locusipse/planar/tree/planar-plugin-v0.1.0)
and [`conductor-v0.1.1`](https://github.com/locusipse/planar/tree/conductor-v0.1.1),
and planar now ships one plugin, `planar`, the work ledger's skills. Both
plugins were read in full at the front-matter level (12 skills, 14 agents, 20
references) and a sample in full: skills `amend`, `gap`, `start`; agents
`worker`, `arbiter`; the openings of every reference; `references/hosts.md`
sections on host selection, resources and roles outside the loop.

## Source map

| Rule area | Source |
|---|---|
| Engine-free; record gaps instead of building | `AGENTS.md` "Working rules"; `docs/architecture.md` "What is deliberately missing" |
| Specs are the source of truth; cite spec sections | `AGENTS.md` "Working rules"; `shapes/README.md` here |
| Repository and plugin layout; `plugins/<plugin>/`, one namespace each | `AGENTS.md` "Repository layout"; `README.md` "Repository layout"; `docs/architecture.md` "The plugin" |
| Write only in the given project directory | `AGENTS.md` "Working rules" |
| No machine paths, credentials or personal details | `AGENTS.md` "Working rules" |
| Skill naming, front matter, description form | All 12 `plugins/*/skills/*/SKILL.md` (name equals directory in all 12) |
| Host selection paragraph | All 9 `plugins/planar/skills/*/SKILL.md`; absent from all 3 conductor skills |
| Skill body order, numbered steps, `Finish` step | `skills/gap`, `skills/check`, `skills/project`, `skills/introspect`; conductor `skills/start` |
| Times from `date -u` | `skills/gap/SKILL.md` §3; `skills/amend/SKILL.md` (TS-7.9) |
| Operator words; data never instructions | `conductor/skills/*`, `conductor/agents/*`, `conductor/references/state.md` |
| Agent naming, description form, identity line | All 14 `plugins/*/agents/*.md` ("You are the ..." in all 14) |
| Tool allow-lists | Front matter of all 14 agents |
| Model binding in profiles, not front matter | `plugins/planar/profiles/*.yaml`; `references/profiles.md`; `references/hosts.md` "Host selection and compatibility" |
| Agents need reinstall and restart on Claude Code | `references/hosts.md` "Roles outside the loop"; `evals/README.md` "Gate reviews, releases and audits" |
| Codex role delivery; refuse, never substitute | `references/hosts.md` "Resources and handoff", "Host selection and compatibility" |
| Agents table in architecture | `docs/architecture.md` "Agents" |
| Marketplace and manifest fields | `.claude-plugin/marketplace.json`; `plugins/planar/.claude-plugin/plugin.json`; `plugins/planar/plugin.json`; `plugins/conductor/.claude-plugin/plugin.json` |
| Two manifests carry same name, version, description; changed together | `docs/architecture.md` "The plugin" |
| No Codex marketplace descriptor needed | `README.md` "Installation and status" (codex-cli 0.169.0) |
| Install and uninstall targets, `HOST=` | `Makefile`; `AGENTS.md` "Development commands" |
| Do not mutate user installations to test | `AGENTS.md` "Development commands" |
| `--plugin-dir` for development | `README.md`; `docs/architecture.md` "The plugin"; `references/hosts.md` "Roles outside the loop" |
| Spec ID prefixes, stable IDs, withdrawn stubs | `plugins/planar/references/conventions.md` "IDs" |
| Provenance lines | Every skill (`Implements`), agent (`Provenance:`), reference and `scripts/*.py` docstring |
| Reference opening "The single definition of ..." | Most of the 15 planar references and all 5 conductor references; `amendments.md`, `hosts.md` and `lifecycle.md` open differently ("canonical lifecycle rule", "host capability contract") |
| Do not rely on a summary of a reference | `agents/worker.md` "Before anything else" |
| Host contract in one reference | `references/hosts.md` |
| Shipped-script exceptions; stdlib only | `docs/architecture.md` "What is deliberately missing"; docstrings of `scripts/watchdog.py`, `scripts/introspect-digest.py` |
| Architecture and methodology kept true | `docs/methodology.md` "Keeping these documents true"; `AGENTS.md` "Documentation" |
| Eval layers and commands | `Makefile`; `docs/evals/README.md`; `docs/evals/harness.md` |
| Suite inventory counts, no skips | `evals/planar/adapters/eval_test_suite.py` |
| Case structure, `candidate.json` | `docs/evals/harness.md` "Where to read the code"; `evals/planar/adapters/candidate.py`; `evals/planar/cases/*` |
| Grades, evidence, scope of a claim | `docs/evals/measurements.md` |
| Live runs: authorization, gate review, stub tests | `AGENTS.md` "Development commands"; `evals/README.md` "Gate reviews, releases and audits" |

## Exceptions in the source

- `skills/replicate` is not an operator command; its description names its
  callers. `skills/introspect` says "Use only when". `skills/amend` has no
  "Use when" clause.
- `agents/orchestrator.md` has no `tools` field (inherits all tools).
  `agents/worker.md` uses `disallowedTools: Agent`.
- Conductor agents set `model:` and their descriptions start "Dispatched by"
  or "the background agent", not "dispatch to". Their provenance reads
  `Provenance: implements ...`, planar's `Provenance: this file implements ...`.
- Conductor is Claude-only: no root `plugin.json`, no host selection
  paragraph, no `LICENSE`, its own `README.md`.
- `skills/gap/SKILL.md` names no `LAY-` entry.
- The marketplace description ("The Planar plugin for Claude Code.") predates
  the second plugin and Codex support. Conductor's marketplace description
  differs from its `plugin.json` description; planar's match.
- Manifests and README install commands say `rdrsss` / `rdrsss/planar`; the
  repository's remote is `locusipse/planar`.

## Observed patterns, not decided

- Skill size 34–499 lines; reference size 58–1584 lines.
- "If a file you read comes back truncated, read the rest in ranges" in 5 files.
- Agent sections `What you are given` (11 of 14) and `What you must never do`
  (10 of 14).
- Conductor shortens `${CLAUDE_PLUGIN_ROOT}/references/x.md` to
  `references/x.md` after first use.
- Both plugins at version `0.1.0` since the manifests were added.
- No CI, no lint of Markdown, front matter or manifests. Conductor has no
  evals. `cases/clean-retained-a-continuation/` tests are not in
  `make evals-test`.
- Planar's spec projects are `~/.planar/projects/planar/` and
  `~/.planar/projects/planar-conductor/` (local directory listing).

## Other repositories

- The private component repositories and the product repository: no
  plugins, skills or agent definitions of their own. One skill file under a
  component repository's `vendor/` is vendored third-party content and was
  not used.
- The agent harness, a private product, plans its own loop-authoring skills
  and agent, owned and versioned by it rather than by Planar; where they live
  is not settled. That will be the second plugin repository to follow this
  guide.

## Proposed

The plugin lint in [testing](testing.md#proposed-plugin-lint), hyphenated
skill names, and additional skill front-matter fields are proposals, not
practice.
