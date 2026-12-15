# Testing conventions

How C++ tests are written, placed, isolated and run, and what a passing gate
must prove.

Unit, component, and integration describe test scope. Black-box describes how
a test interacts with the subject: through an observable interface rather
than internal implementation calls. An integration test may be black-box or
exercise components in-process. For CLI black-box tests, supply arguments and
assert stdout, stderr, exit status, and resulting state; service tests
exercise the service's request or event contract and observable state.

### cpp:catch2-tests — C++ tests are Catch2 cases in `*.t.cpp`, discovered by CTest

Use Catch2 cases in `*.t.cpp` files for C++ tests. Colocate unit and focused
component tests with the code; place system integration scenarios under
`integration_tests/<domain>/` at the repository root. Build tests as separate
executables and discover individual cases through CTest.

Why: one framework and one naming pattern let the build find every test and
report each case on its own.

Good:

```cpp
// src/libs/retry/retry.t.cpp
#include <catch2/catch_test_macros.hpp>
import project.retry;

TEST_CASE("delay doubles after each failure") {
  auto policy = project::retry_policy{.attempts_ = 3, .factor_ = 2.0};
  REQUIRE(project::delay_for(policy, 2) == std::chrono::milliseconds{400});
}
```

Bad:

```cpp
// tests/retry_test.cpp
#include <gtest/gtest.h>
TEST(Retry, Works) { EXPECT_TRUE(true); }
```

*Status:* decided
*Check:* review.

## Integration testing

Integration tests exercise systems as a whole or substantial combinations of
their components. They verify behavior across boundaries: domains, services,
processes, storage, and other dependencies working together. Some cover an
end-to-end user workflow; others focus on a subsystem or a specific
interaction. An integration test does not have to cover the entire deployed
product.

### cpp:integration-layout — integration scenarios are grouped by the domain they verify

Organize integration tests by the domain whose behavior they verify:

```text
integration_tests/
├── CMakeLists.txt              # compose integration suites
├── <domain>/
│   ├── CMakeLists.txt          # C++ scenario targets and test registration
│   ├── <workflow>.t.cpp       # system behavior scenarios
│   └── fixtures/              # domain-specific setup and test data, if needed
└── support/                   # shared harness and stack setup, if needed
```

Why: a reader looking for how a domain behaves end to end finds it in one
directory.

Good:

```text
integration_tests/catalog/update_item.t.cpp
integration_tests/billing/monthly_invoice.t.cpp
```

Bad:

```text
integration_tests/test1.t.cpp
integration_tests/slow/all_scenarios.t.cpp
```

*Status:* decided
*Check:* review.

### cpp:bdd-scenarios — integration scenarios are Given / When / Then in domain terms

Usually write scenarios in BDD style: **Given** a meaningful system state,
**When** an actor performs an operation, **Then** observable behavior and
resulting state satisfy the contract. Use scenario names and steps that
describe domain behavior. Catch2's BDD-style cases are suitable for C++;
separate feature files or a particular BDD runner are not required.

Why: each step names a state or an action the domain recognizes, so a
failure reads as broken behavior.

Good:

```cpp
SCENARIO("an updated item is read back from the cache") {
  GIVEN("a stored catalog item and a populated cache") {
    WHEN("the item is updated through the service") {
      THEN("a subsequent read returns the updated value") {
```

Bad:

```cpp
TEST_CASE("cache test") {
  setup_db();
  call_endpoint_3();
  REQUIRE(check_row(7));
```

*Status:* decided
*Check:* review.

## External resources and execution

