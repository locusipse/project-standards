# Specs and references

The specs say what a plugin must do; the references are the plugin's own
single definitions of each format and rule; skills and agents carry them out.
Every installed file states what it implements, by spec ID where its reader
can open the spec, so a reviewer can trace any sentence back to a requirement.

## The specs

### plugins:spec-project — each plugin has its own spec project of five specs with stable IDs

Each plugin has its own spec project: five Markdown specs (PRD, tech spec,
layout, testing spec, task list) with stable section IDs. The spec project
lives wherever the project keeps it: in the plugin's repository, beside it, or
in a private place. Where it lives decides whether installed files may cite
its IDs (`plugins:provenance-lines`).

Why: the specs are the source of truth every installed file traces back to.

Good:

```text
specs/notes/
├── prd.md
├── tech-spec.md
├── layout.md
├── testing.md
└── tasks.md
```

Bad:

```text
plugins/notes/NOTES-DESIGN.md   # requirements, design and tasks in one file, no IDs
```

*Status:* decided
*Check:* review
*Applies:* plugin

### plugins:spec-id-prefixes — spec IDs use fixed prefixes

| Prefix | Identifies | Form |
|---|---|---|
| `PRD-` | Product requirement | `PRD-R<n>` |
| `TS-` | Tech spec section | `TS-<n>.<n>` |
| `LAY-` | Layout entry: one file or directory of the plugin | `LAY-<n>.<n>.<n>` |
| `TEST-` | Testing spec section or check | `TEST-S<n>` |
| `T-` | Task, three digits | `T-<nnn>` |

Why: the prefix says which spec an ID belongs to, so a citation can be
resolved without context.

Good:

```markdown
Implements PRD-R7 (notes file), TS-12 (capture) and layout entry LAY-2.1.
```

Bad:

```markdown
Implements requirement 7, section 12 and file 2.1.
```

*Status:* decided
*Check:* review
*Applies:* plugin

### plugins:stable-ids — a spec ID never changes and is never reused

An ID never changes and is never reused. A removed section keeps a one-line
stub.

Why: provenance lines and evidence cite IDs; a changed or reused ID makes
them point at the wrong thing.

Good:

```markdown
TS-8.9 Withdrawn; see TS-19.1.
```

Bad:

```markdown
(TS-8.9 deleted; the next new section is numbered TS-8.9)
```

*Status:* decided
*Check:* review
*Applies:* plugin

### plugins:layout-entry-per-file — every plugin file has a layout entry, and its provenance line names it

Every file in the plugin has a layout entry, and its provenance line names
it.

Why: the layout spec then accounts for every file, and an unlisted file
stands out.

Good:

```markdown
Implements PRD-R7 (notes file) and TS-12 (capture), layout entry LAY-2.1.
```

Bad:

```markdown
Implements PRD-R7 (notes file) and TS-12 (capture).
```

*Status:* decided
*Check:* review
*Applies:* plugin

## Provenance lines

### plugins:provenance-lines — every installed file states what it implements, near the top

