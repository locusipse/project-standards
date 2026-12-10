# Shell conventions

How we write shell scripts: build gates, release scripts, eval checks and
the organization's tooling. Shell is glue. When a script grows logic, data handling
or more than about 150 lines, write it in the repository's main language
instead.

## Choose the shell

| Use | Shebang and first line | When |
|---|---|---|
| Bash | `#!/usr/bin/env bash` then `set -euo pipefail` | Development tooling run on our machines: gates, checks, the organization's tooling |
| POSIX sh | `#!/bin/sh` then `set -eu` | Scripts that run where Bash may be missing or old: inside eval containers, release builds on any platform |

Don't mix: a `#!/bin/sh` script uses no Bash features (`[[ ]]`, arrays,
`${BASH_SOURCE}`, `pipefail`).

## Layout

- Repository scripts live in `scripts/`, named `<verb>-<object>.sh`
  (`check-test-discovery.sh`, `verify-vendor.sh`). Platform-specific ones go
  in `scripts/<platform>/`.
- Make targets call them (`make test-all` runs
  `scripts/check-test-discovery.sh`); people and agents use the target.
- Scripts that belong to one test or eval case live with it
  (`cases/<case>/tests/test.sh`).

## Header

Every script starts with a comment saying what it checks or does, why it
exists if that isn't obvious, and its usage:

```bash
#!/usr/bin/env bash
# Verifies that CTest registered exactly the Catch2 cases compiled into the
# test binaries, and that there is at least one. A missing or duplicate
# discovery entry can otherwise still produce a green run.
#
# Usage: scripts/check-test-discovery.sh <preset>
set -euo pipefail
```

## Rules

- **Find the repository root from the script**, never from the caller's
  directory: `root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"` in
  Bash, `ROOT=$(CDPATH= cd -- "$(dirname "$0")/.." && pwd)` in sh.
- **Required arguments fail with usage**:
  `preset="${1:?usage: check-test-discovery.sh <preset>}"`.
- **Quote every expansion**: `"${build}/${preset}"`. Bash scripts use
  `${braces}` for variables.
- **Locals are `lower_case`** in Bash; POSIX sh scripts may use
  `UPPER_CASE` for script-wide values, as one component repository's
  `release.sh` does.
- **Errors go to stderr, prefixed with the script's subject**, and exit
  non-zero: `echo "discovery: no test cases compiled" >&2; exit 1`.
- **Clean up with a trap**: `STAGE=$(mktemp -d); trap 'rm -rf "$STAGE"' EXIT`.
- **Fail closed.** A check that cannot tell whether it passed fails. A gate
  proves the work ran: count what was checked and fail on zero.
- **Never touch what you weren't asked to touch**: no `git add -A`, no writes
  outside the repository or a temp directory, no changes to user
  configuration.

## Configurations

No linter is in use. **Proposed:** run ShellCheck on every `*.sh` in each
repository's lint target.

## Sources

Written on 2026-12-06 from the 41 first-party scripts in planar (30), three
private component repositories (10) and the organization's tooling (1).
Every Bash script there uses `#!/usr/bin/env bash` and `set -euo pipefail`.
Every sh script uses `#!/bin/sh` and `set -eu`. The root-finding, usage,
stderr and fail-closed rules come from a test-discovery check and a release
script in two private component repositories, and planar's eval
`tests/test.sh` ("Fail
closed: neither an infrastructure error nor a behavioral failure passes").
The 150-line threshold and ShellCheck are **proposed**.
