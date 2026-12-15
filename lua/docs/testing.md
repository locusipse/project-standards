# Testing Lua

Lua is tested through the host that runs it. There is no standalone Lua test
runner.

### lua:test-beside-host — A workflow is tested beside its host code

Keep a workflow's `<name>.lua` next to the host code that registers its
activities, and a test beside them that installs the script, runs it to the
end, and checks the result and the recorded history. Write those tests by
the host language's guide, such as the [C++ testing guide](../../cpp/docs/testing.md).

Why: a script only means something with the activities it calls; the test
runs both together.

Good:

```text
src/orders/refund.lua
src/orders/refund_activities.cpp
src/orders/refund.t.cpp      # installs refund.lua, runs it, checks result and history
```

Bad:

```text
src/orders/refund.lua
tests/lua/refund_spec.lua    # runs the script in plain Lua with no host
```

*Status:* decided
*Check:* review (`lua:test-beside-host`).
*Applies:* workflow

### lua:test-replay — At least one test per workflow replays it

At least one test per workflow evaluates it again from its history and
checks the run stays deterministic, including across a stop and resume when
the script waits, sleeps or receives.

Why: a result test passes on a script that would diverge on replay; only a
replay test catches it.

Good: the test runs the workflow, restarts the host from the recorded
history, evaluates it again, and asserts the run completes with the same
result and no nondeterminism error.

Bad: the only test runs the workflow once and checks the final result.

*Status:* proposed
*Check:* review (`lua:test-replay`).
*Applies:* workflow

### lua:test-outcomes — Each outcome has a test that reaches it

A script that can stop with several outcomes has a test that reaches each of
them, with fake activities returning the outcome that triggers it.

Why: an outcome no test reaches is an outcome nobody has seen work.

Good: `refund.t.cpp` has `approved`, `rejected` and `too_many_rounds`
cases, each with a fake `review` activity that returns what leads there.

Bad: one happy-path test; the `rejected` branch has never run.

*Status:* proposed
*Check:* review (`lua:test-outcomes`).
*Applies:* workflow

### lua:live-scenarios-not-unit — Scenarios with live side effects are not unit tests

A scenario that drives real applications runs only with the owner's
go-ahead, and is checked by its own evidence and grader, not by
`make test`.

Why: live effects are slow, costly and not repeatable; the unit gate must be
none of those.

Good: `make test` runs the host's Lua tests; scenarios run through their own
command after approval, and a grader reads their evidence.

Bad: `make test` launches the scenarios against real applications.

*Status:* decided
*Check:* review (`lua:live-scenarios-not-unit`).

### lua:gate-runs-lua — The repository's gate runs the Lua tests

The repository's gate runs the Lua tests. A change to a `.lua` file is not
done until the repository's "verify before done" command passes.

Why: Lua has no runner of its own; the host's gate is where its tests run.

Good: a change to `refund.lua` reports the repository's verify command
passing.

Bad: a change to `refund.lua` is reported done after reading the diff.

*Status:* decided
*Check:* review (`lua:gate-runs-lua`).
