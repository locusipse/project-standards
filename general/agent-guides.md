# Agent guides

Every repository has an `AGENTS.md` at its root: the guide a coding agent
(or a person) reads before working there. `CLAUDE.md` is a symlink to it
(`ln -s AGENTS.md CLAUDE.md`), so Claude Code and Codex read the same file.
Start from [templates/AGENTS.md](../templates/AGENTS.md).

## What goes in it

1. **What the repository is**, in one paragraph: its role, its language and
   build, and what it must never become (for example, "the engine never learns
   the words model, prompt, token or tool").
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
   requirements (sign-off, red tests).
6. **Verify before done**: the exact commands that must pass before an agent
   reports work done, such as `make test-all` and `make test PRESET=asan`.

## Writing it

- Keep it under about 100 lines. Details go in `docs/` and the table links
  to them.
- Rules are imperative and checkable: "Return expected failures as
  `std::expected`", not "prefer good error handling".
- Update it in the same change as what it describes.
- The guide of a workspace that holds several repositories says that each
  repository's own guide wins inside that repository.

## Sources

The shape is the one used by centurion-engine, centurion, impulsor and planar
as of December 2026. Using a symlink for `CLAUDE.md` everywhere is new:
planar and products use one; centurion-engine, centurion and impulsor keep
two copies of the file.
