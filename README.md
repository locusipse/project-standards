# project-standards

How we build software in the [locusipse](https://github.com/locusipse)
organization. Every project in a given language and of a given shape follows
the same layout, style and verification, so opening any repository shows you
where things are and how they were made.

## How it is organized

- **Languages** say how to write code in one language: layout, naming,
  formatting, errors, comments, build, tests and lint configs.
- **Shapes** say what kind of project it is: a command-line tool, a library,
  a service, an app, a plugin. Each shape names what is the same in every
  language (thin entry points, where tests go, what "done" means) and links
  to the layout for that shape in each language guide.
- **General** covers rules for every repository whatever its language: git,
  commits and PRs, documentation, and how to write a repository's agent guide.
- **Templates** are files to copy into a new repository.

To place a new project: pick its shape in [shapes/](shapes/README.md), open
the language guide, copy its configs and the templates, and write the
repository's `AGENTS.md` from [the template](templates/AGENTS.md), its README from
[templates/repository-README.md](templates/repository-README.md) and, when it is
public, its CONTRIBUTING from [templates/CONTRIBUTING.md](templates/CONTRIBUTING.md).

## Contents

| Area | Guide | Status |
|---|---|---|
| Pull request template and adoption instructions | [pr-templates/](pr-templates/README.md) | Written |
| Git, branches, commits, PRs | [general/git.md](general/git.md) | Written |
| Documentation: layers, required documents, developer documentation, public and private repositories, repository files, the README, tone | [general/documentation.md](general/documentation.md) | Written; rules decided 2026-12-06, 2026-12-09 and 2026-12-10, some proposed |
| Changes: proposal first, the change ID, the order pull requests merge in | [general/changes.md](general/changes.md) | Decided 2026-12-09, some forms proposed |
| Verification: what counts as verified, levels of testing, evaluation | [general/verification.md](general/verification.md) | Decided 2026-12-09; levels proposed |
| Agent guides (`AGENTS.md`) | [general/agent-guides.md](general/agent-guides.md) | Written |
| Setting, applying and checking standards | [general/standards.md](general/standards.md) | Decided 2026-12-06 |
| Handing work between sessions (the inbox) | [general/inbox.md](general/inbox.md) | Decided 2026-12-06 |
| Which repository follows what | [general/adoption.md](general/adoption.md) | Written |
| Project shapes | [shapes/README.md](shapes/README.md) | Written |
| C++ | [cpp/README.md](cpp/README.md) | Written (from `rdrsss/conventions-cpp`, history kept) |
| Lua | [lua/README.md](lua/README.md) | Written; [open decisions](lua/DECISIONS.md) |
| Python | [python/README.md](python/README.md) | Written from planar; [open decisions](python/DECISIONS.md) |
| Shell | [shell/README.md](shell/README.md) | Written |
| Agent plugins (skills, agents, manifests) | [plugins/README.md](plugins/README.md) | Written from planar; [open decisions](plugins/DECISIONS.md) |
| Dependencies: third-party code in `vendor/`, locusipse repositories as `extern/` submodules | [general/dependencies.md](general/dependencies.md) | Decided 2026-12-09 |
| Versioned SQL schemas and binary embedding | [general/sql-migrations.md](general/sql-migrations.md) | Decided 2026-12-08 |
| Zig | [zig/README.md](zig/README.md) | Initial CLI and toolchain guide, a comment guide ([docs/comments.md](zig/docs/comments.md)) and a CLI layout ([docs/cli.md](zig/docs/cli.md)); proposed checks marked |
| Swift | — | To write, from media-vault |

A language guide is written from the code we already have, not from scratch:
see [AGENTS.md](AGENTS.md#writing-a-language-guide).

## Using these standards in a repository

- Link to the guide on `main` from the repository's `AGENTS.md`, and record
  in [general/adoption.md](general/adoption.md) which guides it follows. A
  change to a standard lists in `adoption.md` the repositories it leaves
  behind, so linking `main` never hides a difference.
- Copy configuration files (such as `.clang-format`, `.clang-tidy` and
  `Doxyfile.lint` for C++) into the repository root. They are copies: update them by copying again.
- A repository that needs a different rule records the exception and its
  reason in its own guide and in [general/adoption.md](general/adoption.md#known-differences)
  ([standards](general/standards.md#set-here-first-applied-second)). If the
  exception should apply everywhere, change the standard here instead.

## License

[MIT](LICENSE).
