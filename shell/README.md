# Shell conventions

How we write shell scripts: build gates, release scripts, eval checks and
other development tooling. Shell is glue; logic belongs in the repository's
main language.

### shell:glue-only — Shell is glue; a script that grows moves to the main language

When a script grows logic, data handling or more than about 150 lines,
write it in the repository's main language instead.

Why: shell has no types, weak data structures and error handling that is
easy to get wrong; past a page, a real language is cheaper to read and test.

Good:

```bash
#!/usr/bin/env bash
# Builds the release archive. The version logic lives in the main program.
set -euo pipefail
version="$(./zig-out/bin/tool version --short)"
tar -czf "dist/tool-${version}.tar.gz" -C zig-out bin
```

Bad:

```bash
#!/usr/bin/env bash
# 400 lines: parses JSON with sed, keeps state in parallel arrays,
# and computes the next version number with string slicing.
```

*Status:* proposed
*Check:* review.

## Choose the shell

### shell:choose-shell — Bash for our machines, POSIX sh where Bash may be missing

| Use | Shebang and first line | When |
|---|---|---|
| Bash | `#!/usr/bin/env bash` then `set -euo pipefail` | Development tooling run on our machines: gates, checks |
| POSIX sh | `#!/bin/sh` then `set -eu` | Scripts that run where Bash may be missing or old: inside eval containers, release builds on any platform |

Why: strict mode makes a failed command stop the script; Bash is not
everywhere a script may run.

Good:

```bash
#!/usr/bin/env bash
set -euo pipefail
```

Bad:

```bash
#!/bin/bash
# no strict mode: a failed command is ignored and the script goes on
```

*Status:* decided
*Check:* review.

### shell:posix-no-bashisms — A `#!/bin/sh` script uses no Bash features

Don't mix: a `#!/bin/sh` script uses no Bash features (`[[ ]]`, arrays,
`${BASH_SOURCE}`, `pipefail`).

Why: `/bin/sh` is often dash or BusyBox, where those features fail.

Good:

```sh
#!/bin/sh
set -eu
if [ -z "${1:-}" ]; then echo "usage: pack.sh <dir>" >&2; exit 2; fi
```

Bad:

```sh
#!/bin/sh
set -euo pipefail
if [[ -z "$1" ]]; then echo "usage" >&2; exit 2; fi
```

*Status:* decided
*Check:* review.
*Detect:* lint: `shellcheck --shell=sh` (the SC3000 series) on files whose
first line is `#!/bin/sh`.

## Layout

### shell:scripts-dir — Repository scripts live in `scripts/`, named `<verb>-<object>.sh`

Repository scripts live in `scripts/`, named `<verb>-<object>.sh`
(`check-test-discovery.sh`, `verify-vendor.sh`). Platform-specific ones go
in `scripts/<platform>/`.

Why: one place and one naming pattern make scripts easy to find and say
what each does.

Good:

```text
scripts/
├── check-test-discovery.sh
├── verify-vendor.sh
└── macos/
    └── sign-binary.sh
```

Bad:

```text
tools/run.sh
build/helper2.sh
check_stuff.sh
```

*Status:* decided
*Check:* review.
*Detect:* search: tracked `*.sh` files outside `scripts/` and outside a test
or eval case's directory; names in `scripts/` not matching
`^[a-z]+(-[a-z0-9]+)+\.sh$`.

### shell:make-targets — Make targets call the scripts

Make targets call the scripts; people and agents use the target.

Why: the target is the one stable entry point, with the right arguments.

Good:

```make
test-all: test
	scripts/check-test-discovery.sh $(PRESET)
```

Bad: a guide that tells people to run
`scripts/check-test-discovery.sh debug` by hand, with no target that does.

*Status:* decided
*Check:* review.

### shell:case-scripts — A script that belongs to one test or eval case lives with it

Scripts that belong to one test or eval case live with it
(`cases/<case>/tests/test.sh`).

Why: the case then carries everything it needs, and moving or deleting it
takes its script along.

Good:

```text
cases/empty-input/
├── input/
└── tests/test.sh
```

Bad:

```text
cases/empty-input/input/
scripts/test-empty-input.sh
```

*Status:* decided
*Check:* review.

## Header

### shell:header — Every script opens with what it does, why, and its usage

Every script starts with a comment saying what it checks or does, why it
exists if that isn't obvious, and its usage.

Why: the reader learns the script's job and how to call it without reading
its body.

Good:

```bash
#!/usr/bin/env bash
# Verifies that CTest registered exactly the Catch2 cases compiled into the
# test binaries, and that there is at least one. A missing or duplicate
# discovery entry can otherwise still produce a green run.
#
# Usage: scripts/check-test-discovery.sh <preset>
set -euo pipefail
```

Bad:

```bash
#!/usr/bin/env bash
set -euo pipefail
ctest --preset "$1" -N | grep -c 'Test #'
```

*Status:* decided
*Check:* review.
*Detect:* search: `**/*.sh` files whose first line after the shebang is not a
comment.

