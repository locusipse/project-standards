# Agents

An agent is a role that does one bounded job in a fresh context: plan a task,
implement one task, review one result, check one spec set, decide one
question. It sees only what its dispatch gives it, writes one declared output
and changes nothing else. A skill or another agent dispatches it as
`<plugin>:<agent>`.

Agents also follow `plugins:operator-words-only`, `plugins:times-from-shell`
and `plugins:no-machine-paths` in [skills](skills.md).

## Naming and location

### plugins:agent-name-matches-file — one file per role, and `name` equals the file name

One file per role: `agents/<agent>.md`. The front matter `name` equals the
file name without `.md`.

Why: the host dispatches the role by its name, and a reader finds it by its
file; the two must not disagree.

Good:

```yaml
# agents/reviewer.md
---
name: reviewer
---
```

Bad:

```yaml
# agents/reviewer.md
---
name: code-reviewer
---
```

*Status:* decided
*Check:* review; lint proposed (`plugins:lint` in [testing](testing.md))
*Applies:* plugin

### plugins:agent-name-noun — name a role with a lowercase noun, hyphenated when it needs two words

Name the role with a lowercase noun, hyphenated when it needs two words:
`worker`, `reviewer`, `planner`, `check-runner`, `spec-reviewer`.

Why: a role is a job someone holds; a noun reads as that job in
`<plugin>:<agent>`.

Good:

```text
agents/planner.md
agents/check-runner.md
```

Bad:

```text
agents/Plan.md
agents/run_checks.md
```

*Status:* decided
*Check:* review
*Applies:* plugin

### plugins:agent-architecture-row — each new role gets a row in the architecture's agents table

Give each new role a row in the agents table of `docs/architecture.md`, with
the columns Agent, Job and Does not.

Why: the table is where people see every role and its boundary at once.

Good:

```markdown
| Agent | Job | Does not |
|---|---|---|
| summarizer | Writes one summary of a notes file | Edit notes |
```

Bad: A new `summarizer.md` is added under `agents/` and the architecture
document does not mention it.

*Status:* decided
*Check:* review
*Applies:* plugin

## Front matter

### plugins:agent-description — the description is one quoted string in three parts

`description` is one double-quoted string in three parts:

