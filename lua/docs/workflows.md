# Workflows

A durable workflow engine runs a workflow script and replays it from its
history. The engine's host surfaces and its documentation define what a
script can call. These rules say how to call it so that replay holds.

## Replay

### lua:effects-in-activities — Effects go through activities

A workflow script computes; it never touches files, processes, the network
or a clock itself. Every effect is an activity. The sandbox removes most of
these; don't look for a way around it.

Why: the engine replays the script from its history; only activity results
are recorded, so an effect made by the script itself happens again, or
differently, on every replay.

Good:

```lua
local listing = call("list-files", "files.list", { dir = input.dir })
```

Bad:

```lua
local handle = io.popen("ls " .. input.dir)
local listing = handle:read("a")
```

*Status:* decided
*Check:* review (`lua:effects-in-activities`).
*Applies:* workflow

### lua:no-clock-random — No clock and no randomness in the script

Times come from activity results or from the run's recorded start, in epoch
milliseconds. If a step needs a random value, an activity produces it and
the history records it.

Why: a clock read or a random number differs on replay, and the run
diverges.

Good:

```lua
local token = call("new-token", "ids.random", {}).value
local deadline = run_started_ms + 15 * 60 * 1000
```

Bad:

```lua
local token = tostring(math.random(1e9))
local deadline = os.time() + 900
```

*Status:* decided
*Check:* review (`lua:no-clock-random`).
*Detect:* search: `os\.(time|clock|date)|math\.random` in workflow `**/*.lua`.
*Applies:* workflow

### lua:stable-keys — Keys are unique in the run and identical on every replay

The first argument of `workflow.activity`, `workflow.sleep`,
`workflow.receive` and the child-run calls is a key that is unique within
the run and identical on every replay. Build it from the step or the loop
index, never from a value that only exists in one evaluation.

Why: the engine matches each call to its recorded result by key; a key that
changes on replay finds no result, or the wrong one.

Good:

```lua
for round = 1, max_rounds do
  local draft = call("draft-" .. round, "review.draft", { round = round })
end
local choice = call("decide." .. name, "review.decide", { name = name })
```

Bad:

```lua
calls = calls + 1
local draft = call("draft-" .. calls, "review.draft", {})
local reply = call("reply-" .. tostring(reply_table), "review.reply", {})
```

*Status:* decided
*Check:* review (`lua:stable-keys`).
*Applies:* workflow

### lua:one-stop — One stop per run, through one call with a fixed key

A run that ends with a structured failure does it through one helper that
makes one call with a fixed key, then raises an `error` so nothing runs
after it.

Why: the failure is recorded exactly once, and no later step can run on top
of it.

Good:

```lua
local function stop(outcome, reason)
  call("stop", "scenario.stop", { outcome = outcome, reason = reason })
  error("stopped: " .. outcome, 0)
end
```

Bad:

```lua
call("stop-" .. step, "scenario.stop", { outcome = "failed" })
-- the script carries on to the next step
```

*Status:* decided
*Check:* review (`lua:one-stop`).
*Applies:* workflow

### lua:bounded-loops — Every loop that calls activities has a cap; long loops are one activity

Every loop that calls activities has a cap, such as `max_rounds`, so the run
always ends. A loop over many items belongs in one activity that
checkpoints, not in the script.

Why: every call is history that is replayed on every evaluation; an
unbounded or long loop makes replay unbounded or slow.

Good:

```lua
for round = 1, input.max_rounds or 3 do
  if call("review-" .. round, "review.check", {}).ok then break end
end
local summary = call("index-all", "files.index_checkpointed", { dir = input.dir })
```

Bad:

```lua
while not call("review-" .. n, "review.check", {}).ok do n = n + 1 end
for _, file in ipairs(all_files) do call("index-" .. file, "files.index", { file = file }) end
```

*Status:* decided
*Check:* review (`lua:bounded-loops`).
*Applies:* workflow

## Activities

### lua:activity-names — Activities are named `<namespace>.<name>@<version>`

Name activities `<namespace>.<name>@<version>`, such as `example.review@1`.
The namespace is the consumer that registers the activity. Bump the version
when the input or result contract changes.

Why: the version lets old histories replay against the contract they were
recorded with.

Good:

```lua
workflow.activity("review-1", "orders.review@2", json.encode(input))
```

Bad:

```lua
workflow.activity("review-1", "review", json.encode(input))
```

*Status:* decided
*Check:* review (`lua:activity-names`).
*Applies:* workflow

### lua:call-helper — Wrap activity calls in one local helper that encodes and decodes

Wrap activity calls in one local helper that encodes the input and decodes
the result, so scripts read as steps.

Why: JSON handling is written once, and each step is one line.

Good:

```lua
local function call(key, name, input)
  return json.decode(workflow.activity(key, "scenario." .. name .. "@1", json.encode(input)))
end
```

