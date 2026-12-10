# Testing Lua

Lua is tested through the host that runs it. There is no standalone Lua test
runner.

- **A workflow is tested beside its host code.** The engine's examples keep
  `<name>.lua` next to the C++ that registers its activities and a
  `<name>.t.cpp` that installs the script, runs it to the end, and checks the
  result and the recorded history. Follow the
  [C++ testing guide](../../cpp/docs/testing.md) for those tests.
- **Test replay, not only the result.** At least one test per workflow
  evaluates it again from its history and checks the run stays
  deterministic, including across a stop and resume when the script waits,
  sleeps or receives.
- **Test each outcome.** A script that can stop with several outcomes has a
  test that reaches each of them, with fake activities returning the outcome
  that triggers it.
- **Scenarios with live side effects are not unit tests.** The terminal
  library's scenarios drive real apps; they run only with the owner's go-ahead and are
  checked by their own evidence and grader, not by `make test`.
- **The repository's gate runs the Lua tests.** A change to a `.lua` file is
  not done until the repository's "verify before done" command passes.
