# Python style

Naming, formatting, imports, data, errors, files, child processes and
command-line entry points. No formatter or linter is chosen yet
([DECISIONS.md](../DECISIONS.md) items 1–2), so review checks every rule on
this page.

## Naming

### python:naming — snake_case for code, PascalCase for classes, UPPER_SNAKE for constants

| Kind | Convention | Example |
|---|---|---|
| Modules and files | `snake_case.py` | `tally.py`, `ledger_file.py` |
| Shipped scripts | `kebab-case.py` allowed (run, never imported) | `tidy-logs.py` |
| Functions, methods, variables | `snake_case`, never camelCase | `resolve`, `count_items` |
| Module-private helpers | Leading underscore | `_path`, `_load` |
| Classes and exceptions | `PascalCase` | `Ledger`, `MissingInput` |
| Module constants | `UPPER_SNAKE` | `EXPECTED`, `TOOL_VERSION` |
| Tests | `test_<module>.py`, `test_<behaviour>` methods | `test_rejects_symlink` |

Why: one convention per kind lets a reader tell a class, a constant and a
private helper apart at a glance.

Good:

```python
MAX_ROWS = 500

class Ledger:
    def count_items(self, shelf):
        return _tally(shelf)
```

Bad:

```python
maxRows = 500

class ledger:
    def countItems(self, shelf):
        return Tally(shelf)
```

*Status:* decided
*Check:* review (`python:naming`).

### python:exception-names — Name an exception for what went wrong

Name an exception class for the failure it reports (`Contradiction`,
`Incomplete`, `MissingInput`), not with a number or the module's name.

Why: the class name is the first thing a reader of a traceback sees; it
should say what broke.

Good:

```python
class MissingInput(ValueError):
    pass
```

Bad:

```python
class TallyError1(ValueError):
    pass
```

*Status:* decided
*Check:* review (`python:exception-names`).

## Formatting

### python:indent — Four spaces, no tabs, no trailing whitespace, final newline

Indent with four spaces. No tabs, no trailing whitespace, and a newline at
the end of every file.

Why: these are the defaults of every Python tool, and mixed whitespace makes
diffs noisy.

Good:

```python
def total(rows):
    return sum(row['count'] for row in rows)
```

Bad:

```python
def total(rows):
	return sum(row['count'] for row in rows)   
```

*Status:* decided
*Check:* review (`python:indent`).
*Detect:* search: `\t|[ \t]+$` in `**/*.py`, and files that do not end in one
newline.

### python:quotes — Single quotes for strings, triple double quotes for docstrings

Use single quotes for string literals and triple double quotes for
docstrings.

Why: one quoting style per role keeps code uniform without a formatter.

Good:

```python
def label(name):
    """The display label for a shelf."""
    return 'shelf ' + name
```

Bad:

```python
def label(name):
    '''The display label for a shelf.'''
    return "shelf " + name
```

*Status:* decided
*Check:* review (`python:quotes`).

### python:f-strings — Interpolate with f-strings

Use f-strings for string interpolation, not `%` or `.format`.

Why: an f-string keeps each value next to the place it appears.

Good:

```python
message = f'{path}: expected {expected} rows, found {found}'
```

Bad:

```python
message = '%s: expected %d rows, found %d' % (path, expected, found)
```

*Status:* decided
*Check:* review (`python:f-strings`).
*Detect:* search: `\.format\(|['"] % ` in `**/*.py`, then judgement: the
template is a literal at the call.

### python:match-surrounding-style — Match the surrounding file; write new modules in spaced style

Until a formatter and line limit are chosen, match the style of the file you
edit. Write new modules in the spaced style: spaces around `=` in
assignments, one statement per line, no `;`-joined statements and no
one-line compound statements.

Why: without a formatter, consistency within a file is what keeps it
readable, and the spaced style is the one a future formatter would produce.

Good:

```python
if not rows:
    return 0
total = sum(rows)
```

Bad:

```python
if not rows: return 0
total=sum(rows); count=len(rows)
```

