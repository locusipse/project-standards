# Project shapes

A shape is the kind of project a repository is, whatever its language. Pick
the shape first: it decides the layout, and the language guide fills in the
file names. A repository can contain more than one shape (the workflow engine
is a library with a command-line tool on top of it). The rules below hold in
every language.

| Shape | What it is | Example | Layout |
|---|---|---|---|
| Command-line tool | A program run from a terminal or a script: parse arguments, call into the domain, print, exit with a code. | The workflow engine's command-line tool | C++: [`src/cmds/<command>/`](../cpp/docs/organization.md#where-code-belongs). Python: [layouts](../python/README.md). Zig: [CLI programs](../zig/README.md#command-line-programs) |
| Library | Reusable code with no product rules in it, consumed by other targets or repositories. | The workflow engine's `src/libs/` | C++: [`src/libs/<library>/`](../cpp/docs/organization.md#where-code-belongs) |
| Service | A long-running process: start up, serve requests or events, shut down cleanly. | The workflow engine's daemon (planned) | C++: [`src/services/<service>/`](../cpp/docs/organization.md#where-code-belongs) |
| Workflow | A Lua script the engine runs and replays: steps, activity calls, a result. | The workflow engine's `src/examples/` | Lua: [layouts](../lua/README.md#layout) |
| Desktop or mobile app | A program with a user interface and its own lifecycle. | media-vault (Swift) | Swift guide to write |
| Agent plugin | Skills, agents, references and manifests for Claude Code or Codex. No compiled code. | planar | [Plugins](../plugins/README.md) |
| Test harness | A program whose product is test runs and their evidence. | The terminal library's scenario runner | Command-line tool layout, with scenarios as data ([Lua](../lua/README.md#layout)) |

Scripts that glue these together follow the [shell guide](../shell/README.md).

## Rules for every shape

- **Entry points are thin.** `main`, a command handler, a service's request
  handler or an app's view only parse input, assemble dependencies, call the
  domain and present the result. Product behaviour lives in domain code, and
  reusable facilities in libraries.
- **Dependencies point one way:** entry points → domain → libraries →
  third-party. Libraries never depend on the domain. Entry points don't
  depend on each other; they share through domain or library code.
- **Third-party APIs are wrapped** behind a first-party module, so they can be
  replaced or faked in tests.
- **Process resources are explicit.** Pass them in a context object, not
  through global mutable state.
- **Unit tests live beside the code; integration tests live in their own
  root directory**, by domain.
- **A green command proves the work ran.** Each repository names the command
  that must pass before work is reported done, and that command fails if
  the tests it means to run were not found or not run.
- **Builds are reproducible.** Dependencies are pinned: third-party code
  committed under `vendor/`, locusipse repositories as submodules under
  `extern/` ([dependencies](../general/dependencies.md)). Nothing on the
  build machine decides what the project means.

## Shape-specific rules

- **Command-line tool:** exit codes are documented, and they are part of
  the interface. Errors go to stderr, results to stdout. Output that scripts
  read has a machine-readable form.
- **Library:** every exported declaration has a contract comment. Expected
  failures are return values, not exceptions or aborts.
- **Service:** startup, readiness and shutdown are explicit and tested.
  Configuration comes from flags or a file named in the guide, never from
  ambient state.
- **Agent plugin:** Markdown specs are the source of truth; skills and agents
  cite the spec sections they implement. Nothing writes outside its project
  directory.

## Sources

The rules for every shape generalise
[cpp/docs/organization.md](../cpp/docs/organization.md) and the C++
doctrine. The agent-plugin rules come from planar's guide. The command-line
tool and service rules are **proposed**.