## Rules

### shell:root-from-script — Find the repository root from the script

Find the repository root from the script, never from the caller's
directory: `root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"` in
Bash, `ROOT=$(CDPATH= cd -- "$(dirname "$0")/.." && pwd)` in sh.

Why: the script then works from any directory it is called from.

Good:

```bash
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
"${root}/build/tool" --check
```

Bad:

```bash
./build/tool --check   # works only when run from the root
```

*Status:* decided
*Check:* review.
*Detect:* search: `cd \.\.|\$\(pwd\)|\$PWD` in `scripts/*.sh`, then judgement:
the path is taken from where the caller stands.

### shell:usage-on-missing-arg — Required arguments fail with usage

A missing required argument stops the script with its usage line:
`preset="${1:?usage: check-test-discovery.sh <preset>}"`.

Why: the caller learns what to pass instead of seeing a later, unrelated
failure.

Good:

```bash
preset="${1:?usage: check-test-discovery.sh <preset>}"
```

Bad:

```bash
preset="$1"   # under set -u: "unbound variable", with no usage
```

*Status:* decided
*Check:* review.
*Detect:* search: `**/*.sh` files that read `$1` and have no `usage` text,
then judgement: the argument is required.

### shell:quote-expansions — Quote every expansion; Bash uses `${braces}`

Quote every expansion: `"${build}/${preset}"`. Bash scripts use
`${braces}` for variables.

Why: an unquoted expansion splits on spaces and expands globs.

Good:

```bash
rm -rf "${build}/${preset}"
```

Bad:

```bash
rm -rf $build/$preset   # an empty $preset removes all of $build
```

*Status:* decided
*Check:* review.
*Detect:* lint: ShellCheck SC2086 and SC2046.

### shell:lower-case-locals — Locals are `lower_case` in Bash

Locals are `lower_case` in Bash. POSIX sh scripts may use `UPPER_CASE` for
script-wide values.

Why: lower-case names can't clash with environment variables such as
`PATH` or `HOME`.

Good:

```bash
build_dir="${root}/build"
```

Bad:

```bash
PATH="${root}/build"   # meant a local; replaced the search path
```

*Status:* decided
*Check:* review.

### shell:errors-to-stderr — Errors go to stderr, prefixed with the script's subject, and exit non-zero

Errors go to stderr, prefixed with the script's subject, and exit
non-zero: `echo "discovery: no test cases compiled" >&2; exit 1`.

Why: the caller's output stays clean, and the prefix says which check
failed.

Good:

```bash
echo "discovery: no test cases compiled" >&2
exit 1
```

Bad:

```bash
echo "Error!"
exit 0
```

*Status:* decided
*Check:* review.
*Detect:* search: `echo .*(error|fail|cannot|missing)` lines without `>&2` in
`**/*.sh`, ignoring case.

### shell:trap-cleanup — Clean up with a trap

Clean up temporary files and directories with a trap:
`STAGE=$(mktemp -d); trap 'rm -rf "$STAGE"' EXIT`.

Why: the trap runs on every exit, including a failure under `set -e`.

Good:

```bash
stage="$(mktemp -d)"
trap 'rm -rf "${stage}"' EXIT
```

Bad:

```bash
stage="$(mktemp -d)"
make_archive "${stage}"   # a failure here leaves the directory behind
rm -rf "${stage}"
```

*Status:* decided
*Check:* review.
*Detect:* search: `**/*.sh` files that call `mktemp` and have no `trap ` line.

### shell:fail-closed — Fail closed, and prove the work ran

A check that cannot tell whether it passed fails. A gate proves the work
ran: count what was checked and fail on zero.

Why: a gate that passes when it checked nothing gives a green result for
broken work.

Good:

```bash
count="$(find tests -name '*_test.sh' | wc -l)"
[ "${count}" -gt 0 ] || { echo "tests: no tests found" >&2; exit 1; }
```

Bad:

```bash
for t in tests/*_test.sh; do "$t" || exit 1; done   # zero tests: passes
```

*Status:* decided
*Check:* review.

### shell:touch-only-asked — Never touch what you weren't asked to touch

No `git add -A`, no writes outside the repository or a temp directory, no
changes to user configuration.

Why: a script that changes more than its job does damage its caller can't
see or undo.

Good:

```bash
git add "${root}/docs/generated.md"
```

Bad:

```bash
git add -A
git config --global core.autocrlf false
```

*Status:* decided
*Check:* review.

## Configurations

No linter is in use.

### shell:shellcheck — Run ShellCheck on every script

Run ShellCheck on every `*.sh` in each repository's lint target.

Why: ShellCheck catches unquoted expansions, Bash features in sh scripts
and other errors review misses.

Good:

```make
lint:
	git ls-files '*.sh' | xargs shellcheck
```

Bad: no lint target runs on shell scripts.

*Status:* proposed
*Check:* review.
*Detect:* lint: `shellcheck` on every tracked `*.sh` and every file whose
first line names `sh` or `bash`.
