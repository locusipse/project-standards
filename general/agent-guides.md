# Agent guides

Every repository has an agent guide, `AGENTS.md`, that a coding agent (or a
person) reads before working there. This file says what the guide holds,
how it is checked and how it stays current. Start from
[templates/AGENTS.md](../templates/AGENTS.md).

### agents:agents-md — every repository has `AGENTS.md`, and `CLAUDE.md` links to it

Every repository has an `AGENTS.md` at its root, with no exceptions: code,
documents, profile repositories and websites alike. `CLAUDE.md` is a
symlink to it (`ln -s AGENTS.md CLAUDE.md`), so Claude Code and Codex read
the same file.

Why: one file at a known place is where every agent starts, and a symlink
keeps the two names from drifting apart.

Good:

```text
AGENTS.md
CLAUDE.md -> AGENTS.md
```

Bad:

```text
CLAUDE.md          # a second, older copy of the guide
docs/agents.md
```

*Status:* decided
*Check:* the organization's `check-guides`.

### agents:contents — what the guide holds

The guide holds:

1. **What the repository is**, in one paragraph: its role, its language and
   build, and what it must never become (for example, "the parser never
   performs I/O").
2. **A context routing table**: "If the work is about… / Read first". One row
   for every top-level doc. This is how an agent finds the source of truth
   without reading the whole repository.
3. **Rules** that are specific to this repository: its module prefix, its
   target helpers, its boundaries, the changes that need an ADR first. Link to
   project-standards for everything else instead of repeating it.
4. **Safety**, when the repository can run things with side effects: what
   needs the owner's go-ahead in the session (live agent runs, installs,
   changes to user configuration), and what must never be read (credentials).
5. **Workflow**: link to [git.md](git.md) and add only the repository's own
   requirements (sign-off, red tests). A component repository also names its
   owning product and that product's inbox, as the organization's tooling
   guide says.
6. **Verify before done**: the exact commands that must pass before an agent
   reports work done, such as `make test-all` and `make test PRESET=asan`.

Why: an agent that reads only this file knows what the repository is, where
to look, what it may not do and how to prove its work.

Good:

```markdown
## Context routing

| If the work is about… | Read first |
|---|---|
| The query planner | [docs/planner.md](docs/planner.md) |

Before reporting work done, run `make test-all`.
```

Bad:

```markdown
See the README. Be careful with the database.
```

*Status:* decided
*Check:* the organization's `check-guides` checks the routing table, the
link to project-standards and the "before reporting work done" line; review
checks the rest.

### agents:component-guide — a component repository's guide routes to its product

In a component repository, the guide also gives the owning product's name,
whose spec folder the organization's tooling guide routes to
([public and private repositories](documentation.md)); how to run the
tests; and a note that the repository's developer documentation is
generated from the specs and the code ([documentation](documentation.md)).
Every component repository builds this from the one
[template](../templates/AGENTS.md).

Why: the spec, not the component, is the source of truth, and a public
repository never links to a private one, so the route to the spec goes
through the organization's tooling guide.

Good:

```markdown
This repository belongs to the Query product. Its spec is routed to from
the organization's tooling guide. The developer documentation is generated
from the spec and this code; change the spec, not the generated pages.
```

Bad:

```markdown
The spec is in docs/spec.md; edit it and the generated pages as needed.
```

*Status:* decided
*Check:* review.

### agents:keep-current — the guide changes with what it describes

The guide changes in the same change as what it describes:

- a new top-level doc or directory gets a routing row;
- a new or changed rule, command, layout or boundary updates the rules or
  the verify line;
- a standards change here is applied to each repository it affects, and
  each one's guide is updated in its own pull request; the organization's
  tooling records which repositories still differ.

A guide that is out of date is a bug: fix it in the change that noticed it.

Why: an agent trusts the guide; a stale one sends it to the wrong file or
the wrong command.

Good: a pull request that adds `docs/storage.md` also adds its routing row.

Bad: a pull request renames `make check` to `make verify` and leaves the
guide's verify line as `make check`.

*Status:* decided
*Check:* review.

### agents:short — the guide stays under about 100 lines

Keep the guide under about 100 lines. Details go in `docs/` and the routing
table links to them.

Why: a short guide is read in full; a long one is skimmed.

Good: a 70-line guide whose routing table points to `docs/release.md` for
the release steps.

Bad: a 400-line guide that inlines the release steps, the style rules and
the architecture.

*Status:* decided
*Check:* review.

### agents:checkable-rules — the guide's rules are imperative and checkable

Rules are imperative and checkable.

Why: a reviewer can tell whether a checkable rule was followed; a
preference can always be argued.

Good:

```markdown
- Return expected failures as `std::expected`.
```

Bad:

```markdown
- Prefer good error handling.
```

*Status:* decided
*Check:* review.

### agents:workspace-precedence — inside a repository, its own guide wins

The guide of a workspace that holds several repositories says that each
repository's own guide wins inside that repository.

Why: the repository's guide knows its own rules; the workspace guide only
routes between repositories.

Good:

```markdown
Each repository has its own guide. Inside a repository, its rules win over
this file.
```

Bad: a workspace guide that sets a formatter for every repository and says
nothing of their own guides.

*Status:* decided
*Check:* review.

## Checked

The organization's `check-guides` checks every repository it lists: a
regular `AGENTS.md` file, `CLAUDE.md` a symlink to it, a context routing
table, a link to project-standards, and a "before reporting work done" line.
A new repository passes it before its first pull request is merged.