1. `<Plugin> plugin: dispatch to <job>`;
2. `Give it <every input, by path>`;
3. `It writes <one output path>, ending <status line>, and changes nothing
   else`, plus what it never does ("never fixes anything", "never approves
   its own work").

Why: the dispatcher reads the description to know when to call the role,
what to hand it and what will come back.

Good:

```yaml
---
name: reviewer
description: "Tasks plugin: dispatch to judge one task's result after its checks have passed. Give it the working tree path and the path of the reviewer packet. It writes reviews/task-<id>.md, ending status: complete, and changes nothing else. It never fixes anything."
tools: Read, Grep, Glob, Bash, Write
---
```

Bad:

```yaml
---
name: reviewer
description: Reviews code.
---
```

*Status:* decided
*Check:* review; lint proposed (`plugins:lint` in [testing](testing.md))
*Applies:* plugin

### plugins:agent-tools-allow-list — `tools` is the smallest explicit allow-list for the job

`tools` is an explicit allow-list, the smallest that does the job:

| Role kind | `tools` | Examples |
|---|---|---|
| Reads, may run commands, writes one report | `Read, Grep, Glob, Bash, Write` | reviewer, planner, auditors |
| Runs checks, writes one checks file | `Read, Bash, Write` | check-runner |
| Appends one entry, no shell | `Read, Grep, Glob, Edit` | decider |
| Dispatches other agents | add `Agent` (and `SendMessage` to resume them) | a coordinator |

A role that must edit code but must not dispatch uses
`disallowedTools: Agent` instead of an allow-list. A role that omits both
inherits every tool; whether that is allowed is open (see
[DECISIONS](../DECISIONS.md)).

Why: a role with fewer tools cannot step outside its job, and the list shows
a reviewer what the role can touch.

Good:

```yaml
---
name: check-runner
tools: Read, Bash, Write
---
```

Bad:

```yaml
---
name: check-runner
tools: Read, Grep, Glob, Bash, Write, Edit, Agent, WebFetch
---
```

*Status:* decided
*Check:* review; lint proposed (`plugins:lint` in [testing](testing.md))
*Applies:* plugin

Where an agent's model is bound, in front matter `model:` or in per-host
profiles, is open: see [DECISIONS](../DECISIONS.md).

## Body

### plugins:agent-body-order — an agent body has identity, provenance, inputs, reading, procedure, limits, report

Write the body in this order:

1. **Identity**, one paragraph: `You are the <Plugin> <role>. You <job> and
   write one <output>. You do not <what is reserved to others>.`
2. **Provenance**, one paragraph that opens `Provenance: this file
   implements` and names the spec IDs and layout entry, or says in words what
   the agent implements where its reader cannot open the spec
   (`plugins:provenance-lines` in
   [specs and references](specs-and-references.md)).
3. **`## What you are given`**: the dispatch inputs, by path. State that the
   agent has not seen the conversation and that the packet quotes all it
   needs.
4. **`## Before anything else`** (or `## Read first`): the references to read
   in full, by `${CLAUDE_PLUGIN_ROOT}/references/<x>.md`, with "Follow ...
   exactly; do not rely on a summary of them here."
5. **`## What you do`** and the role's own procedure sections.
6. **`## What you must never do`**: the boundaries.
7. **The report**: its path, its sections and its last line.

Why: a fresh context knows nothing; this order gives it who it is, what it
has, what to read and where it stops before it starts work.

Good:

```markdown
You are the Tasks reviewer. You judge one task's result and write one review. You do not fix code.

Provenance: this file implements PRD-R10 (review) and TS-8.2 (verdicts). It is layout entry LAY-1.4.3.

## What you are given
## Before anything else
## What you do
## What you must never do
## The report
```

Bad:

```markdown
Review the code and fix anything that looks wrong. Read the conversation for context.
```

*Status:* decided
*Check:* review
*Applies:* plugin

## Rules for every agent

### plugins:agent-inputs-are-paths — a dispatch gives paths; the agent works in the tree it was given

A dispatch gives paths to files that exist; the agent reads them. It works in
the working tree it was given, never in the directory its session started in.

Why: a path can be checked and read whole; pasted content and a guessed
directory can be stale or wrong.

Good:

```text
Working tree: worktrees/task-007
Packet: tasks/007/reviewer-packet.md
```

Bad:

```text
Here is the diff you should review: (two hundred pasted lines)
```

*Status:* decided
*Check:* review
*Applies:* plugin

### plugins:agent-one-output — an agent writes one output, named by path

An agent writes one output, named by path, for example
`reviews/spec-review-<n>-<focus>.md` or `tasks/<id>/map-<n>.md`. Everything
else is read-only to it.

Why: one declared output makes the agent's effect checkable and lets
parallel agents run without overwriting each other.

Good: The reviewer writes `reviews/task-007-1.md` and nothing else.

Bad: The reviewer writes its review and also ticks the task off in
`tasks.md`.

*Status:* decided
*Check:* review
*Applies:* plugin

### plugins:agent-status-line — a report ends with a status line

Reports end `status: complete`, `status: pass` or `status: fail`; failure
modes have their own word (`status: map-wrong`). A report without its last
line is incomplete.

Why: the dispatcher can tell a finished report from one cut short, and read
the outcome without parsing prose.

Good:

```markdown
## Verdict

request-changes: the parser drops the last line.

status: complete
```

Bad:

```markdown
## Verdict

Looks mostly fine, a few things to fix.
```

*Status:* decided
*Check:* review
*Applies:* plugin

### plugins:separation-of-duties — a role never does the job reserved to another

A worker never approves its own work; a reviewer never fixes; a checker never
judges content; a gate reviewer never starts the run it gates. Put this in
`What you must never do`.

Why: each check is worth something only if the one who checks is not the
one who did the work.

Good:

```markdown
## What you must never do

- Edit any file in the working tree. Report the fix; do not make it.
```

Bad:

```markdown
## What you do

Review the change, fix any problems you find, then approve it.
```

*Status:* decided
*Check:* review
*Applies:* plugin

### plugins:agent-stop-on-mismatch — on an input that does not match the dispatch, write no report

When an input does not match the dispatch (wrong task, attempt or role),
write no report and return the blocker.

Why: a report on the wrong input looks valid and is worse than none.

Good: The packet names task 008 but the dispatch says task 007; the agent
returns "blocked: packet is for task 008" and writes nothing.

Bad: The agent reviews task 008 and saves the review as
`reviews/task-007-1.md`.

*Status:* decided
*Check:* review
*Applies:* plugin

## Hosts

### plugins:agent-reload-is-operator-stop — on Claude Code a new agent needs reinstall and restart

Claude Code registers agents from front matter. A running session keeps the
agent list it loaded at start: a new agent file is dispatchable only after
the plugin is reinstalled and the session restarted. Treat that as an
operator stop, not an error to work around.

Why: working around it means running something other than the registered
role.

Good: A new `summarizer` agent was added; the skill tells the operator to
reinstall the plugin and restart the session, then stops.

Bad: The skill cannot dispatch `notes:summarizer`, so it reads
`agents/summarizer.md` and does the job itself.

*Status:* decided
*Check:* review
*Applies:* plugin

### plugins:codex-role-delivery — on Codex the driver delivers the whole role file, or refuses

Codex does not read Claude front matter. The driver reads the complete
`agents/<name>.md`, delivers it to a fresh context with only the bounded
inputs, and passes the profile's model and effort. If the role file, fresh
context, restrictions or required pins cannot be honoured, refuse before
dispatch. This is defined once, in `references/hosts.md`.

Why: a role is only that role if it gets the whole file, a fresh context
and its binding; anything less is a different agent.

Good: The driver starts a fresh Codex context with the full text of
`agents/reviewer.md`, the packet path and the profile's model and effort.

Bad: The driver asks the current session to "act as the reviewer" with a
one-line summary of the role.

*Status:* decided
*Check:* review
*Applies:* plugin

### plugins:no-role-substitution — never substitute a role or model binding for a missing one

Never substitute a role, a general-purpose agent or another role's model
binding for a missing one.

Why: a substitute's result would be recorded as the missing role's.

Good: The profile's model for the reviewer is unavailable; the skill stops
and reports it.

Bad: The reviewer's model is unavailable, so the skill dispatches the
reviewer on the worker's model.

*Status:* decided
*Check:* review
*Applies:* plugin
