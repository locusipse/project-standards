# Testing

Where Python tests live, how they are written, and the gate that runs them.
Tests use the standard library's `unittest`.

## Where tests live

### python:unittest — Tests are unittest cases that need no model, credentials or network

Write tests with the standard library's `unittest`. A test runs without a
model, credentials or network, unless it is an explicitly enabled control
(`python:opt-in-controls`). Whether to move to pytest is
[DECISIONS.md](../DECISIONS.md) item 12.

Why: the gate must run on any machine, offline, and give the same answer.

Good:

```python
class Tally(unittest.TestCase):
    def test_sums_counts(self):
        self.assertEqual(tally([{'count': 2}, {'count': 3}]), 5)
```

Bad:

```python
def test_sums_counts():
    rows = requests.get(API + '/rows').json()
    assert tally(rows) > 0
```

*Status:* decided
*Check:* review (`python:unittest`).
*Detect:* search: `^(import pytest|from pytest )` in `**/*.py`.

### python:test-beside-module — Unit tests sit beside the module as `test_<module>.py`

Put a module's unit tests beside it as `test_<module>.py`.

Why: the test is found next to the code it covers, and moves with it.

Good:

```text
counting/tally.py
counting/test_tally.py
```

Bad:

```text
counting/tally.py
tests/unit/counting/tally_tests.py
```

*Status:* decided
*Check:* review (`python:test-beside-module`).

### python:shared-fakes — Shared fakes in a plain module, test data in fixtures/

Put fakes shared by several tests in a plain module beside them, and test
data in a `fixtures/` directory.

Why: the fake is written once and imported, and the data is a file a reader
can open.

Good:

```text
storage/fake_store.py
storage/test_ledger_file.py
storage/fixtures/two-rows.json
```

Bad: each test module defines its own copy of `FakeStore`, and fixture JSON
is inlined as long strings.

*Status:* decided
*Check:* review (`python:shared-fakes`).

### python:scenario-tests-in-scenario — Scenario tests live in the scenario's directory

Put the tests of a scenario in that scenario's directory, beside its data
and verifiers.

Why: a scenario is copied, frozen or deleted as one directory.

Good:

```text
scenarios/empty-shelf/test_verify.py
```

Bad:

```text
tests/test_empty_shelf_verify.py
```

*Status:* decided
*Check:* review (`python:scenario-tests-in-scenario`).

### python:opt-in-controls — Tests needing Docker, a host CLI or a live image are opt-in controls

Put tests that need Docker, a host CLI or a live image in the scenario's
`controls/` directory, guarded by an opt-in environment variable. The
ordinary test target does not run them; their module docstring gives the
exact command.

Why: the ordinary gate stays model-free and portable, and the controls run
only when someone means to run them.

Good:

```python
ENABLED = os.environ.get('STOCKCOUNT_DOCKER_CONTROL') == '1'

@unittest.skipUnless(ENABLED, 'explicit Docker control')
class DockerRun(unittest.TestCase):
    ...
```

Bad:

```python
class DockerRun(unittest.TestCase):   # in the unit tests, needs dockerd
    def test_runs(self):
        subprocess.run(['docker', 'run', IMAGE], check=True)
```

*Status:* decided
*Check:* review (`python:opt-in-controls`).

### python:copied-bundles-identical — Files copied into a container are byte-identical to their source, checked by a test

A scenario's `tests/` directory that is copied into a container is a
verifier bundle, not a test directory. Keep each copied file byte-identical
to its source and prove it with a test.

Why: a copy that drifts from its source verifies something other than what
was reviewed.

Good:

```python
def test_bundle_matches_source(self):
    for name in BUNDLED:
        self.assertEqual((CASE / name).read_bytes(), (CASE / 'tests' / name).read_bytes())
```

Bad: `tests/verify.py` was edited in place, and nothing compares it with
`verify.py`.

