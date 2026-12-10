# Agent guides

Every repository has an `AGENTS.md` at its root, with no exceptions: code,
documents, profile repositories and the website alike. It is the guide a
coding agent (or a person) reads before working there. `CLAUDE.md` is a symlink to it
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
   A component repository also names its owning product and that product's
   inbox, per [inbox.md](inbox.md#in-a-component-repository).
6. **Verify before done**: the exact commands that must pass before an agent
   reports work done, such as `make test-all` and `make test PRESET=asan`.
7. **In a component repository**: the owning product's name, whose spec
   folder the organization's tooling guide routes to
   ([public and private repositories](documentation.md#public-and-private-repositories));
   how to run the
   tests; and a note that the repository's developer documentation is
   generated from the specs and the code
   ([documentation](documentation.md#required-documents)). Every component
   repository builds this from the one
   [template](../templates/AGENTS.md).

## Checked

The organization's `check-guides` checks every repository it lists: a
regular `AGENTS.md` file, `CLAUDE.md` a symlink to it, a context routing
table, a link to project-standards, and a "before reporting work done" line.
A new repository passes it before its first PR is merged.

## Keeping it current

The guide changes in the same change as what it describes:

- a new top-level doc or directory gets a routing row;
- a new or changed rule, command, layout or boundary updates the rules or
  the verify line;
- a standards change here lists the repositories it affects in
  [adoption.md](adoption.md), and each one's guide is updated in its own PR.

A guide that is out of date is a bug: fix it in the change that noticed it.

## Writing it

- Keep it under about 100 lines. Details go in `docs/` and the table links
  to them.
- Rules are imperative and checkable: "Return expected failures as
  `std::expected`", not "prefer good error handling".
- Update it in the same change as what it describes.
- The guide of a workspace that holds several repositories says that each
  repository's own guide wins inside that repository.

## Sources

The component part (item 7) is the owner's decision of 2026-12-09 (P-53),
when specs, architecture documents and ADRs moved into the product
repository. On 2026-12-10 the owner moved the link to the spec folder into
the organization's tooling guide, since a public repository never links to
a private one.

The shape is the one used by planar and three private component
repositories as of December 2026. Using a symlink for `CLAUDE.md` everywhere
is new: planar and the product repository use one; the three private
component repositories keep two copies of the file.
