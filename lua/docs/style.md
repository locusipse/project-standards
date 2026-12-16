# Lua style

Formatting, naming, scope, errors and comments for workflow scripts,
activities and the libraries they load. No formatter or linter is chosen
yet, so review checks every rule on this page.

## Formatting

### lua:indent — Two spaces, no tabs

Indent with two spaces. No tabs.

Why: one indent everywhere keeps diffs clean without a formatter.

Good:

```lua
if round > max_rounds then
  return stop("too_many_rounds")
end
```

Bad:

```lua
if round > max_rounds then
	return stop("too_many_rounds")
end
```

*Status:* decided
*Check:* review (`lua:indent`).
*Detect:* search: `\t` in `**/*.lua`, and lines indented by an odd number of
spaces.

### lua:line-width — Lines up to 120 columns

Keep lines to 120 columns. Comments in short example scripts may wrap
earlier; a long library may use the full width. Whether to match C++'s 130
is [DECISIONS.md](../DECISIONS.md) item 3.

Why: a fixed width keeps code readable side by side and in review.

Good:

```lua
local result = call("draft-" .. round, "review.draft", {
  topic = config().topic, round = round,
})
```

Bad:

```lua
local result = call("draft-" .. round, "review.draft", { topic = config().topic, round = round, previous = previous_draft, notes = notes })
```

*Status:* proposed
*Check:* review (`lua:line-width`).
*Detect:* search: `^.{121,}$` in `**/*.lua`.

### lua:quotes — Double quotes; single quotes only to avoid escaping

Strings use double quotes. Use single quotes only to avoid escaping a double
quote.

Why: one quote style, with an exception that only saves backslashes.

Good:

```lua
local name = "review"
local hint = 'expected "15s" or "2m"'
```

Bad:

```lua
local name = 'review'
```

*Status:* decided
*Check:* review (`lua:quotes`).
*Detect:* search: `'[^'\"]*'` in `**/*.lua`: a single-quoted string that holds
no double quote.

### lua:table-braces — Spaces inside braces and after commas; long tables one field per line

Table constructors have a space inside the braces and after each comma. A
long table puts one field per line, with a trailing comma.

Why: tables are most of the data in a workflow; a fixed shape makes them
easy to scan and to diff.

Good:

```lua
local short = { outcome = outcome, reason = reason }
local long = {
  outcome = "stopped",
  reason = reason,
  round = round,
}
```

Bad:

```lua
local short = {outcome=outcome,reason=reason}
local long = { outcome = "stopped", reason = reason, round = round, detail = detail, at = at }
```

*Status:* decided
*Check:* review (`lua:table-braces`).

### lua:wrap-calls — Wrap after an opening parenthesis or between arguments, indented two spaces

Wrap a long call by breaking after an opening parenthesis or between
arguments, and indent the continuation by two spaces.

Why: the break shows where the arguments start, and the indent matches the
block indent.

Good:

```lua
workflow.complete(
  json.encode({ outcome = "ok", rounds = round })
)
```

Bad:

```lua
workflow.complete(json.encode({ outcome = "ok",
                                rounds = round }))
```

*Status:* decided
*Check:* review (`lua:wrap-calls`).

## Naming

### lua:naming — snake_case for everything; method tables named `<thing>_methods`; _ for unused values

| Kind | Convention | Example |
|---|---|---|
| Locals, functions, parameters, table fields | `snake_case` | `send_window`, `expect_kind` |
| Module-level state | `snake_case`, prefixed with the module when it could clash | `scenario_config` |
| Method tables | `<thing>_methods`, methods called with `:` | `chat_methods:launch()` |
| Constants | `snake_case` locals; no `ALL_CAPS` | `duration_units` |
| Unused values | `_` | `for _, kind in ipairs(kinds)` |

Name things for what they mean in the product. Single capital letters as a
scenario's names for its actors are an open question
([DECISIONS.md](../DECISIONS.md) item 4).

Why: one case for every name keeps scripts short and uniform; the method
table suffix and `_` say what a name is for.

Good:

```lua
local duration_units = { ms = 1, s = 1000 }
for _, kind in ipairs(kinds) do
  expect_kind(kind)
end
```

Bad:

```lua
local DURATION_UNITS = { ms = 1, s = 1000 }
for i, kind in ipairs(kinds) do
  expectKind(kind)
end
```

*Status:* decided
*Check:* review (`lua:naming`).

## Scope and functions

### lua:locals-only — Everything is local; a script defines no globals

Every variable and function is `local`. A script defines no globals; a
library exports by being prepended or by returning a table.

Why: a global leaks between scripts and modules and can collide with a host
global.

Good:

```lua
local M = {}
function M.format(value) return tostring(value) end
return M
```

Bad:

