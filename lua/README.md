# Lua conventions

How we write Lua: workflow scripts and Lua activities that a durable
workflow engine runs and replays, and the libraries they load. Every such
script runs inside the engine's sandbox, so these rules are about **replay**
as much as style. The engine's own documentation is the authority on what
its host surface offers; this guide says how to use it.

## Doctrine

A summary of the rules in [docs/](docs/); each line names the entries it
summarizes.

- A workflow is replayed from its history. Everything it does must come out
  the same on every evaluation: effects go through activities, and time,
  randomness and input come from the host, never from the script
  (`lua:effects-in-activities`, `lua:no-clock-random`).
- Every activity call has a key that is unique in the run and the same on
  every replay. Derive keys from the step, not from a counter that changes
  with control flow (`lua:stable-keys`).
- Pin the host surface. A script states the `lua-5.5-vN` it needs, and uses
  only what that version serves (`lua:pin-surface`).
- Data crosses the boundary as JSON: decode the input once, encode every
  activity input and the result (`lua:decode-input-once`,
  `lua:call-helper`, `lua:complete-object`).
- Name things for what they mean in the product, in `snake_case`. Keep
  scripts short; put shared steps in a library or a module (`lua:naming`).
- A failure says what happened and where: a structured outcome for the run,
  and `error(message, level)` that points at the caller for misuse
  (`lua:failures-are-outcomes`, `lua:error-level`).
- Each script starts with a comment saying what it does and the input it
  expects, with an example (`lua:file-header`).

## Layout

| Shape | Layout | Example |
|---|---|---|
| Workflow beside the host code that registers its activities | `src/<area>/<name>.lua`, next to the activities it calls and their tests | `src/orders/refund.lua` beside `refund_activities.cpp` and `refund.t.cpp` |
| Workflow bundle | `.../bundles/<bundle>/main.lua`, plus modules in the same directory | `bundles/nightly-report/main.lua`, `bundles/nightly-report/format.lua` |
| Lua activity and its modules | `<name>.lua` beside the host code, modules returned as tables | `src/activities/summarize.lua` |
| Library prepended to scripts | `lua/<library>.lua` at the repository root | `lua/steps.lua` |
| Scenario or job written as data plus Lua | `scenarios/<scenario>/<step>.lua` with its `config.json` | `scenarios/login-flow/main.lua` |

Which of the first two layouts to use for a new workflow is open: see
[DECISIONS.md](DECISIONS.md).

## Reference

| Document | Covers |
|---|---|
| [Style](docs/style.md) | Formatting, naming, scope, errors, comments |
| [Workflows](docs/workflows.md) | Replay rules, keys, activity names, input and result, host surface versions |
| [Testing](docs/testing.md) | How Lua is tested through its host |
| [Decisions](DECISIONS.md) | Open questions about the rules |

## Configurations

No Lua formatter or linter is chosen yet. Until one is
([DECISIONS.md](DECISIONS.md)), review enforces [style](docs/style.md), and
the host's tests enforce [replay](docs/workflows.md): a script that diverges
on replay ends its run as nondeterministic.