*Status:* decided
*Check:* review (`python:copied-bundles-identical`).

## Writing tests

### python:test-names — Classes name the behaviour, methods name what is proved

Name a `TestCase` class for the behaviour or unit it covers, and each method
`test_<what is proved>`. Whether classes take a `Test` suffix is
[DECISIONS.md](../DECISIONS.md) item 7.

Why: a failing test's name then says what no longer holds.

Good:

```python
class Packaging(unittest.TestCase):
    def test_symlink_mismatch_is_refused(self):
```

Bad:

```python
class MyTests(unittest.TestCase):
    def test_1(self):
```

*Status:* decided
*Check:* review (`python:test-names`).

### python:temp-dirs — Files go under a TemporaryDirectory cleaned with addCleanup; paths have spaces

Create every file under `tempfile.TemporaryDirectory()`, registered with
`self.addCleanup(self.temp.cleanup)`. Use names with spaces in fixture paths
to catch quoting bugs.

Why: the test leaves nothing behind even when it fails, and a path with a
space exposes unquoted shell use.

Good:

```python
def setUp(self):
    self.temp = tempfile.TemporaryDirectory()
    self.addCleanup(self.temp.cleanup)
    self.root = Path(self.temp.name) / 'repository with spaces'
```

Bad:

```python
def setUp(self):
    self.root = Path('/tmp/testrepo')
```

*Status:* decided
*Check:* review (`python:temp-dirs`).
*Detect:* search: `tempfile\.mk(dtemp|stemp)\(|['"]/tmp/` in `**/test_*.py`.

### python:isolate-env — Tests clear and set the environment they run in

Isolate the environment with `patch.dict(os.environ, self.env, clear=True)`.
Never depend on the developer's `HOME` or settings.

Why: a test that reads the developer's settings passes on one machine and
fails on the next.

Good:

```python
with patch.dict(os.environ, {'HOME': str(self.home)}, clear=True):
    main(['count'])
```

Bad:

```python
main(['count'])  # reads ~/.config/stockcount of whoever runs it
```

*Status:* decided
*Check:* review (`python:isolate-env`).
*Detect:* search: `os\.environ\[[^]]+\]\s*=|os\.putenv\(` in `**/test_*.py`.

### python:assert-refusals — Assert a refusal with its message

Assert a refusal by its exception and message, with `assertRaisesRegex`.

Why: the message says which check refused; asserting only the type passes
when the wrong check fires.

Good:

```python
with self.assertRaisesRegex(ValueError, 'PROJECT_DIR'):
    select(env={})
```

Bad:

```python
with self.assertRaises(Exception):
    select(env={})
```

*Status:* decided
*Check:* review (`python:assert-refusals`).

### python:subtests — Table-driven checks use subTest

Use `self.subTest(name=...)` for table-driven checks.

Why: every row is reported, and one failure does not hide the rest.

Good:

```python
for name, raw in CASES.items():
    with self.subTest(name=name):
        self.assertRaises(ValueError, load_row, raw)
```

Bad:

```python
for raw in CASES.values():
    self.assertRaises(ValueError, load_row, raw)
```

*Status:* decided
*Check:* review (`python:subtests`).

### python:async-tests — Async code is tested with IsolatedAsyncioTestCase

Use `unittest.IsolatedAsyncioTestCase` for async code.

Why: each test gets its own event loop, and no test drives the loop by hand.

Good:

```python
class Fetch(unittest.IsolatedAsyncioTestCase):
    async def test_retries(self):
        self.assertEqual(await fetch(fake), 'ok')
```

Bad:

```python
class Fetch(unittest.TestCase):
    def test_retries(self):
        self.assertEqual(asyncio.get_event_loop().run_until_complete(fetch(fake)), 'ok')
```

*Status:* decided
*Check:* review (`python:async-tests`).

### python:assert-post-state — Assert the state after the call, not only success

