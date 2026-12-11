# Specs and references

The specs say what a plugin must do; the references are the plugin's own
single definitions of each format and rule; skills and agents carry them out.
Every installed file names the spec IDs it implements, so a reviewer can trace
any sentence back to a requirement.

## The specs

- Each plugin has its own spec project: five Markdown specs (PRD, tech spec,
  layout, testing spec, task list) with stable section IDs. Planar's spec
  plugin kept its specs in `~/.planar/projects/planar/`, and the conductor's
  were a separate project (`planar-conductor`, **observed**), both outside
  the repository unless replication copied them in; see
  [DECISIONS](../DECISIONS.md). Both plugins have since left planar (tags
  `planar-plugin-v0.1.0` and `conductor-v0.1.1`).
- ID prefixes, from the spec plugin's `references/conventions.md`:

  | Prefix | Identifies | Example |
  |---|---|---|
  | `PRD-` | Product requirement | `PRD-R7` |
  | `TS-` | Tech spec section | `TS-9.10` |
  | `LAY-` | Layout entry: one file or directory of the plugin | `LAY-1.4.3` |
  | `TEST-` | Testing spec section or check | `TEST-S69` |
  | `T-` | Task, three digits | `T-046` |

- An ID never changes and is never reused. A removed section keeps a one-line
  stub: `TS-8.9 Withdrawn; see TS-19.1`.
- Every file in the plugin has a layout entry, and its provenance line names
  it (**observed**: all but `skills/gap/SKILL.md`).

## Provenance lines

Every skill, agent, reference and shipped script states the IDs it implements,
near the top:

| File | Form |
|---|---|
| Skill | `Implements PRD-R7 (gap log), TS-12 (gap log) and TS-7.9 (clock times).` |
| Agent | `Provenance: this file implements PRD-R10 and PRD-U3 (...), TS-8.2 (...) ... It is layout entry LAY-1.4.3.` |
| Reference | `... Implements PRD-R29 and PRD-R30, TS-18 (TS-18.1 to TS-18.7) and layout entry LAY-1.5.10.` |
| Script | In the module docstring: `Implements PRD-R50 ..., TS-27.3 (digest helper) and layout entry LAY-10.3.` |

- Name a range by its parent and bounds: `TS-18 (TS-18.1 to TS-18.7)`.
- A short gloss in parentheses after an ID is welcome: `TS-12 (gap log)`.
- Inside the body, cite the ID where the rule applies: "read with `date -u`
  ... (TS-7.9)". A heading can carry it: `## Boundaries (TS-27.6)`.
- When a spec changes, update the provenance lines of the files it touches in
  the same change. *Check:* the plugin's spec checker (`/planar:check`)
  verifies citations and traceability inside the spec set; nothing checks the
  plugin files' lines against it (**observed**).

## References

A reference is the single definition of one format, state machine or rule,
read by every skill and agent that needs it.

- Path: `references/<topic>.md`, lowercase, hyphenated: `task-record.md`,
  `spec-review.md`, `hosts.md`, `state.md`.
- Opening paragraph, in this form:

  > # Task list
  >
  > The single definition of the task list file, `tasks.md`: the entry format,
  > who may change it, and how the next task is chosen. Implements PRD-R14 and
  > TS-6 (TS-6.1 to TS-6.5) ... Follow it whenever you write, edit, check or
  > read a task list.

  That is: H1 title; "The single definition of <subject>: <what it covers>";
  provenance; "Follow it whenever you <verbs>"; then links to neighbouring
  references for what this one does not define.
- One definition per rule. If two references need a rule, one defines it and
  the other links to it ("The state files ... are in `references/state.md`").
- A skill or agent never restates a reference. It says "Read ... in full and
  follow it exactly; do not rely on a summary of it here."
- No size limit is set. Planar's run from 58 (`specs.md`) to 1584 lines
  (`loop.md`) (**observed**).

## Citing paths and sections

- Cite a bundled file as `${CLAUDE_PLUGIN_ROOT}/references/<file>.md`. On
  Codex the same text resolves to `<package root>/<path>`, where the package
  root is two parents above the skill's directory (`references/hosts.md`,
  "Resources and handoff").
- Cite a section by its heading in quotes after the path:
  `${CLAUDE_PLUGIN_ROOT}/references/hosts.md`, "Long shell steps".
- After the first full citation in a file, conductor shortens to
  `references/state.md`; planar always writes the full form (**observed**).
- Cite another plugin's file through a root resolved at run time, never a
  fixed path: conductor reads `<planar root>/references/escalation.md`, with
  the root taken from its marker.
- Never write an absolute machine path, a home directory or a user name into
  plugin content.

## The host contract

- Put every Claude Code and Codex difference in one reference
  (`references/hosts.md`): resource resolution, dispatch, model and effort
  binding, session logs, waiting, verified surfaces and versions.
- State evidence and limits there: what was verified, on which host version,
  and what remains unverified. Never present an unverified capability as
  supported.
- Every skill of a Codex-capable plugin reads it first (the host selection
  paragraph in [skills](skills.md#body)).

## Shipped scripts

- A plugin ships no scripts except named exceptions, each excepted by a spec
  section and listed in `docs/architecture.md`, "What is deliberately
  missing". Planar has three: `scripts/introspect-digest.py` (also recorded
  in the gap log, decision 59), `scripts/watchdog.py` (TS-9.10), and the
  workflow `workflows/run.js`, which only makes the dispatches the
  orchestrator names and writes nothing.
- A shipped script uses the Python 3 standard library only, imports nothing
  from the plugin or `evals/`, writes only to the scratch path it is given,
  and documents its usage and provenance in its docstring.
- An agent may write a throwaway script to get one step done; it is not added
  to the plugin. When the script is evidence, the agent saves it with its
  report and includes its output (spec-checker:
  `reviews/spec-check-<n>-script.<ext>`).

## Repository documentation

- `docs/architecture.md` (parts, where things live, agents table) and
  `docs/methodology.md` (how the parts are used) describe the system as it
  is. A change to how the plugin works is not finished until both say the
  same thing.
- Status claims in `README.md` and `docs/` name the host, version and eval
  that support them, and keep current, pending and historical apart.
- Everything else follows [general/documentation.md](../../general/documentation.md).