Bad:

```lua
local raw = workflow.activity("draft-1", "scenario.draft@1", json.encode({ topic = t }))
local draft = json.decode(raw)
local raw2 = workflow.activity("review-1", "scenario.review@1", json.encode({ draft = draft }))
```

*Status:* decided
*Check:* review (`lua:call-helper`).
*Applies:* workflow

### lua:check-outcome — Check an activity's outcome where it returns

Check an activity's outcome where it returns. A result that isn't `ok`
stops the run with an outcome and a reason, not a Lua error deep in a later
step.

Why: the failure is reported at the step that failed, with its reason.

Good:

```lua
local draft = call("draft-1", "draft", input)
if draft.status ~= "ok" then return stop("draft_failed", draft.reason) end
```

Bad:

```lua
local draft = call("draft-1", "draft", input)
local review = call("review-1", "review", { text = draft.text:upper() })  -- nil index later
```

*Status:* decided
*Check:* review (`lua:check-outcome`).
*Applies:* workflow

## Input and result

### lua:decode-input-once — Decode workflow.input() once

Decode `workflow.input()` once, at the top or in a memoised `config()`.

Why: one decoded table is the single source of input for the whole script.

Good:

```lua
local cached
local function config()
  cached = cached or json.decode(workflow.input())
  return cached
end
```

Bad:

```lua
local topic = json.decode(workflow.input()).topic
local rounds = json.decode(workflow.input()).max_rounds
```

*Status:* decided
*Check:* review (`lua:decode-input-once`).
*Detect:* search: `**/*.lua` files with more than one `workflow\.input\(\)`.
*Applies:* workflow

### lua:json-null — Treat json.null as absent

Treat `json.null` as absent: test with a `present(value)` helper, not
`value ~= nil` alone.

Why: a JSON `null` decodes to `json.null`, which is not `nil`, so
`~= nil` treats it as a value.

Good:

```lua
local function present(value)
  return value ~= nil and value ~= json.null
end
if present(input.limit) then ... end
```

Bad:

```lua
if input.limit ~= nil then ... end
```

*Status:* decided
*Check:* review (`lua:json-null`).
*Applies:* workflow

### lua:complete-object — The result is a JSON object with an outcome or status field

End with `workflow.complete(json.encode({ ... }))`. The result is a JSON
object with an `outcome` or `status` field, never a bare string.

Why: a caller reads the result by field; an object can grow without
breaking them.

Good:

```lua
workflow.complete(json.encode({ outcome = "approved", rounds = round }))
```

Bad:

```lua
workflow.complete("approved")
```

*Status:* decided
*Check:* review (`lua:complete-object`).
*Applies:* workflow

## Host surface versions

### lua:pin-surface — State the lua-5.5-vN a script needs, and use nothing newer

State the host surface version (`lua-5.5-vN`) a script needs in its header
comment or its bundle metadata, and use nothing newer.

Why: the engine serves several surface versions; a script that uses a
newer call than it declares fails on a host that serves only the declared
one.

Good:

```lua
-- Needs lua-5.5-v10 (require).
local format = require("format")
```

Bad:

```lua
-- (no surface version stated)
local format = require("format")
```

*Status:* decided
*Check:* review (`lua:pin-surface`).
*Detect:* search: workflow `**/*.lua` files with no `lua-5\.5-v\d+` in their
header comment.
*Applies:* workflow

### lua:regex-not-patterns — On lua-5.5-v5 and later, search text with regex

`lua-5.5-v5` and later have no Lua patterns (`string.find`, `match`,
`gmatch`, `gsub`). Search text with `regex` (RE2 syntax).

Why: the surface removes Lua patterns; RE2 runs in bounded time.

Good:

```lua
local m = regex.match("^(\\d+)(ms|s|m|h)$", text)
```

Bad:

```lua
local n, unit = text:match("^(%d+)(%a+)$")
```

*Status:* decided
*Check:* review (`lua:regex-not-patterns`).
*Detect:* search:
`string\.(find|match|gmatch|gsub)|:(find|match|gmatch|gsub)\(` in scripts that
state `lua-5.5-v5` or later.
*Applies:* workflow

### lua:frozen-modules — A required module returns a table and has no load-time side effects

Modules loaded with `require` (`lua-5.5-v10` and later) are frozen with the
run. A module returns a table and has no side effects when it is loaded.

Why: the run replays against the module as it was frozen; a load-time
effect would run again on every replay.

Good:

```lua
local M = {}
function M.money(cents) return string.format("%d.%02d", cents // 100, cents % 100) end
return M
```

Bad:

```lua
workflow.activity("audit-load", "audit.log@1", "{}")
money = function(cents) ... end
```

*Status:* decided
*Check:* review (`lua:frozen-modules`).
*Applies:* workflow
