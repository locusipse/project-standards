# Workflows

The engine's [host surfaces](https://github.com/locusipse/centurion-engine/blob/master/docs/cli.md#host-surfaces)
and [ADRs](https://github.com/locusipse/centurion-engine/blob/master/docs/adr/README.md)
define what a script can call. These rules say how to call it so that replay
holds.

## Replay

- **Effects go through activities.** A workflow script computes; it never
  touches files, processes, the network or a clock itself. The sandbox
  removes most of these; don't look for a way around it.
- **No clock, no randomness.** Times come from activity results or from the
  run's recorded start, in epoch milliseconds. If a step needs a random value,
  an activity produces it and the history records it.
- **Keys are stable.** The first argument of `workflow.activity`,
  `workflow.sleep`, `workflow.receive` and the child-run calls is a key that is
  unique within the run and identical on every replay. Build it from the step
  or the loop index (`"draft-" .. round`, `"decide." .. name`), never from
  a value that only exists in one evaluation.
- **One stop per run.** A run that ends with a structured failure does it
  through one call with a fixed key (impulsor's `stop`), then `error`s so
  nothing runs after it.
- **Loops are bounded.** Every loop that calls activities has a cap
  (`max_rounds`), so the run always ends. A loop over many items belongs in one
  activity that checkpoints, not in the script: every call is history that is
  replayed on every evaluation.

## Activities

- Name activities `<namespace>.<name>@<version>`: `example.review@1`,
  `impulsor.stop@1`. The namespace is the consumer that registers the
  activity. Bump the version when the input or result contract changes.
- Wrap calls in one local helper that encodes the input and decodes the
  result, so scripts read as steps:

  ```lua
  local function call(key, name, input)
    return json.decode(workflow.activity(key, "impulsor." .. name .. "@1", json.encode(input)))
  end
  ```

- Check an activity's outcome where it returns. A result that isn't `ok`
  stops the run with an outcome and a reason, not a Lua error deep in a
  later step.

## Input and result

- Decode `workflow.input()` once, at the top or in a memoised `config()`.
- Treat `json.null` as absent: test with a `present(value)` helper, not
  `value ~= nil` alone.
- End with `workflow.complete(json.encode({ ... }))`. The result is a JSON
  object with an `outcome` or `status` field, never a bare string.

## Host surface versions

- State the `lua-5.5-vN` a script needs in its header comment or its bundle
  metadata, and use nothing newer.
- `lua-5.5-v5` and later have no Lua patterns (`string.find`, `match`,
  `gmatch`, `gsub`); search text with `regex` (RE2 syntax).
- Modules loaded with `require` (`lua-5.5-v10` and later) are frozen with the
  run. A module returns a table and has no side effects when loaded.