*Status:* proposed
*Check:* review (`python:match-surrounding-style`).

## Imports

### python:imports-top — Imports at the top, grouped, one per line

Put imports at the top of the module: standard library, then third-party,
then first-party modules. One `import` per line.

Why: a reader sees every dependency of a module in one place, grouped by
where it comes from.

Good:

```python
import json
import os

import yaml

import tally
```

Bad:

```python
import tally, json
import yaml
import os
```

*Status:* decided
*Check:* review (`python:imports-top`).

### python:local-imports — Import inside a function only for an optional module, and handle its absence

Import inside a function only a module that is optional or depends on the
Python version, and handle the `ImportError` with a message.

Why: a function-local import hides a dependency; it is worth that only when
the dependency may be missing.

Good:

```python
def open_compressed(path):
    try:
        from compression import zstd
    except ImportError:
        die(f'{path}: compressed input needs Python 3.14 or later')
    return zstd.open(path)
```

Bad:

```python
def total(rows):
    import json
    return json.dumps(sum(rows))
```

*Status:* decided
*Check:* review (`python:local-imports`).

## Data

### python:plain-records — JSON records are plain dicts and lists, validated at the boundary

Pass plain `dict`, `list` and `str` for records that are written as JSON.
Validate their shape where they enter, with `isinstance` and explicit keys.

Why: the record is the JSON; checking it once at the boundary lets the rest
of the code trust it.

Good:

```python
def load_row(raw):
    if not isinstance(raw, dict) or set(raw) != {'sku', 'count'}:
        raise ValueError(f'row must have sku and count: {raw!r}')
    return raw
```

Bad:

```python
def load_row(raw):
    return raw  # callers discover a missing 'count' later
```

*Status:* decided
*Check:* review (`python:plain-records`).

### python:frozen-dataclass — An immutable value with identity is a frozen dataclass

Use `@dataclass(frozen=True)` for an immutable value with identity, and
derive its digest from `asdict`.

Why: a frozen value cannot change after its digest is taken.

Good:

```python
@dataclass(frozen=True)
class Selection:
    project: str
    revision: str

    def digest(self):
        return sha256(canonical(asdict(self))).hexdigest()
```

Bad:

```python
class Selection:
    def __init__(self, project, revision):
        self.project = project
        self.revision = revision  # can be reassigned after hashing
```

*Status:* decided
*Check:* review (`python:frozen-dataclass`).

### python:pydantic-at-boundary — Use pydantic only where a third-party API hands you its models

Use pydantic models only where a third-party API already produces or
expects them. Which model library new code uses is open
([DECISIONS.md](../DECISIONS.md) item 5).

Why: a model library is a dependency; it enters at the boundary that
requires it and nowhere else.

Good:

```python
# The vendor client returns pydantic models; convert once.
row = vendor_client.fetch(sku).model_dump()
```

Bad:

```python
class Row(pydantic.BaseModel):  # our own record, no API requires it
    sku: str
```

*Status:* decided
*Check:* review (`python:pydantic-at-boundary`).

### python:pathlib — Paths are pathlib.Path

Use `pathlib.Path` for paths, not `os.path` string functions.

Why: one path type, with methods, avoids joining and splitting strings by
hand.

Good:

```python
report = Path(output_root) / 'report.json'
```

Bad:

```python
report = os.path.join(output_root, 'report.json')
```

*Status:* decided
*Check:* review (`python:pathlib`).
*Detect:* search: `os\.path\.` in `**/*.py`.

### python:utc-time — Time is timezone-aware UTC

Use `datetime.now(timezone.utc)`; never a naive `now()` or `utcnow()`.

Why: a naive timestamp means different instants on different machines.

Good:

```python
started = datetime.now(timezone.utc).isoformat()
```

Bad:

```python
started = datetime.utcnow().isoformat()
```

*Status:* decided
*Check:* review (`python:utc-time`).
*Detect:* search:
`datetime\.now\(\)|datetime\.utcnow\(|datetime\.today\(|time\.localtime\(` in
`**/*.py`.

## Errors

