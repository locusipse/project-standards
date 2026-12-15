# project-standards

Good practice for building software: a catalog of rules that agents and
people consult while they work. Every project in a given language and of a
given shape follows the same layout, style and verification, so opening any
repository shows you where things are and how they were made. The catalog
stands alone: it describes practice and tracks no repository.

## How it is organized

- **Languages** say how to write code in one language: layout, naming,
  formatting, errors, comments, build, tests and lint configs.
- **Shapes** say what kind of project it is: a command-line tool, a library,
  a service, an app, a plugin. Each shape names what is the same in every
  language (thin entry points, where tests go, what "done" means) and links
  to the layout for that shape in each language guide.
- **General** covers rules for every repository whatever its language: git,
  commits and PRs, documentation, and how to write a repository's agent guide.
- **The index** ([index/rules.json](index/rules.json)) lists every rule as
  data: its ID, status, check, detect line, the shapes and scopes it applies
  to and a digest of its text ([index/README.md](index/README.md)). It is
  generated from the guides by `make index`.
- **Templates** are files to copy into a new repository, and the starting
  points for a proposal ([templates/proposal.md](templates/proposal.md)) and
  an ADR ([templates/adr.md](templates/adr.md)).

To place a new project: pick its shape and scope in
[shapes/](shapes/README.md), open the language guide, copy its configs and the templates, and write the
repository's `AGENTS.md` from [the template](templates/AGENTS.md), its README from
[templates/repository-README.md](templates/repository-README.md) and, when it is
public, its CONTRIBUTING from [templates/CONTRIBUTING.md](templates/CONTRIBUTING.md).

## Contents

| Area | Guide | Status |
|---|---|---|
| Pull request template and how to adopt it | [pr-templates/](pr-templates/README.md) | Written |
| Proposal and ADR templates | [templates/proposal.md](templates/proposal.md), [templates/adr.md](templates/adr.md) | Written |
| Git, branches, commits, PRs | [general/git.md](general/git.md) | Written |
| Documentation: layers, required documents, developer documentation, public and private repositories, repository files, the README, tone | [general/documentation.md](general/documentation.md) | Written; some rules proposed |
| Verification: what counts as verified, levels of testing | [general/verification.md](general/verification.md) | Written; levels proposed |
| Agent guides (`AGENTS.md`) | [general/agent-guides.md](general/agent-guides.md) | Written |
| Setting, applying and checking standards; the rule entry | [general/standards.md](general/standards.md) | Written |
| Project shapes and scopes | [shapes/README.md](shapes/README.md) | Written; service, app, web application and scope rules proposed |
| The rule index, versions, areas and profiles | [general/standards.md](general/standards.md#the-index-versions-and-profiles), [index/README.md](index/README.md) | Written; proposed |
| C++ | [cpp/README.md](cpp/README.md) | Written |
| Go | [go/README.md](go/README.md) | Initial, written before any Go code; every rule proposed |
| Lua | [lua/README.md](lua/README.md) | Written; [open decisions](lua/DECISIONS.md) |
| Python | [python/README.md](python/README.md) | Written; [open decisions](python/DECISIONS.md) |
| Shell | [shell/README.md](shell/README.md) | Written |
| Agent plugins (skills, agents, manifests) | [plugins/README.md](plugins/README.md) | Written; [open decisions](plugins/DECISIONS.md) |
| Dependencies: third-party code in `vendor/`, first-party repositories as `extern/` submodules | [general/dependencies.md](general/dependencies.md) | Written |
| Versioned SQL schemas and binary embedding | [general/sql-migrations.md](general/sql-migrations.md) | Written |
| Logging: the shape of a log record | [general/logging.md](general/logging.md) | Written; proposed |
| Zig | [zig/README.md](zig/README.md) | Initial CLI and toolchain guide, a comment guide ([docs/comments.md](zig/docs/comments.md)) and a CLI layout ([docs/cli.md](zig/docs/cli.md)); proposed checks marked |
| TypeScript and JavaScript | [typescript/README.md](typescript/README.md) | Initial, written before any TypeScript service or web application; every rule but `typescript:gitignore` proposed; [open decisions](typescript/DECISIONS.md) |
| Swift | [swift/README.md](swift/README.md) | Initial, written before any Swift code; every rule proposed; [open decisions](swift/DECISIONS.md) |

Every rule is a catalog entry with an ID, the rule, why, good and bad
snippets, its status and what checks it
([the rule entry](general/standards.md#the-rule-entry)). New rules arrive
through proposals: see [AGENTS.md](AGENTS.md#writing-a-language-guide).

## Using these standards in a repository

- Link to the guides on `main` from the repository's `AGENTS.md`, and record
  there the version, areas, shape and scope the repository follows
  ([`std:profile-recorded`](general/standards.md#the-index-versions-and-profiles)).
  `tools/rule_index.py --profile <areas>:<shape>:<scope>` prints that
  profile's rules.
- Copy configuration files (such as `.clang-format`, `.clang-tidy` and
  `Doxyfile.lint` for C++) into the repository root. They are copies: update them by copying again.
- A repository that needs a different rule records the exception and its
  reason in its own `AGENTS.md`
  ([`std:exceptions-recorded`](general/standards.md#stdexceptions-recorded--an-exception-is-recorded-in-the-repositorys-guide)).
  If the exception should apply everywhere, change the standard here
  instead.

## License

[MIT](LICENSE).
