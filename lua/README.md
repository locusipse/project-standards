# Lua conventions

How we write Lua: workflows and Lua activities that run on the
organization's workflow engine, a private component repository, and the
libraries they load. Every Lua file we have runs inside the engine's sandbox,
so these rules are about **replay** as much as style. The engine's own docs
are the authority on what the host surface offers; this guide says how we use
it.

## Doctrine

- A workflow is replayed from its history. Everything it does must come out
  the same on every evaluation: effects go through activities, and time,
  randomness and input come from the host, never from the script.
- Every activity call has a key that is unique in the run and the same on
  every replay. Derive keys from the step, not from a counter that changes
  with control flow.
- Pin the host surface. A bundle states the `lua-5.5-vN` it needs, and uses
  only what that version serves.
- Data crosses the boundary as JSON: decode the input once, encode every
  activity input and the result.
- Name things for what they mean in the product, in `snake_case`. Keep
  scripts short; put shared steps in a library or a module.
- A failure says what happened and where: a structured outcome for the run,
  and `error(message, level)` that points at the caller for misuse.
- Each script starts with a comment saying what it does and the input it
  expects, with an example.

## Layout

| Shape | Layout | Example |
|---|---|---|
| Workflow beside the C++ that hosts it | `src/<area>/<name>.lua`, next to the activities it calls and their `*.t.cpp` tests | The engine's `src/examples/branch-and-loop/review.lua` |
| Workflow bundle | `.../bundles/<bundle>/main.lua`, plus modules in the same directory | The engine's `src/examples/fan-out/bundles/scan/main.lua` |
| Lua activity and its modules | `<name>.lua` beside the host code, modules returned as tables | The engine's `src/examples/lua-activity/` |
| Library prepended to scripts | `lua/<project>.lua` at the repository root | The terminal library's scenario library, `lua/<project>.lua` |
| Scenario or job written as data plus Lua | `scenarios/<scenario>/<step>.lua` with its `config.json` | The terminal library's `scenarios/t071/` |

Which of the first two layouts to use for a new workflow is open: see
[DECISIONS.md](DECISIONS.md).

## Reference

| Document | Covers |
|---|---|
| [Style](docs/style.md) | Formatting, naming, tables, functions, errors, comments |
| [Workflows](docs/workflows.md) | Replay rules, keys, activity names, input and result, host surface versions |
| [Testing](docs/testing.md) | How Lua is tested through its host |
| [Sources](docs/sources.md) | Where each rule came from, observed patterns |
| [Decisions](DECISIONS.md) | Choices still open |

## Configurations

There is no Lua formatter or linter in use yet. Until one is chosen
([DECISIONS.md](DECISIONS.md)), review enforces [style](docs/style.md), and
the host's tests enforce [replay](docs/workflows.md): a script that diverges
on replay ends its run `nondeterministic`.