### python:value-error — Contract violations raise ValueError or a subclass of it

Raise `ValueError`, or a module-local subclass of it, for input that breaks
a contract. A subclass needs one line.

Why: one base class lets a caller catch every refused input in one place.

Good:

```python
class Incomplete(ValueError): pass

if 'count' not in row:
    raise Incomplete(f'{sku}: count is missing')
```

Bad:

```python
class Incomplete(Exception): pass

if 'count' not in row:
    return None
```

*Status:* decided
*Check:* review (`python:value-error`).

### python:error-messages — Messages are lower case and name what is wrong and which input

Write the message in lower case: what is wrong and which input caused it.

Why: the message is often all a user sees; it must point at the input to
fix.

Good:

```python
raise ValueError(f'{label} must be an absolute path or ~/ path')
```

Bad:

```python
raise ValueError('Invalid path!')
```

*Status:* decided
*Check:* review (`python:error-messages`).

### python:chain-exceptions — Chain a translated exception with from

When you translate an exception, raise the new one `from` the original.

Why: the chained traceback keeps the cause.

Good:

```python
try:
    data = json.loads(text)
except json.JSONDecodeError as exc:
    raise ValueError(f'{path}: not JSON') from exc
```

Bad:

```python
except json.JSONDecodeError:
    raise ValueError(f'{path}: not JSON')
```

*Status:* decided
*Check:* review (`python:chain-exceptions`).

### python:specific-except — Catch the exceptions you expect, as a tuple

Catch the specific exceptions you expect, listed as a tuple.

Why: a broad catch also swallows the bugs you did not expect.

Good:

```python
except (OSError, yaml.YAMLError) as exc:
    raise ValueError(f'{path}: cannot read config') from exc
```

Bad:

```python
except Exception as exc:
    raise ValueError(f'{path}: cannot read config') from exc
```

*Status:* decided
*Check:* review (`python:specific-except`).
*Detect:* search: `^\s*except\s*:|except Exception\b` in `**/*.py`, then
judgement: the handler is not a top-level entry point's.

### python:base-exception-reraise — Catch BaseException only to record or clean up, then re-raise

Catch `BaseException` only to record a terminal state or clean up, and then
re-raise it.

Why: interrupts and exits must still end the program; the handler only
leaves a record of how it ended.

Good:

```python
try:
    run(job)
except BaseException:
    write_terminal_record(out, 'interrupted')
    raise
```

Bad:

```python
try:
    run(job)
except BaseException:
    write_terminal_record(out, 'interrupted')
```

*Status:* decided
*Check:* review (`python:base-exception-reraise`).
*Detect:* search: `except BaseException` in `**/*.py`, then judgement: the
block does not end in `raise`.

### python:no-blanket-false — Never turn any exception into a negative answer

Do not write `except Exception: return False` (or another negative value).
It turns any bug into an answer. Where one exists, review it. Whether to
forbid broad catches outright is [DECISIONS.md](../DECISIONS.md) item 8.

Why: a predicate that returns `False` on a crash hides the crash.

Good:

```python
def is_stale(path):
    return path.stat().st_mtime < cutoff
```

Bad:

```python
def is_stale(path):
    try:
        return path.stat().st_mtime < cutoff
    except Exception:
        return False
```

*Status:* decided
*Check:* review (`python:no-blanket-false`).

## Files and evidence

### python:exclusive-create — Create a record that must not be overwritten with O_EXCL, then fsync

Create a file that must not be overwritten with
`os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)`, then `flush`
and `os.fsync` it.

Why: `O_EXCL` fails if the record already exists, and `fsync` makes sure
it is on disk before anything relies on it.

Good:

```python
fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
with os.fdopen(fd, 'w') as out:
    out.write(text)
    out.flush()
    os.fsync(out.fileno())
```

Bad:

```python
path.write_text(text)  # silently replaces an existing record
```

*Status:* decided
*Check:* review (`python:exclusive-create`).

### python:atomic-replace — Replace a file by writing a sibling and os.replace

Replace a file atomically: write a sibling file, then `os.replace` it over
the target.