See [CMake test targets](cmake.md#unit-and-integration-test-targets) for
suite registration, labels, and CTest fixtures for stack setup and cleanup.

### cpp:integration-resources — each suite declares its resources, isolates them and cleans up

Some scenarios run entirely in-process or with local fixtures. Others require
a stack with a database, cache, broker, or other services. Declare each
suite's requirements and provide a repeatable way to start or connect to its
test resources, initialize state, and clean up afterward. Keep stack
configuration and fixture setup with the suite or in shared
`integration_tests/support/`.

- Use isolated test resources and data. Keep concurrent runs from sharing
  mutable fixture state, and clean up resources owned by the run on failure.
- Check readiness with bounded waits before exercising the system. Report
  setup failures with enough diagnostics to distinguish them from failed
  behavior assertions.
- Document the command, configuration, and resources needed to run each
  suite. Label integration tests separately so they can be selected
  deliberately.

Why: a suite anyone can start and that cleans up after itself can run in
parallel and on any machine.

Good:

```cpp
auto db = test_support::start_postgres({.name_ = unique_run_name(), .ready_within_ = 30s});
REQUIRE(db.has_value());   // the diagnostic says which container failed and why
```

Bad:

```cpp
auto db = connect("postgres://localhost/shared_test_db");   // whatever is running
std::this_thread::sleep_for(10s);
```

*Status:* decided
*Check:* review.

### cpp:no-silent-skip — a selected suite with missing resources fails

When an integration suite is selected, missing required resources are a
setup failure, not a silent skip or a successful empty run. If the ordinary
local test command excludes stack-dependent suites, state that explicitly and
identify the full gate or CI job that runs them.

Why: a skip that reports green hides that nothing was tested.

Good:

```cpp
if (!stack_available()) {
  FAIL("catalog stack not reachable at " << endpoint() << "; start it with make stack-up");
}
```

Bad:

```cpp
if (!stack_available()) {
  SKIP("no stack");
}
```

*Status:* decided
*Check:* review.

## Meaningful scenarios

### cpp:scenario-names — scenarios are named for the workflow they exercise

Name scenarios for the workflow they exercise.

Why: the name is what a failure report shows first.

Good:

```cpp
SCENARIO("archiving a project hides it from the default listing")
```

Bad:

```cpp
SCENARIO("archive_test_2")
```

*Status:* decided
*Check:* review.

### cpp:workflow-tests — a new command or flag gets a realistic workflow test that asserts post-state

A new command or flag needs a realistic workflow test. Existence and valid
JSON alone do not establish useful behavior. For command workflow tests, seed
through the public command surface and assert observable post-state after
mutations. Successful exit alone does not prove a mutation occurred.
Low-level storage unit tests can operate directly on their storage fixture.

Why: a command can exit 0 and print valid JSON while doing nothing.

Good:

```cpp
run_cli({"item", "add", "--name", "lamp"});
run_cli({"item", "rename", "lamp", "desk-lamp"});
auto listed = run_cli({"item", "list", "--json"});
REQUIRE(listed.exit_code_ == 0);
REQUIRE(names_in(listed.stdout_) == std::vector<std::string>{"desk-lamp"});
```

Bad:

```cpp
auto result = run_cli({"item", "rename", "lamp", "desk-lamp"});
REQUIRE(result.exit_code_ == 0);
REQUIRE(is_valid_json(result.stdout_));
```

*Status:* decided
*Check:* review.
*Applies:* cli, test-harness

### cpp:snapshot-between-steps — preservation is tested against values captured earlier, not recomputed

Snapshot values between steps when testing preservation across transitions.
Do not rebuild the expected answer from the implementation under test.

Why: an expected value computed by the code under test agrees with the bug.

Good:

```cpp
auto const before = read_item(store, id);
migrate(store);
REQUIRE(read_item(store, id) == before);
```

Bad:

```cpp
migrate(store);
REQUIRE(read_item(store, id) == build_item_like_migrate_does(id));
```

*Status:* decided
*Check:* review.

### cpp:loud-helpers — test helpers fail with a diagnostic instead of returning a fallback

Test helpers fail loudly with useful diagnostics when their contract cannot
be fulfilled. Do not return plausible fallback values that hide failures.

Why: a fallback value lets the test pass against data the helper never
produced.

Good:

```cpp
auto load_fixture(std::string_view name) -> std::string {
  auto text = read_file(fixture_dir() / name);
  if (!text) {
    FAIL("fixture " << name << " missing: " << text.error().message_);
  }
  return *text;
}
```

Bad:

```cpp
auto load_fixture(std::string_view name) -> std::string {
  return read_file(fixture_dir() / name).value_or("{}");
}
```

*Status:* decided
*Check:* review.

### cpp:contract-tests-together — a change to public output updates its contract tests and docs in the same change

Changes to public output, exit codes, or state transitions update the
corresponding contract tests and reference docs together.

Why: a contract that changes without its tests and docs is no longer a
contract.

Good: a change that makes `item list` exit 3 on an empty store updates the
exit-code test and the exit-code table in `docs/` in the same commit.

Bad: the exit code changes, the old test is deleted, and the docs still say
0.

*Status:* decided
*Check:* review.

## Isolation and concurrency

### cpp:test-isolation — every test owns its temporary resources and every write surface is scratch

Give each test its own temporary resources and clean them up. Exercise local
HTTP implementations against a loopback fixture server. From-source binaries
must receive a scratch data path and scratch home/config paths whenever they
can touch persistent state. Isolate every write surface before launching the
binary.

Why: a test that writes to the developer's home or shares a directory with
another test damages real data and fails at random.

Good:

```cpp
auto scratch = test_support::temp_dir{};
auto env = test_support::env{{"HOME", scratch / "home"}, {"XDG_CONFIG_HOME", scratch / "config"}};
run_cli({"--data", (scratch / "data").string(), "init"}, env);
```

Bad:

```cpp
run_cli({"init"});   // writes to ~/.local/share and the real config
```

*Status:* decided
*Check:* review.

### cpp:assert-on-test-thread — Catch2 assertions run only on the test thread

Keep Catch2 assertions and reporting on the test thread. Worker threads
return or record results; join them before asserting. Audit helpers called
from workers too, since an indirect `REQUIRE` has the same problem as a
direct one. A heuristic lint can help catch violations, but review indirect
and cross-file calls as well.

Why: Catch2's assertion machinery is not thread-safe; an assertion on a
worker can crash or be lost.

Good:

```cpp
auto results = std::vector<int>(4);
auto workers = std::vector<std::jthread>{};
for (auto i = 0; i < 4; ++i) {
  workers.emplace_back([&, i] { results[i] = work(i); });
}
workers.clear();   // joins
REQUIRE(std::ranges::all_of(results, [](int r) { return r == 0; }));
```

Bad:

```cpp
auto workers = std::vector<std::jthread>{};
for (auto i = 0; i < 4; ++i) {
  workers.emplace_back([i] { REQUIRE(work(i) == 0); });
}
```

*Status:* decided
*Check:* review.

## Gates that prove work ran

### cpp:make-gates — `make test` is the local suite; `make test-all` is the full pre-PR gate

`make test` runs the documented local suite. It may exclude explicitly
labeled stack-dependent integration suites. `make test-all` runs the full
required pre-PR gate, including those integration suites, contract checks,
and lint. Provision required resources first, or have the gate provision
them. If CI splits this work across jobs, all required jobs together must
cover the same gate; a local-only pass must not be reported as a full-gate
pass. Tidy remains advisory; formatting and documentation lint gate.

Why: "tests pass" must mean the same thing every time it is reported.

Good:

```make
test:
	ctest --preset debug -LE integration
test-all: fmt-check doc-lint
	ctest --preset debug
```

Bad:

```make
test-all: test
	@echo "integration tests need the stack; skipped"
```

*Status:* decided
*Check:* review.

### cpp:discovery-check — a green run proves the selected cases ran

Compare the cases in test binaries with those registered by CTest. Missing
or duplicate discovery entries can still yield a green run. Verify that a
filtered run matches at least one real case. Expected skips within the
selected suite are zero; documented suite selection is distinct from
silently skipping a selected test. Do not start Catch2 case names with `-`,
because CTest passes names as arguments.

Why: a test runner that found nothing reports success.

Good:

```sh
listed=$(./build/debug/sample_catalog_tests --list-tests --reporter compact | wc -l)
registered=$(ctest --preset debug -N -R '^catalog' | grep -c 'Test #')
[ "$listed" -eq "$registered" ] && [ "$registered" -gt 0 ]
```

Bad:

```sh
ctest --preset debug -R 'catalgo'   # typo matches nothing, exits 0
```

*Status:* decided
*Check:* review.

### cpp:red-test-first — a bug fix starts with a failing regression test commit

For bug fixes, first create a failing regression test commit whose subject
starts `Red test:`, followed by the fix making that same test pass.

Why: the red commit proves the test detects the bug, so the fix is shown to
be what turned it green.

Good:

```text
a1 Red test: renaming to an existing name overwrites the item
a2 Reject a rename onto an existing item name
```

Bad:

```text
a1 Fix rename overwrite and add test
```

*Status:* decided
*Check:* review.

### cpp:no-narrowed-tests — a test is never narrowed to the behavior that happens to work

Never narrow a test to the subset of behavior that happens to work.

Why: a narrowed test turns a known failure into a passing gate.

Good: the test for unicode names keeps all its cases and fails until the
fix lands.

Bad: the failing unicode cases are deleted so that the test passes with
ASCII names only.

*Status:* decided
*Check:* review.

### cpp:mutation-probe — a mutation probe distinguishes a killed mutant from every false kill

When using a mutation probe, distinguish a killed mutant from a compile
failure, a no-op mutation, a filter matching no tests, or a mutation that
does not affect executable behavior. Restore the source, rebuild, and prove
the test passes again.

Why: only a mutant that builds, runs and is caught by a real case shows the
test protects that line.

Good: the probe flips `<` to `<=` in `fits()`, confirms the build succeeds
and the filter selects 3 cases, sees one fail, then restores the source and
sees all 3 pass.

Bad: the probe deletes a line, the build fails, and the run is reported as
"mutant killed".

*Status:* decided
*Check:* review.