Assert the observable state after a call, not only that it succeeded. After
a refused call, check that nothing was written.

Why: a refusal that still wrote half its output is a bug the return value
does not show.

Good:

```python
with self.assertRaises(ValueError):
    record(self.project, bad_input)
self.assertFalse((self.project / 'scratch').exists())
```

Bad:

```python
with self.assertRaises(ValueError):
    record(self.project, bad_input)
```

*Status:* decided
*Check:* review (`python:assert-post-state`).

### python:subprocess-for-shipped-scripts — A shipped script is tested in a subprocess, never imported

Test a script that must not be imported (a shipped helper) by running it in
a subprocess with `sys.executable -B`, under a short timeout. Its tests live
in the project beside it, never in the shipped tree.

Why: importing it would test something other than what users run, and would
write bytecode into the shipped tree.

Good:

```python
subprocess.run([sys.executable, '-B', str(SCRIPT), 'prune', str(self.dir)],
               check=True, timeout=30, capture_output=True, text=True)
```

Bad:

```python
sys.path.insert(0, str(SCRIPT.parent))
import tidy_logs
```

*Status:* decided
*Check:* review (`python:subprocess-for-shipped-scripts`).

## The gate

### python:test-gate — The runner selects explicitly, counts, refuses skips and exits non-zero

A project's test runner, called once per test directory by the test target,
is a meaningful gate (see [shapes](../../shapes/README.md)):

- It discovers explicitly:
  `unittest.defaultTestLoader.discover(directory, pattern='test_*.py')` for
  a named directory; no implicit global discovery.
- It creates a disposable home and project, and clears inherited variables
  with the tool's prefix, before any test runs.
- It prints how many tests were selected.
- It fails when the count of a separately selected group differs from the
  expected inventory.
- It fails on any skip in the portable suite, and counts a skip as a failure
  in the evidence suite. A test calls `self.skipTest(...)` only when an
  external input is missing, with a reason naming it. (Portable tests that
  need a host tool are [DECISIONS.md](../DECISIONS.md) item 10.)
- It exits non-zero on any failure.

A new project copies this behaviour, not any one project's evidence lists.

Why: a gate that does not count can pass with nothing run, and a skip
counted as a pass hides a test that never ran.

Good:

```python
EXPECTED = {'counting': 12, 'storage': 7}
suite = unittest.defaultTestLoader.discover(directory, pattern='test_*.py')
print(f'{directory.name}: {suite.countTestCases()} tests selected')
if suite.countTestCases() != EXPECTED[directory.name]:
    sys.exit(f'expected {EXPECTED[directory.name]} tests')
result = NoSkipsRunner().run(suite)
sys.exit(0 if result.wasSuccessful() and not result.skipped else 1)
```

Bad:

```sh
python -m unittest discover   # any count, skips pass
```

*Status:* proposed
*Check:* review (`python:test-gate`).

### python:evidence-suite — Tests over retained evidence are a separate, read-only suite

Keep tests that read retained historical evidence in a separate suite that
is selected explicitly, reads only, and fails when an input is missing.

Why: evidence may be absent on a fresh machine; mixing it into the portable
gate makes that gate depend on it.

Good:

```sh
make evidence-test STOCKCOUNT_EVIDENCE_DIR=~/runs/stockcount
```

Bad: `make test` silently skips the evidence tests when the directory is
not there.

*Status:* decided
*Check:* review (`python:evidence-suite`).

### python:live-runs-not-in-gate — A live run is never part of the test gate

A live run, one that calls models or real services, is never part of the
test gate. It needs a reviewed gate file and explicit authorization.

Why: a live run costs money, changes the world and cannot be repeated
exactly; a gate must be none of those.

Good: `make test` runs only model-free tests; `make run` refuses without an
approved gate file and an explicit flag.

Bad: `make test` ends by launching a live run against a hosted model.

*Status:* decided
*Check:* review (`python:live-runs-not-in-gate`).
