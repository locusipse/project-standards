# Docstrings, type hints and comments

Document what a caller relies on and why the code is the way it is. In
Python the contract lives in docstrings. No tool checks them yet, so review
enforces this page.

## Module docstrings

### python:module-docstring — Every non-test module begins with a docstring

Begin every non-test module with a docstring. One line is enough for an
internal module: say what it does, and what it refuses or never does.

Why: the docstring is the first thing a reader opens a module to find.

Good:

```python
"""Shelf inventory for the nightly count; never writes outside the output root."""
```

Bad:

```python
import json
# (no docstring)
```

*Status:* decided
*Check:* review (`python:module-docstring`).
*Detect:* search: `**/*.py` files, other than tests, whose first statement is
not a string literal.

### python:docstring-cites-spec — A module names the spec section or task it implements

Name the spec section or task the module implements by a path or link its
reader can open
([`docs:resolvable-references`](../../general/documentation.md#docsresolvable-references--comments-user-visible-strings-test-names-and-docs-cite-only-what-their-reader-can-open)).
Where the spec is not in the repository or in a place at least as visible,
say in words what the module does for it instead of citing an identifier.

Why: the link ties the code to the requirement it serves, so either can be
found from the other; an identifier the reader cannot open ties it to
nothing.

Good:

```python
"""Selection of the input project and its evidence (docs/spec.md#selection)."""
```

Bad:

```python
"""Selection logic (TS-4.2)."""
```

*Status:* decided
*Check:* review (`python:docstring-cites-spec`).

### python:script-manual — A script run by people or agents carries its manual in its docstring

A script run by people or agents carries its whole manual in its module
docstring, in this order:

1. a one-line summary;
2. the spec sections it implements;
3. its constraints (standard library only, what it reads and writes);
4. a usage synopsis for each command;
5. what each command does, its defaults and limits;
6. every exit code.

Pass `description=__doc__` to `argparse` so `--help` shows the summary.

Why: the script is often copied or run alone; its manual must travel with
it.

Good:

```python
"""Remove log files older than a limit (TS-7.1).

Standard library only. Reads and deletes files under DIR only.

usage: tidy-logs.py prune DIR [--days N]

prune  delete *.log under DIR older than N days (default 14, max 365).

Exit codes: 0 done, 2 bad command line, 3 DIR missing.
"""
```

Bad:

```python
"""Log tool."""
```

*Status:* decided
*Check:* review (`python:script-manual`).

### python:test-module-docstring — A test module's docstring says what it proves and how it is isolated

A test module's docstring, when present, states what the tests prove and
how they stay isolated.

Why: a reader must know what a passing run guarantees and what it cannot
touch.

Good:

```python
"""Prove tidy-logs deletes only old files; runs it in a subprocess with -B,
never imports it, and skips no test."""
```

Bad:

```python
"""Tests."""
```

*Status:* decided
*Check:* review (`python:test-module-docstring`).

### python:test-module-docstring-required — Every test module has a docstring

Every test module has a docstring (see `python:test-module-docstring` for
what it says; [DECISIONS.md](../DECISIONS.md) item 7).

Why: the same reason as for any module: a reader opens it to learn what it
covers.

Good:

```python
"""Prove the tally refuses negative counts."""
import unittest
```

Bad:

```python
import unittest
```

*Status:* proposed
*Check:* review (`python:test-module-docstring-required`).

## Function and class docstrings

### python:function-docstring — Document a contract that the name does not make obvious

Write a docstring for a function or class whose contract is not obvious from
its name: what it accepts, what it returns, what it refuses and with which
exception.

Why: the caller needs the refusals as much as the result.

Good:

```python
def row_for(sku, ledger):
    """The ledger row for sku; raises MissingInput when there is none."""
```

Bad:

```python
def row_for(sku, ledger):
    # may return None or raise, depending
```

*Status:* decided
*Check:* review (`python:function-docstring`).

### python:docstring-one-sentence — A docstring is one sentence stating the result

Write the docstring as one sentence that states the result.

Why: a result sentence says what the caller gets, not how the body works.

Good:

```python
"""The row of the verifier directory, which must equal the launcher's row."""
```

Bad:

```python
"""This function loops over the rows and then checks them and returns one."""
```

*Status:* decided
*Check:* review (`python:docstring-one-sentence`).

### python:public-docstrings — Every public function of a library module has a docstring

Every public function (no leading underscore) of a library module gets a
docstring.

Why: a library's public functions are its interface; each needs a stated
contract.

Good:

```python
def tally(rows):
    """The total count of rows, refusing a negative count."""
```

Bad:

```python
def tally(rows):
    return sum(r['count'] for r in rows)
```

*Status:* proposed
*Check:* review (`python:public-docstrings`).

## Type hints

### python:public-annotations — Annotate public functions of library modules and every dataclass field

Annotate the parameters and return type of every public function of a
library module, and always annotate dataclass fields. Until a type checker
runs in the gate ([DECISIONS.md](../DECISIONS.md) item 3), hints are
documentation: do not claim they are verified.

Why: hints state the interface; claiming checks that do not run misleads.

Good:

```python
def inventory(root: Path) -> dict[str, int]:
    ...
```

Bad:

```python
def inventory(root):
    ...
```

*Status:* proposed
*Check:* review (`python:public-annotations`).

### python:modern-annotations — Use built-in generics and X | None

On Python 3.12+ use built-in generics and `X | None`. New code needs
`from __future__ import annotations` only for a forward reference.

Why: the modern forms need no imports and read the same as the runtime
types.

Good:

```python
def find(rows: list[dict], sku: str) -> dict | None:
    ...
```

Bad:

```python
from typing import Dict, List, Optional

def find(rows: List[Dict], sku: str) -> Optional[Dict]:
    ...
```

*Status:* decided
*Check:* review (`python:modern-annotations`).
*Detect:* search: `\b(List|Dict|Tuple|Set|FrozenSet|Optional|Union)\[` in
`**/*.py`.

## Comments

A comment, a docstring or a test name cites a decision, spec section or task
only where its reader can open it
([`docs:resolvable-references`](../../general/documentation.md#docsresolvable-references--comments-user-visible-strings-test-names-and-docs-cite-only-what-their-reader-can-open)).

### python:why-comments — A comment explains why, in one line above the statement

Explain why, in one line above the statement it is about.

Why: the code already says what it does; the reason is what a reader lacks.

Good:

```python
# Keep fixture paths canonical even when TMPDIR names a symlink.
tempfile.tempdir = str(Path(tempfile.gettempdir()).resolve())
```

Bad:

```python
tempfile.tempdir = str(Path(tempfile.gettempdir()).resolve())  # set tempdir
```

*Status:* decided
*Check:* review (`python:why-comments`).

### python:noqa-with-code — noqa names its code and marks an intentional line

Use `# noqa: <code>` only with the code, and only where the line is
intentional.

Why: a bare `noqa` silences every finding on the line, including new ones.

Good:

```python
sys.path.insert(0, str(HERE))
import tally  # noqa: E402
```

Bad:

```python
import tally  # noqa
```

*Status:* decided
*Check:* review (`python:noqa-with-code`).
*Detect:* search: `rg --pcre2 "# noqa(?!: ?[A-Z]+[0-9]+)"` in `**/*.py`.

### python:no-dead-comments — No commented-out code, banners or restating comments

No commented-out code, no banner comments, and no comments that restate the
code.

Why: they add lines to read and carry no information git does not already
hold.

Good:

```python
total = sum(counts)
```

Bad:

```python
#################### TOTALS ####################
# total = sum(c for c in counts if c)
total = sum(counts)  # sum the counts
```

*Status:* decided
*Check:* review (`python:no-dead-comments`).

## Documents beside the code

### python:docs-beside-code — Commands in the README, design in docs/, both updated with the code

Keep a project's commands, inputs and outputs in its `README.md` and its
design in `docs/`. Update them in the same change as a command, flag, output
or exit code. See [general/documentation.md](../../general/documentation.md).

Why: a document that lags one change behind teaches the wrong command.

Good: a change that adds `--days` to `tidy-logs.py prune` also adds it to
the usage line in the README.

Bad: the flag ships, and the README is updated in a later pull request.

*Status:* decided
*Check:* review (`python:docs-beside-code`).
