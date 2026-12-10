# Lua style

## Formatting

- Indent with two spaces. No tabs.
- Keep lines to 120 columns. Comments in short example scripts may wrap
  earlier; the terminal library's scenario library uses the full width.
- Strings use double quotes. Use single quotes only to avoid escaping.
- Table constructors have a space inside the braces and after each comma:
  `{ outcome = outcome, reason = reason }`. Long tables put one field per line
  with a trailing comma.
- Wrap long calls by breaking after an opening parenthesis or between
  arguments, and indent the continuation by two spaces.

## Naming

| Kind | Convention | Example |
|---|---|---|
| Locals, functions, parameters, table fields | `snake_case` | `send_window`, `expect_kind` |
| Module-level state | `snake_case`, prefixed with the module when it could clash | `scenario_config` |
| Method tables | `<thing>_methods`, methods called with `:` | `chat_methods:launch()` |
| Constants | `snake_case` locals; no `ALL_CAPS` | `duration_units` |
| Unused values | `_` | `for _, kind in ipairs(kinds)` |

Single capital letters for chats in the terminal library's scenarios (`local A = chat("A")`)
are **observed**, not yet a rule: see [DECISIONS.md](../DECISIONS.md).

## Scope and functions

- Everything is `local`. A script defines no globals; a library exports by
  being prepended or by returning a table.
- Define helpers before use, as `local function name(...)`.
- Optional arguments come last, in an `opts` table defaulted at the top:
  `opts = opts or {}`.

## Errors

- Misuse of a helper raises `error(message, 2)`, so the message points at the
  caller. Messages name the function and what it expected:
  `dur: expected a whole number and ms, s, m or h, such as "15s", not ...`.
- Product failures are outcomes, not Lua errors. See
  [workflows](workflows.md#activities).

## Comments

- Each file starts with `--` comments: what it does, the input it expects as
  a JSON example, and anything a reader must know to change it safely (the
  surface version, why a step is an activity).
- Each library function has a comment above it saying what it returns or
  when it stops the run, with an example call where the arguments aren't
  obvious.
- Group a long library into sections with a rule comment:
  `-- ---- Time ----...`.
- Cite the spec, ADR or design section a non-obvious step implements
  (`(design 3.5)`, `(R21)`, `(ADR-0029)`).
