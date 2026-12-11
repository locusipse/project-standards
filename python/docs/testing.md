# Testing

Use the standard library's `unittest`. Planar has 142 test files and no
pytest anywhere. Tests run without a model, credentials or network unless a
test is an explicitly enabled control.

## Where tests live

- Put unit tests beside the module as `test_<module>.py`
  (`adapters/eval_context.py` → `adapters/test_eval_context.py`).
- Put shared fakes in a plain module beside them (`adapters/handoff_fakes.py`,
  `experiments/fake_environment.py`) and test data in `fixtures/`.
- Put scenario tests for a case in the case directory
  (`cases/clean-work-review/test_verify_a.py`).
- Put controls that need Docker, a host CLI or a live image in
  `cases/<case>/controls/`, guarded by an opt-in variable:
  ```python
  ENABLED = os.environ.get('PLANAR_T045_NOAUTH_CONTROL') == '1'

  @unittest.skipUnless(ENABLED, 'explicit no-auth control')
  ```
  The ordinary test target does not run them; their module docstring gives
  the exact command.
- In a Harbor case, `tests/` is the verifier bundle copied into the
  container, not a test directory. Keep each copy byte-identical to its
  source and prove it with a test (`test_packaging.py`):
  ```python
  self.assertEqual((CASE/name).read_bytes(), (CASE/'tests'/name).read_bytes())
  ```

## Writing tests

- Name the `TestCase` class for the behaviour or unit (`Selection`,
  `Packaging`) and each method `test_<what is proved>`
  (`test_symlink_mismatch_and_layout`). Planar is mixed on a `Test` suffix
  (71 of 208 classes): [DECISIONS.md](../DECISIONS.md) item 7.
- Create every file under `tempfile.TemporaryDirectory()`, registered with
  `self.addCleanup(self.temp.cleanup)` [207 temp directories; `addCleanup` in
  54 files, `tearDown` in 3]. Use names with spaces in fixture paths
  (`'repository with spaces'`) to catch quoting bugs.
- Isolate the environment with
  `patch.dict(os.environ, self.env, clear=True)`; never depend on the
  developer's `HOME` or settings.
- Assert refusals with the message:
  `with self.assertRaisesRegex(ValueError, 'PROJECT_DIR'):` [379 uses].
- Use `self.subTest(name=...)` for table-driven checks [67 files].
- Use `unittest.IsolatedAsyncioTestCase` for async code (12 classes).
- Assert observable post-state, not only success: after a refused call,
  check nothing was written
  (`self.assertFalse((self.project/'scratch').exists())`).
- Run a script that must not be imported (a shipped helper) in a subprocess
  with `sys.executable -B`, under a short timeout.

## The gate

The runner in planar's evaluation workspace (tag `planar-plugin-v0.1.0`) was
`evals/planar/adapters/eval_test_suite.py`, called once per directory by
`make evals-test`. It is the model for a meaningful gate (see
[shapes](../../shapes/README.md#rules-for-every-shape)):

- Discover explicitly: `unittest.defaultTestLoader.discover(directory,
  pattern='test_*.py')` for a named directory; no implicit global discovery.
- Create a disposable home and project, and clear inherited
  `PLANAR_EVALS_*` variables, before any test runs.
- Print how many tests were selected.
- Fail when the count of a separately selected group differs from the
  expected inventory (`EXPECTED = {'adapters': 25, ...}`).
- Fail on any skip in the portable suite, and count a skip as a failure in
  the evidence suite (`NoSkips.addSkip`). Call `self.skipTest(...)` only
  when an external input is missing, with a reason naming it.
  **Observed:** two portable tests skip when a host tool is absent
  (`test_portable_native_path.py`: Docker and Codex;
  `test_launch_claude.py`: the locked Harbor executable), so the portable
  gate in effect requires those tools ([DECISIONS.md](../DECISIONS.md)
  item 10).
- Exit non-zero on any failure.

**Proposed:** a new project copies this runner's behaviour (explicit
directories, printed counts, failure on skips), not its planar-specific
evidence lists.

## Evidence and live runs

- Keep tests that read retained historical evidence in a separate,
  explicitly selected suite (`make evals-evidence-test`), read-only, failing
  when an input is missing.
- A live run is never part of the test gate; it needs a reviewed gate file
  and explicit authorization (`make evals-run`, planar `AGENTS.md`).
