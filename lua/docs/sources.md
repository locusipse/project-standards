# Sources

Written on 2026-12-06 from the Lua in three private component
repositories: the workflow engine (*engine* below), the terminal library and
the agent harness.

- **The engine**: 24 example scripts under `src/examples/` (338 lines),
  their `*.t.cpp` tests, `src/examples/README.md`, `docs/cli.md` (host
  surfaces, modules) and ADR-0007, ADR-0008, ADR-0029 and ADR-0031.
- **The terminal library**: its scenario library under `lua/` and 18 scenario
  scripts under `scenarios/` (942 lines in all), and `docs/scenario-api.md`.
- **The agent harness**: one test bundle, `src/host/testdata/bundles/echo/`.

| Rule | Source |
|---|---|
| Effects through activities; no clock; times in epoch ms | the terminal library's scenario library header; engine `docs/cli.md` |
| Stable, unique keys derived from the step | engine `src/examples/branch-and-loop/review.lua` comment; the terminal library's key scheme (`decide.<name>`, `trust.<host>.<on/off>`) |
| Bounded loops; long loops in one checkpointing activity | engine `branch-and-loop/review.lua`, `chunked-checkpoint/.../main.lua` |
| `<namespace>.<name>@<version>` activity names | every engine example and the terminal library's `call` |
| One stop per run | the terminal library's `stop` |
| `json.null` handled with `present` | the terminal library's `present` |
| No Lua patterns on v5 and later; use `regex` | engine ADR-0007 and ADR-0008, the terminal library's `docs/scenario-api.md` |
| Modules frozen with the run, returned as tables | engine ADR-0029, `src/examples/lua-activity/format.lua` |
| Two-space indent, double quotes, spaced table braces | every file (no tabs in any first-party `.lua`) |
| 120 columns | the terminal library's scenario library reaches 127, engine examples 121; 120 is **proposed** to match those, below C++'s 130 |
| `error(message, 2)` for misuse | the terminal library's `dur` |
| Header comment with input example | every engine example |
| Section rule comments, spec citations | the terminal library's scenario library |
| Testing beside the host in `*.t.cpp` | engine `src/examples/*/` |
| Replay and per-outcome tests | **proposed**; matches what the engine example tests do |

## Observed, not decided

- Single capital letters for chats and the prefix in the terminal library's scenarios
  (`A`, `B`, `P`).
- Two bundle layouts in the engine examples: a script beside its host code,
  and `bundles/<bundle>/main.lua`.