```lua
function format(value) return tostring(value) end
```

*Status:* decided
*Check:* review (`lua:locals-only`).
*Detect:* search: `^function [a-z_]|^[a-z_][a-z0-9_]* = ` in `**/*.lua`: a
definition at column 0 with no `local`.

### lua:helpers-before-use — Define helpers before use with local function

Define a helper before its first use, as `local function name(...)`.

Why: a `local function` is in scope only after its definition; defining it
first makes the order of a script its reading order.

Good:

```lua
local function present(value)
  return value ~= nil and value ~= json.null
end

if present(input.limit) then ... end
```

Bad:

```lua
if present(input.limit) then ... end   -- nil: defined below

present = function(value) ... end
```

*Status:* decided
*Check:* review (`lua:helpers-before-use`).

### lua:opts-table — Optional arguments last, in an opts table defaulted at the top

Optional arguments come last, in one `opts` table defaulted at the top of
the function with `opts = opts or {}`.

Why: callers name the options they pass, and adding an option changes no
call.

Good:

```lua
local function wait_for(key, pattern, opts)
  opts = opts or {}
  local timeout = opts.timeout or "30s"
end
```

Bad:

```lua
local function wait_for(key, pattern, timeout, retries, quiet)
end
```

*Status:* decided
*Check:* review (`lua:opts-table`).

## Errors

### lua:error-level — Misuse raises error(message, 2) naming the function and what it expected

Misuse of a helper raises `error(message, 2)`, so the message points at the
caller. The message names the function and what it expected.

Why: level 2 blames the line that misused the helper, not the helper.

Good:

```lua
error('dur: expected a whole number and ms, s, m or h, such as "15s", not ' .. tostring(text), 2)
```

Bad:

```lua
error("bad input")
```

*Status:* decided
*Check:* review (`lua:error-level`).

### lua:failures-are-outcomes — Product failures are outcomes, not Lua errors

A product failure ends the run with an outcome and a reason, not a Lua
error. See `lua:check-outcome` and `lua:one-stop` in
[workflows](workflows.md).

Why: an outcome is data the caller can act on; a Lua error is a stack trace.

Good:

```lua
if result.status ~= "ok" then
  return stop("review_failed", result.reason)
end
```

Bad:

```lua
assert(result.status == "ok", "review failed")
```

*Status:* decided
*Check:* review (`lua:failures-are-outcomes`).

## Comments

### lua:file-header — Each file starts with what it does and its input as a JSON example

Each file starts with `--` comments: what it does, the input it expects as a
JSON example, and anything a reader must know to change it safely, such as
the surface version or why a step is an activity.

Why: a workflow is started with JSON; the header shows how without reading
the code.

Good:

```lua
-- Draft a reply, review it, and revise up to max_rounds times.
-- Input: { "topic": "refund policy", "max_rounds": 3 }
-- Needs lua-5.5-v10 (require). Drafting is an activity: it calls a model.
```

Bad:

```lua
local input = json.decode(workflow.input())
```

*Status:* decided
*Check:* review (`lua:file-header`).
*Detect:* search: `**/*.lua` files whose first line is not a `--` comment.

### lua:function-comments — Each library function says what it returns or when it stops the run

Each library function has a comment above it saying what it returns or when
it stops the run, with an example call where the arguments are not obvious.

Why: library functions are called from many scripts; their contract must be
readable at the definition.

Good:

```lua
-- Milliseconds in a duration such as "15s" or "2m"; misuse raises.
-- dur("90s") --> 90000
local function dur(text)
```

Bad:

```lua
local function dur(text)
```

*Status:* decided
*Check:* review (`lua:function-comments`).

### lua:section-comments — Group a long library into sections with a rule comment

Group a long library into sections, each headed by a rule comment.

Why: a reader finds a part of a long file by scanning for its rule.

Good:

```lua
-- ---- Time ----------------------------------------------------------------
local function dur(text) ... end
```

Bad: a 600-line library with no section breaks.

*Status:* decided
*Check:* review (`lua:section-comments`).

### lua:cite-specs — Cite the spec, ADR or design section a non-obvious step implements

Cite the spec, ADR or design section a non-obvious step implements, by a
path or link its reader can open, and give the reason in words
([`docs:resolvable-references`](../../general/documentation.md#docsresolvable-references--comments-user-visible-strings-test-names-and-docs-cite-only-what-their-reader-can-open)).
Where the document is not one the reader can open, the reason alone stays.

Why: the citation says why the step exists and where to check it; a section
number the reader cannot open says neither.

Good:

```lua
-- One stop per run, so the outcome is recorded once
-- (docs/design.md#stopping-a-run).
```

Bad:

```lua
-- important, don't change (design 3.5)
```

*Status:* decided
*Check:* review (`lua:cite-specs`).
