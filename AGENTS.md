# project-standards

A reference of good practice that agents and people consult while they
work, written as a catalog of rules: one directory per language, project
shapes in `shapes/`, rules for every repository in `general/`, and files to
copy into new repositories in `templates/`. It stands alone: it describes
practice, not any repository. See [README.md](README.md) for the index.
The guides need no build; `make check` checks the rule entries and the
generated index.

## Context routing

| If the work is about… | Read first |
|---|---|
| What exists and what is still to write | [README.md](README.md#contents) |
| A language's rules | That language's `README.md` (for example [cpp/README.md](cpp/README.md)) |
| Project kinds and their layout in each language | [shapes/README.md](shapes/README.md) |
| Pull request template, verification evidence and adoption | [pr-templates/README.md](pr-templates/README.md) |
| Starting a proposal or an ADR | [templates/proposal.md](templates/proposal.md), [templates/adr.md](templates/adr.md) |
| Where dependencies live: `vendor/` and `extern/` submodules | [general/dependencies.md](general/dependencies.md) |
| SQL migration naming, embedding and lint | [SQL migrations](general/sql-migrations.md) |
| Git, docs, agent guides | [general/](general/) |
| Which files a repository has, what goes in the README and in `docs/`, tone | [Documentation](general/documentation.md) |
| How a standard is set, applied and checked | [general/standards.md](general/standards.md) |
| The form of a rule: ID, rule, Why, Good, Bad, *Status*, *Check*, *Detect*, *Applies*, *Since* | [The rule entry](general/standards.md#the-rule-entry) |
| Catalog releases and retired rule IDs | [Changelog](CHANGELOG.md) |
| Consumer profiles | [TOML template](templates/standards.toml), [queries](index/README.md#profiles) |
| The generated index, the catalog's version, areas, and a repository's profile | [The index, versions and profiles](general/standards.md#the-index-versions-and-profiles), [index/README.md](index/README.md) |
| Scopes: vertical slice and production | [shapes/README.md](shapes/README.md#scopes) |
| Where specs, architecture, verification strategies, ADRs and proposals live | [Documentation](general/documentation.md) |
| What a public repository may name or link | [Documentation](general/documentation.md) |
| What counts as verified, levels of testing | [general/verification.md](general/verification.md) |
| The shape of a log record: level, component, message, fields, trace and span | [general/logging.md](general/logging.md) |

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
  differences and real examples of a rule, are kept outside this repository
  (`std:names-no-project`).
- **Each fact lives in one place.** A language guide owns its language. A
  shape owns what is the same across languages and links to the language
  layouts. `general/` owns what holds in every repository. Link; don't copy.
- **The index is generated.** Never edit `index/rules.json`: run
  `make index` after changing any entry, and commit the result with the
  change. A rule that holds only for certain shapes, scopes or capabilities says so in an
  *Applies:* line.
- **Rules are checkable.** Prefer a rule a tool or a reviewer can check: a
  config, a lint, a command that must pass. Say which tool enforces it, or
  that review does.
- **Changes reach other repositories through their own pull requests.**
  Don't edit the other repositories from here (`std:set-here-first`).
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
owner merges. Before reporting done, use Python 3.11 or newer and run `make check` and `make test`
(every rule is a well-formed entry with a unique ID, and the index is
current), and check that every link you changed resolves and that no file
names a project.