Every skill, agent, reference and shipped script states what it implements,
near the top. Where the spec project is in the plugin's own repository, or in
a place at least as visible, the line names the spec IDs. Where it is not, the
line says in words what the file implements and cites no ID: a reader of the
installed file cannot open the spec
([`docs:resolvable-references`](../../general/documentation.md#docsresolvable-references--comments-user-visible-strings-test-names-and-docs-cite-only-what-their-reader-can-open)).
The same holds for every citation inside the body.

The forms, with the spec project in the same repository:

```markdown
<!-- skill -->
Implements PRD-R7 (notes file), TS-12 (capture) and TS-7.9 (clock times).

<!-- agent -->
Provenance: this file implements PRD-R10 and PRD-U3 (...), TS-8.2 (...) ... It is layout entry LAY-1.4.3.

<!-- reference -->
... Implements PRD-R29 and PRD-R30, TS-18 (TS-18.1 to TS-18.7) and layout entry LAY-1.5.10.

<!-- script, in the module docstring -->
Implements PRD-R50 ..., TS-27.3 (digest helper) and layout entry LAY-10.3.
```

- Name a range by its parent and bounds, as the reference form does.
- A short gloss in parentheses after an ID is welcome, as in the skill form.
- Inside the body, cite the ID where the rule applies, after the sentence or
  in a heading, as the Good example does.
- With the spec project elsewhere, each form keeps its place and says what
  the file implements in words: `Implements the notes file and capturing a
  note, with clock times read from the system clock.`

Why: a reviewer can trace any file, and any sentence in it, back to a
requirement; an ID the reader cannot open traces nothing.

Good:

```markdown
<!-- skills/capture/SKILL.md; the spec project is in the plugin's repository -->
# Record a note

Implements PRD-R7 (notes file), TS-12 (TS-12.1 to TS-12.4) and layout entry LAY-2.1.

Read the time with `date -u` (TS-7.9).

## Boundaries (TS-12.4)

<!-- the same skill in a public plugin whose spec project is private -->
# Record a note

Implements the notes file and capturing a note: one line per note, appended,
never rewritten.
```

Bad:

```markdown
<!-- says nothing of what it implements -->
# Record a note

This skill records notes.

<!-- a public plugin citing its private spec project -->
# Record a note

Implements PRD-R7 (notes file), TS-12 (capture) and layout entry LAY-2.1.
```

*Status:* decided
*Check:* review; lint proposed (`plugins:lint` in [testing](testing.md)); in a
public repository, the check of `docs:resolvable-references`
*Applies:* plugin

### plugins:provenance-follows-spec — when a spec changes, update the provenance lines it touches in the same change

When a spec changes, update the provenance lines of the files it touches in
the same change.

Why: a stale provenance line points a reviewer at the wrong requirement.

Good: A change splits the tech spec's capture section in two; the same
commit updates `skills/capture/SKILL.md` and `skills/search/SKILL.md` to cite
the new section where they now implement it.

Bad: The spec is renumbered in one change, and the skills still cite the old
sections.

*Status:* decided
*Check:* review (a spec checker can verify citations inside the spec set;
nothing checks the plugin files' lines against it)
*Applies:* plugin

## References

A reference is the single definition of one format, state machine or rule,
read by every skill and agent that needs it.

### plugins:reference-path — a reference is `references/<topic>.md`, lowercase and hyphenated

Path: `references/<topic>.md`, lowercase, hyphenated: `task-record.md`,
`spec-review.md`, `hosts.md`, `state.md`.

Why: references are cited by path from many files; one naming form keeps
those citations predictable.

Good:

```text
references/note-format.md
```

Bad:

```text
references/NoteFormat.md
docs/note_format.md
```

*Status:* decided
*Check:* review
*Applies:* plugin

### plugins:reference-opening — a reference opens with title, "The single definition of", provenance and "Follow it whenever"

The opening paragraph has this form: H1 title; "The single definition of
<subject>: <what it covers>"; provenance; "Follow it whenever you <verbs>";
then links to neighbouring references for what this one does not define.

Why: a reader knows at once what the reference owns, where it comes from and
when it applies.

Good:

```markdown
# Task list

The single definition of the task list file, `tasks.md`: the entry format,
who may change it, and how the next task is chosen. Implements PRD-R14 and
TS-6 (TS-6.1 to TS-6.5). Follow it whenever you write, edit, check or read a
task list. Task records are in `references/task-record.md`.
```

Bad:

```markdown
# Tasks

Some notes on how we do tasks.
```

*Status:* decided
*Check:* review
*Applies:* plugin

### plugins:reference-single-definition — each rule is defined in one reference; others link to it

One definition per rule. If two references need a rule, one defines it and
the other links to it ("The state files ... are in `references/state.md`").

Why: two definitions drift, and then skills that read different ones behave
differently.

Good:

```markdown
<!-- references/loop.md -->
The state files and their transitions are in `references/state.md`.
```

Bad:

```markdown
<!-- references/loop.md -->
## State files
A task is pending, running or done ... (copied from references/state.md)
```

*Status:* decided
*Check:* review
*Applies:* plugin

### plugins:no-restating-references — a skill or agent never restates a reference

A skill or agent never restates a reference. It says "Read ... in full and
follow it exactly; do not rely on a summary of it here."

Why: a summary in a skill is a second definition that drifts from the
reference.

Good:

```markdown
Read ${CLAUDE_PLUGIN_ROOT}/references/note-format.md in full and follow it
exactly; do not rely on a summary of it here.
```

Bad:

```markdown
Notes use the format in references/note-format.md, which in short is
`- <date> <text>`, one per line.
```

*Status:* decided
*Check:* review
*Applies:* plugin

No size limit is set for a reference: see [DECISIONS](../DECISIONS.md).

## Citing paths and sections

### plugins:cite-plugin-root — cite a bundled file as `${CLAUDE_PLUGIN_ROOT}/<path>`

Cite a bundled file as `${CLAUDE_PLUGIN_ROOT}/references/<file>.md`. On Codex
the same text resolves to `<package root>/<path>`, where the package root is
two parents above the skill's directory, as the host contract defines. When
the full form may be shortened after first use is open: see
[DECISIONS](../DECISIONS.md).

Why: the same text then resolves on both hosts, wherever the plugin is
installed.

Good:

```markdown
Read ${CLAUDE_PLUGIN_ROOT}/references/state.md in full first.
```

Bad:

```markdown
Read ../../references/state.md in full first.
```

*Status:* decided
*Check:* review; lint proposed (`plugins:lint` in [testing](testing.md))
*Applies:* plugin

### plugins:cite-section-by-heading — cite a section by its heading in quotes after the path

Cite a section by its heading in quotes after the path.

Why: headings are stable and searchable; line numbers and "above" are not.

Good:

```markdown
See ${CLAUDE_PLUGIN_ROOT}/references/hosts.md, "Long shell steps".
```

Bad:

```markdown
See hosts.md, around line 240.
```

*Status:* decided
*Check:* review
*Applies:* plugin

### plugins:cross-plugin-root — cite another plugin's file through a root resolved at run time

Cite another plugin's file through a root resolved at run time, never a
fixed path. No machine path, home directory or user name appears in plugin
content (`plugins:no-machine-paths` in [skills](skills.md)).

Why: the other plugin may be installed anywhere, or in another version.

Good:

```markdown
Read `<notes root>/references/note-format.md`, with the notes root taken
from its marker file.
```

Bad:

```markdown
Read `~/.claude/plugins/notes/references/note-format.md`.
```

*Status:* decided
*Check:* review
*Applies:* plugin

## The host contract

### plugins:host-contract — every Claude Code and Codex difference lives in one reference, with its evidence

- Put every Claude Code and Codex difference in one reference
  (`references/hosts.md`): resource resolution, dispatch, model and effort
  binding, session logs, waiting, verified surfaces and versions.
- State evidence and limits there: what was verified, on which host version,
  and what remains unverified. Never present an unverified capability as
  supported.
- Every skill of a Codex-capable plugin reads it first
  (`plugins:skill-host-selection` in [skills](skills.md)).

Why: one place for host differences keeps the rest of the plugin host-neutral,
and an unverified capability presented as supported fails in use.

Good:

```markdown
## Waiting

Claude Code: background tasks, verified on 2.1.0.
Codex: unverified. Refuse a step that needs to wait, before it starts.
```

Bad:

```markdown
<!-- skills/run/SKILL.md -->
On Codex, just poll every few seconds; it should work.
```

*Status:* decided
*Check:* review
*Applies:* plugin

## Shipped scripts

### plugins:shipped-script-exceptions — a plugin ships no scripts except named, spec-excepted ones

A plugin ships no scripts except named exceptions, each excepted by a spec
section and listed in `docs/architecture.md`, "What is deliberately
missing".

Why: each script is code outside the Markdown doctrine
(`plugins:markdown-only`); naming it keeps that cost visible.

Good:

```markdown
## What is deliberately missing

No engine and no database. Exceptions: `scripts/digest.py` (TS-27.3), which
condenses session logs before an audit.
```

Bad: `scripts/` holds five helpers that no spec section or architecture
document mentions.

*Status:* decided
*Check:* review
*Applies:* plugin

### plugins:shipped-script-stdlib — a shipped script uses only the standard library and writes only to its scratch path

A shipped script uses the Python 3 standard library only, imports nothing
from the plugin or `evals/`, writes only to the scratch path it is given,
and documents its usage and provenance in its docstring.

Why: the script must run on any host with Python and no setup, and must not
touch project files.

Good:

```python
"""Condense session logs into a digest.

Usage: digest.py <logs-dir> <scratch-dir>
Implements TS-27.3 (digest helper) and layout entry LAY-10.3.
"""
import json
import sys
```

Bad:

```python
import yaml                      # third-party
from evals.common import paths   # imports from evals/

open("notes.md", "a").write(...)  # writes into the project
```

*Status:* decided
*Check:* review
*Applies:* plugin

### plugins:throwaway-scripts — an agent's one-step script is not added to the plugin; saved with the report when it is evidence

An agent may write a throwaway script to get one step done; it is not added
to the plugin. When the script is evidence, the agent saves it with its
report and includes its output (for example
`reviews/spec-check-<n>-script.<ext>`).

Why: a result that came from a script can only be checked if the script and
its output are kept.

Good: The spec checker counts IDs with a script, saves it as
`reviews/spec-check-3-script.py` and puts its output in the report.

Bad: The spec checker writes `scripts/count_ids.py` into the plugin, or runs
an inline script and reports only "142 IDs, all resolved".

*Status:* decided
*Check:* review
*Applies:* plugin

## Repository documentation

### plugins:docs-kept-true — architecture and methodology describe the system as it is

`docs/architecture.md` (parts, where things live, agents table) and
`docs/methodology.md` (how the parts are used) describe the system as it
is. A change to how the plugin works is not finished until both say the
same thing.

Why: people learn the plugin from these two documents; if they lag, they
teach the wrong system.

Good: A change adds a `search` skill; the same pull request adds it to the
architecture's parts and to the methodology's workflow.

Bad: The `search` skill ships; the architecture still lists only `capture`.

*Status:* decided
*Check:* review
*Applies:* plugin

### plugins:status-claims-evidence — status claims name host, version and eval; current, pending and historical apart

Status claims in `README.md` and `docs/` name the host, version and eval
that support them, and keep current, pending and historical apart.

Why: a claim without its evidence cannot be checked, and an old result read
as current misleads.

Good:

```markdown
## Status

Current: capture and search pass the `smoke` case on Claude Code 2.1.0 and Codex CLI 0.169.0.
Pending: the `handoff` case on Codex.
```

Bad:

```markdown
## Status

Works on Claude Code and Codex.
```

*Status:* decided
*Check:* review
*Applies:* plugin

Everything else follows [general/documentation.md](../../general/documentation.md).
