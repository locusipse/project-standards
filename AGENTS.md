# project-standards

The standards every locusipse repository follows: one directory per language,
project shapes in `shapes/`, rules for every repository in `general/`, and
files to copy into new repositories in `templates/`. See
[README.md](README.md) for the index. This repository has no build.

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
| Which files a repository has, what goes in the README and in `docs/`, tone | [Repository files](general/documentation.md#repository-files), [Tone](general/documentation.md#tone) |
| How a standard is set, applied and checked; which of the organization's checks enforces what | [general/standards.md](general/standards.md) |
| How agent sessions hand work to each other (the inbox) | [general/inbox.md](general/inbox.md) |
| Where specs, architecture, verification strategies, ADRs and proposals live | [Layers](general/documentation.md#layers) |
| What a public repository may name or link; the private repositories' roles | [Public and private repositories](general/documentation.md#public-and-private-repositories) |
| How a change moves: proposal first, the change ID, merge order | [general/changes.md](general/changes.md) |
| What counts as verified, levels of testing, evaluation against a proposal | [general/verification.md](general/verification.md) |
| Which repository follows which commit, and known differences | [general/adoption.md](general/adoption.md) |

## Rules

- **Every rule has a source.** A rule comes from code or a guide we already
  have, or from a decision the owner made. Name the source in the guide's
  sources section. A rule nobody has decided yet is marked **proposed**.
  A pattern seen in the code but not decided is marked **observed**.
- **Each fact lives in one place.** A language guide owns its language. A
  shape owns what is the same across languages and links to the language
  layouts. `general/` owns what holds in every repository. Link; don't copy.
- **Rules are checkable.** Prefer a rule a tool or a reviewer can check: a
  config, a lint, a command that must pass. Say which tool enforces it, or
  that review does.
- **Changes reach the repositories.** When a rule changes, update
  [general/adoption.md](general/adoption.md): which repositories now differ,
  and what they need to change. Don't edit the other repositories from here
  ([standards](general/standards.md#set-here-first-applied-second)).
- `cpp/` came from `rdrsss/conventions-cpp` by `git subtree`, with its
  history. It is now the canonical copy; change it here.

## Writing a language guide

1. Read the code in that language across the repositories named in
   [README.md](README.md#contents). Note the layout, naming, error handling,
   tests, build and lint that are already used.
2. Where repositories differ, list the differences and ask the owner to pick
   one. Don't pick one yourself.
3. Write the guide from [templates/language-guide.md](templates/language-guide.md):
   doctrine, layout for each shape, style, errors, comments, build, tests,
   tooling, sources.
4. Add the configs for its formatter and linter, taken from the repository
   that uses them.
5. Add its row to the shapes table, and update the status in the README.

## Workflow

Follow [general/git.md](general/git.md): branch by intent, draft PR, the
owner merges. Before reporting done, check that every link you changed
resolves and that every new rule names its source or is marked proposed.
