# project-standards

A reference of good practice that agents and people consult while they
work, written as a catalog of rules: one directory per language, project
shapes in `shapes/`, rules for every repository in `general/`, and files to
copy into new repositories in `templates/`. It stands alone: it describes
practice, not any repository. See [README.md](README.md) for the index.
This repository has no build.

## Context routing

| If the work is about… | Read first |
|---|---|
| What exists and what is still to write | [README.md](README.md#contents) |
| A language's rules | That language's `README.md` (for example [cpp/README.md](cpp/README.md)) |
| Project kinds and their layout in each language | [shapes/README.md](shapes/README.md) |
| Pull request template, verification evidence and adoption | [pr-templates/README.md](pr-templates/README.md) |
| Where dependencies live: `vendor/` and `extern/` submodules | [general/dependencies.md](general/dependencies.md) |
| SQL migration naming, embedding and lint | [SQL migrations](general/sql-migrations.md) |
| Git, docs, agent guides | [general/](general/) |
| Which files a repository has, what goes in the README and in `docs/`, tone | [Documentation](general/documentation.md) |
| How a standard is set, applied and checked; which of the organization's checks enforces what | [general/standards.md](general/standards.md) |
| The form of a rule: ID, rule, Why, Good, Bad, *Status*, *Check*, *Detect* | [The rule entry](general/standards.md#the-rule-entry) |
| Where specs, architecture, verification strategies, ADRs and proposals live | [Documentation](general/documentation.md) |
| What a public repository may name or link; the private repositories' roles | [Documentation](general/documentation.md) |
| How a change moves: proposal first, the change ID, merge order; the inbox | Not here: the organization's tooling guide holds the change process and the inbox pattern, since both name private repositories |
| What counts as verified, levels of testing | [general/verification.md](general/verification.md) |
| Which repository follows which guide, and known differences | Not here: the organization's tooling records them |

## Rules

- **The standards stand alone.** This repository is only a reference of
  good practice. It does not track, record or report on any other
  repository: not which repositories follow a guide, not their differences
  or progress, not where a rule came from or where it is broken. It does
  not link to or depend on another repository of the organization; links
  go only to files here and to outside references such as a language's
  official documentation. Whatever tracks repositories against these rules
  lives elsewhere, and nothing here points to it by name.
- **Every rule is a catalog entry.** Write it in the form
  [the rule entry](general/standards.md#the-rule-entry) defines: an ID, the
  rule, Why, Good and Bad snippets, *Status* and *Check*. A rule nobody has
  decided yet is marked **proposed**. A rule's ID never changes.
- **Never name a project.** No repository, GitHub organization or user,
  commit or path inside a particular repository appears here, in a rule, a
  snippet or the prose around it. Snippets are invented for the rule.
  Per-repository facts, such as which guides a repository follows, its known
  differences and real examples of a rule, belong to the organization's
  tooling (`std:names-no-project`).
- **Each fact lives in one place.** A language guide owns its language. A
  shape owns what is the same across languages and links to the language
  layouts. `general/` owns what holds in every repository. Link; don't copy.
- **Rules are checkable.** Prefer a rule a tool or a reviewer can check: a
  config, a lint, a command that must pass. Say which tool enforces it, or
  that review does.
- **Changes reach the repositories through the organization's tooling.** It
  records which repositories differ after a rule changes. Don't edit the
  other repositories from here (`std:set-here-first`).
- `cpp/` was imported by `git subtree`, with its history. It is now the
  canonical copy; change it here.

## Writing a language guide

A guide is not written by reading our repositories. Its rules arrive
through proposals.

1. A new rule, or a new guide, starts as a proposal that the owner decides.
   Until it is decided, a rule is marked **proposed**.
2. Write the guide from
   [templates/language-guide.md](templates/language-guide.md): doctrine,
   layout for each shape, then style, errors, comments, build, tests and
   tooling, each rule a catalog entry.
3. Write each entry's Good and Bad snippets for the rule. Don't copy them
   from a repository, and don't name one.
4. Add the configs for its formatter and linter, with no project named in
   their comments.
5. Add its row to the shapes table, and update the status in the README.

## Workflow

Follow [general/git.md](general/git.md): branch by intent, draft PR, the
owner merges. Before reporting done, check that every link you changed
resolves, that every new rule is a catalog entry with a unique ID, and that
no file names a project.