Why: a reader sees either the old file or the new one, never half of one.

Good:

```python
tmp = path.with_name(path.name + '.tmp')
tmp.write_text(text)
os.replace(tmp, path)
```

Bad:

```python
path.write_text(text)
```

*Status:* decided
*Check:* review (`python:atomic-replace`).

### python:canonical-json — Hashed JSON is canonical; human JSON is indented and sorted

Serialize JSON that is hashed or compared with
`json.dumps(value, sort_keys=True, separators=(',', ':'))`, and hash it
with `hashlib.sha256`. JSON for people uses `indent=2, sort_keys=True`.

Why: the same value must give the same bytes, and so the same digest, every
time.

Good:

```python
blob = json.dumps(record, sort_keys=True, separators=(',', ':')).encode()
digest = hashlib.sha256(blob).hexdigest()
```

Bad:

```python
digest = hashlib.md5(str(record).encode()).hexdigest()
```

*Status:* decided
*Check:* review (`python:canonical-json`).

### python:reject-symlinks — Reject symlinks and .. in paths that name evidence

Where a path names evidence, refuse symlinks and `..` components.

Why: a link or a parent step can make a recorded path point somewhere the
caller did not select.

Good:

```python
if path.is_symlink() or '..' in path.parts:
    raise ValueError(f'{path}: symlinks and .. are not allowed')
```

Bad:

```python
data = (root / name).read_bytes()  # follows links out of root
```

*Status:* decided
*Check:* review (`python:reject-symlinks`).

### python:output-root — Write only inside the output root the caller selected

Write only inside the output root the caller selected. Never write anything
that must persist into the working tree or a host temporary directory.

Why: output that lands in the working tree or `/tmp` is lost or committed by
accident.

Good:

```python
out = args.output_root / 'run-001'
out.mkdir(parents=True, exist_ok=False)
```

Bad:

```python
out = Path('results') / 'run-001'   # relative to wherever it was run
```

*Status:* decided
*Check:* review (`python:output-root`).

## Child processes

### python:subprocess-args — Run a child from an argument list, never through a shell

Pass the command as a list. Never use `shell=True`.

Why: a list cannot be reinterpreted by a shell, so a value with spaces or
metacharacters stays one argument.

Good:

```python
subprocess.run(['git', 'log', '-1', '--format=%H', ref], check=True)
```

Bad:

```python
subprocess.run(f'git log -1 --format=%H {ref}', shell=True)
```

*Status:* decided
*Check:* review (`python:subprocess-args`).
*Detect:* search: `shell=True|os\.system\(|os\.popen\(` in `**/*.py`.

### python:subprocess-check — Check the exit status

Pass `check=True`, or test `returncode` and raise with a message.

Why: an unchecked child failure lets the program carry on with missing
output.

Good:

```python
result = subprocess.run(argv)
if result.returncode != 0:
    raise ValueError(f'{argv[0]} exited {result.returncode}')
```

Bad:

```python
subprocess.run(argv)
```

*Status:* decided
*Check:* review (`python:subprocess-check`).
*Detect:* search: `subprocess\.run\(` calls with no `check=` argument in
`**/*.py`, then judgement: the return code is not inspected either.

### python:subprocess-capture — Capture text output you parse

Pass `capture_output=True, text=True` when you parse a child's output.

Why: you get `str`, not bytes, and the output does not leak to the
terminal.

Good:

```python
out = subprocess.run(argv, check=True, capture_output=True, text=True).stdout
```

Bad:

```python
out = subprocess.check_output(argv).decode()
```

*Status:* decided
*Check:* review (`python:subprocess-capture`).

### python:subprocess-timeout — Pass timeout= on every call

Pass `timeout=` on every `subprocess` call. Bound long steps with a
watchdog. Whether to require it everywhere or only for calls that may block
is [DECISIONS.md](../DECISIONS.md) item 13.

Why: a child that hangs holds the caller forever.

Good:

```python
subprocess.run(argv, check=True, timeout=60)
```

Bad:

