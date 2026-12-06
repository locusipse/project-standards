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
repository's `AGENTS.md` from [the template](templates/AGENTS.md).

## Contents

| Area | Guide | Status |
|---|---|---|
| Git, branches, commits, PRs | [general/git.md](general/git.md) | Written |
| Documentation | [general/documentation.md](general/documentation.md) | Written |
| Agent guides (`AGENTS.md`) | [general/agent-guides.md](general/agent-guides.md) | Written |
| Which repository follows what | [general/adoption.md](general/adoption.md) | Written |
| Project shapes | [shapes/README.md](shapes/README.md) | Written; C++ layouts only |
| C++ | [cpp/README.md](cpp/README.md) | Written (from `rdrsss/conventions-cpp`, history kept) |
| Lua | — | To write, from the workflow code in centurion-engine, centurion and impulsor |
| Python | — | To write, from planar's `evals/` |
| Shell | — | To write, from the `scripts/` directories |
| Swift | — | To write, from media-vault |
| Skills, agents and plugins (Markdown) | — | To write, from planar |

A language guide is written from the code we already have, not from scratch:
see [AGENTS.md](AGENTS.md#writing-a-language-guide).

## Using these standards in a repository

- Link to the guide at a commit from the repository's `AGENTS.md`, and
  record in [general/adoption.md](general/adoption.md) which commit it follows.
- Copy configuration files (`.clang-format`, `.clang-tidy`, `Doxyfile.lint`)
  into the repository root. They are copies: update them by copying again.
- A repository that needs a different rule records the exception and its
  reason in its own guide. If the exception should apply everywhere, change
  the standard here instead.

## License

[MIT](LICENSE).