```python
subprocess.run(argv, check=True)
```

*Status:* proposed
*Check:* review (`python:subprocess-timeout`).
*Detect:* search: `subprocess\.(run|call|check_call|check_output)\(` calls
with no `timeout=` argument in `**/*.py`.

## Command-line entry points

### python:argparse-main — Build the parser in main() with argparse

Build the parser inside `main()` with
`argparse.ArgumentParser(description=__doc__)`; use subparsers for several
commands.

Why: `--help` then shows the module's own summary, and parsing stays in the
entry point.

Good:

```python
def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    sub.add_parser('count')
    args = parser.parse_args(argv)
```

Bad:

```python
parser = argparse.ArgumentParser()   # module level, no description
args = parser.parse_args()
```

*Status:* decided
*Check:* review (`python:argparse-main`).
*Applies:* cli, test-harness

### python:cli-errors — Usage errors through parser.error, fatal errors through SystemExit

Report a usage error with `parser.error(...)`. Report a fatal error with
`raise SystemExit('message')` or a `die()` that prints to stderr.

Why: both print to stderr and exit non-zero without a traceback.

Good:

```python
if args.limit < 1:
    parser.error('--limit must be at least 1')
```

Bad:

```python
if args.limit < 1:
    print('bad limit')
    return
```

*Status:* decided
*Check:* review (`python:cli-errors`).
*Applies:* cli, test-harness

### python:main-guard — End with sys.exit(main()), and main returns an int

End the module with `if __name__ == '__main__': sys.exit(main())`, and
have `main()` return an `int`.

Why: the exit code is explicit, and the module can be imported and its
`main` called in tests.

Good:

```python
def main(argv=None) -> int:
    ...
    return 0

if __name__ == '__main__':
    sys.exit(main())
```

Bad:

```python
main()
```

*Status:* decided
*Check:* review (`python:main-guard`).
*Detect:* search: `__name__ == ['"]__main__['"]` in `**/*.py`, then
judgement: the guarded statement is not `sys.exit(main())`.

### python:cli-output — Results to stdout, diagnostics to stderr, every exit code documented

Print results to stdout, as JSON when a program reads them, and diagnostics
to stderr. Document every exit code in the module docstring.

Why: a caller can parse stdout and act on the exit code without guessing.

Good:

```python
"""...
Exit codes: 0 done, 2 usage error, 3 input refused.
"""
print(json.dumps(result, sort_keys=True))
print(f'skipped {n} rows', file=sys.stderr)
```

Bad:

```python
print('Result:', result)
print('skipped', n, 'rows')
```

*Status:* decided
*Check:* review (`python:cli-output`).
*Applies:* cli, test-harness

### python:config-from-flags-env — Configuration comes from flags and named environment variables

Read configuration from flags and from named environment variables with the
tool's prefix (`STOCKCOUNT_*`). Refuse to run when a required one is
missing.

Why: every input the program depends on is named, and a missing one stops
it before it does the wrong thing.

Good:

```python
root = os.environ.get('STOCKCOUNT_DATA_DIR')
if not root:
    raise SystemExit('STOCKCOUNT_DATA_DIR is required')
```

Bad:

```python
root = os.environ.get('DATA', os.getcwd())
```

*Status:* decided
*Check:* review (`python:config-from-flags-env`).

### python:no-logging — Tools print JSON and write evidence files; logging waits for a service

A tool prints JSON records and writes evidence files; it does not use
`logging` for its own output. Create a logger only when a third-party API
requires one. Adopt `logging` when a long-running service needs log levels
([DECISIONS.md](../DECISIONS.md) item 9).

Why: a tool's output is data for its caller; log levels add nothing until
something runs long enough to need filtering.

Good:

```python
print(json.dumps({'event': 'counted', 'rows': n}))
```

Bad:

```python
logging.basicConfig(level=logging.INFO)
logging.info('counted %d rows', n)
```

*Status:* proposed
*Check:* review (`python:no-logging`).
*Detect:* search: `^(import logging|from logging )` in `**/*.py`.
