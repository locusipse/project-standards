# Doc comments and comments

Document what a caller relies on and why the code is the way it is. Zig has
its own documentation generator, autodoc. It reads `//!` and `///` comments
and needs nothing else, so the contract lives in the source next to what it
describes. No linter checks these comments yet, so review enforces this
page. Its general rules match the [C++](../../cpp/docs/comments.md) and
[Python](../../python/docs/comments.md) comment guides. A comment, a
user-visible string or a test name cites a decision, spec section,
requirement or task only where its reader can open it
([`docs:resolvable-references`](../../general/documentation.md#docsresolvable-references--comments-user-visible-strings-test-names-and-docs-cite-only-what-their-reader-can-open)).

## Comment forms

| Form | Where | Read by |
|---|---|---|
| `//!` | The top of a file, before any declaration: what the module is for, its main entry points, and what it never does | autodoc, as the module's description |
| `///` | Directly before a declaration, a struct or union field, an enum value or an error set member | autodoc, attached to that item |
| `//` | Anywhere: the reason behind the code | People only |

The compiler rejects a `///` that no declaration follows (`expected
statement, found 'a document comment'`), so a doc comment can't drift away
from its item. It can still be wrong, though. `zig fmt` handles layout.

### zig:no-noise-comments — No banners, commented-out code or narration

No banners, no commented-out code, and no comments that repeat a name or
narrate the next line.

Why: such comments add nothing a reader can't see, and hide the comments
that matter.

Good:

```zig
// Retry once: the lock file may still be held by the previous run's exit.
try lock.acquireRetry(1);
```

Bad:

```zig
// ===================== LOCKING =====================
// acquire the lock
try lock.acquire();
// try lock.acquireRetry(3);
```

*Status:* decided
*Check:* review.

## Module comments

### zig:module-comment — Every file opens with a `//!` comment

Every file opens with a `//!` comment. One or two sentences are enough for
an internal file. Say what the module owns, and what it refuses or never
does.

Why: autodoc shows it as the module's description, and a reader learns the
file's job before its first declaration.

Good:

```zig
//! OS-isolated platform layer: terminal size, environment and exit codes.
//! It never parses arguments or writes output itself.
const std = @import("std");
```

Bad:

```zig
const std = @import("std");
const builtin = @import("builtin");

pub fn terminalWidth() ?u16 { ... }
```

*Status:* decided
*Check:* review (`zig:module-comment`). No tool checks it yet.
*Detect:* search: every tracked `*.zig` file whose first line that is
not blank or an `// SPDX-` line does not start with `//!`. One command
lists them:
```sh
awk 'FNR == 1 { done = 0 }
     !done && NF && !/^\/\/ SPDX-/ { done = 1; if ($0 !~ /^\/\/!/) print FILENAME }' \
  $(git ls-files '*.zig')
```

### zig:main-comment — main.zig's comment names its commands

A program's `main.zig` names the commands it builds and points to the
module that holds each one. For how a CLI's files are laid out, see
[command-line programs](cli.md).

Why: `main.zig` is where a reader starts, and its comment is the map of the
program.

Good:

```zig
//! The `stock` command line. Commands: `items list|add|remove`
//! (handlers/items/) and `tags list` (handlers/tags/).
```

Bad:

```zig
//! Main file.
```

*Status:* decided
*Check:* review.
*Applies:* cli, test-harness

## Declarations

### zig:pub-doc-comment — Every `pub` declaration of a library module has a `///` comment

Every `pub` declaration of a library module has a `///` comment. That
includes functions, types, constants, fields and error set members. Write
the comment on the definition. A re-export (`pub const Cmd = cmd.Cmd;`)
needs its own comment only when it changes the name or the meaning.

Why: the `///` comment is the API reference autodoc builds; an undocumented
declaration has no contract a caller can read.

Good:

```zig
/// Returns the number of items below `min`.
pub fn countBelow(db: *Db, min: u32) !u32 { ... }

pub const Cmd = cmd.Cmd; // plain re-export, documented at its definition
```

Bad:

```zig
pub fn countBelow(db: *Db, min: u32) !u32 { ... }

pub const Command = cmd.Cmd; // renamed, without a comment
```

*Status:* decided
*Check:* review (`zig:pub-doc-comment`); the check proposed in
`zig:undocumented-pub-check` would automate it.
*Detect:* search: `^pub (fn|const|var) ` in a library's modules
(`src/**/*.zig`, leaving out `main.zig` and test files), keeping each
match whose previous line does not start with `///`:
```sh
awk 'FILENAME ~ /(^|\/)main\.zig$|_test\.zig$/ { nextfile }
     FNR == 1 { prev = "" }
     /^pub (fn|const|var) / && prev !~ /^[[:space:]]*\/\/\// { print FILENAME ":" FNR }
     { prev = $0 }' $(git ls-files 'src/*.zig')
```
then judgement: drop plain re-exports (`pub const Cmd = cmd.Cmd;`) that
keep the name and meaning, and read nested `pub` fields and error set
members, which the search doesn't reach.

### zig:doc-comment-content — The first sentence states the result; the rest says what the signature can't

The first sentence states the result. The rest says what the signature
can't. In Zig, that is usually:

| Fact | What to say |
|---|---|
| Errors | Each error in the returned set that a caller should handle, and when it happens. Zig has no exceptions, so this is the whole failure contract. |
| Memory | Who owns returned memory and which allocator frees it, or that the result borrows from an argument. |
| Lifetimes | How long a returned slice or pointer stays valid, e.g. "until the next call", or "as long as `argv`". |
| `comptime` | What a `comptime` parameter must satisfy, and which inputs end in `@compileError`. |
| State and threads | Whether the function keeps module state, is reentrant, or can run on more than one thread. |
| Units and ranges | Bytes or characters, milliseconds or seconds, inclusive or exclusive. |

Why: the signature already shows the types; the comment is the only place
for ownership, lifetimes and failure cases.

Good:

```zig
/// Returns the names of all items, sorted. The caller owns the slice and
/// each name, and frees them with `allocator`. Returns `error.Locked` when
/// another process holds the store.
pub fn names(db: *Db, allocator: std.mem.Allocator) ![][]u8 { ... }
```

Bad:

```zig
/// This function takes a db and an allocator and returns names.
pub fn names(db: *Db, allocator: std.mem.Allocator) ![][]u8 { ... }
```

*Status:* decided
*Check:* review.

### zig:facts-on-declaration — Put a lifetime or reentrancy fact on each `pub` declaration it applies to

A fact such as a lifetime or reentrancy limit goes on each `pub`
declaration it applies to, as `///`, not only in a `//` comment elsewhere
in the file, which autodoc doesn't show.

Why: a caller reads the declaration's documentation, not the module's
internals.

Good:

```zig
/// Parses `argv` against `root`. The returned slices point into a module
/// buffer and stay valid only until the next call to `parse`.
pub fn parse(root: Cmd, argv: []const []const u8) !Result { ... }
```

Bad:

```zig
// Reentrancy: parse uses a module-static buffer; results are valid only
// until the next call.
var buffer: [4096]u8 = undefined;

/// Parses `argv` against `root`.
pub fn parse(root: Cmd, argv: []const []const u8) !Result { ... }
```

*Status:* proposed
*Check:* review.

### zig:no-false-promises — A comment promises only what the code does

Don't promise what the code doesn't do: thread safety, no allocation, a
stable order, or a fixed set of errors when the set is inferred (`!T`).

Why: callers build on a documented promise; a false one becomes their bug.

Good:

```zig
/// Returns the tags of `item`, in no particular order. May allocate.
pub fn tags(db: *Db, item: []const u8) ![]Tag { ... }
```

Bad:

```zig
/// Thread-safe. Never allocates. Returns only `error.NotFound`.
pub fn tags(db: *Db, item: []const u8) ![]Tag { ... } // inferred set, allocates
```

*Status:* decided
*Check:* review.

## Examples are tests

### zig:doctests — Show how to call a declaration with a doctest

Show how to call a declaration with a doctest, a `test` named after it,
not with code inside the comment. `zig build test` runs it, so the example
can't go stale. Autodoc shows a declaration's doctest as its usage example.

Why: an example the build runs stays correct.

Good:

```zig
/// Adds two numbers.
pub fn add(a: i32, b: i32) i32 {
    return a + b;
}

test add {
    try std.testing.expectEqual(3, add(1, 2));
}
```

Bad:

```zig
/// Adds two numbers. Example:
///     const sum = add(1, 2); // 3
pub fn add(a: i32, b: i32) i32 {
    return a + b;
}
```

*Status:* proposed
*Check:* review.

### zig:walkthrough-in-examples — A longer walkthrough is a compiled example, linked from the comment

Example code inside a comment isn't compiled, and drifts from the real
signature. When a longer walkthrough is needed, link to an example under
`examples/`, which the build compiles
([examples](../../general/documentation.md)).

Why: a header that documents `parse(root, path, argv)` while the function
is `parse(root, argv, err_out)` misleads every reader; a compiled example
can't.

Good:

```zig
//! Argument parser. For a full program with handler files, see
//! examples/organized/main.zig.
```

Bad:

```zig
//! Usage:
//!     const r = parse(root, path, argv);   // the real order is (root, argv, err_out)
//!     switch (r) { ... }
```

*Status:* decided
*Check:* review.

## Implementation comments

### zig:why-comments — Explain choices at the code they affect

Explain a choice, constraint, ordering or workaround at the code it
affects, with a concrete reason.

Why: the reason is what the code can't show, and the next change needs it.

Good:

```zig
// Flush before exec: the child inherits the fd, and buffered output would
// appear after the child's.
try out.flush();
```

Bad:

```zig
// Important!
try out.flush();
```

*Status:* decided
*Check:* review.

### zig:version-comments — Fix comments that name the old Zig version when the pin moves

A comment that names a Zig version describes that compiler. When the pin in
`.zig-version` moves, search for the old version number in comments and fix
each one in the same change.

Why: a comment about an older compiler's behaviour misleads once the code
builds with a newer one.

Good:

```sh
$ echo 0.17.1 > .zig-version
$ git grep -n '0\.16' -- '*.zig'   # then fix each hit in this change
```

Bad:

```zig
// Zig 0.16 can't infer this error set, so it is spelled out.
// (the pin is 0.17.1, which can)
```

*Status:* decided
*Check:* review.

### zig:todo-tracked — A `TODO` names its issue and the remaining action

A `TODO` names a tracked issue or decision its reader can open, and the
remaining action. Never
let a comment suggest that missing behaviour works.

Why: an untracked `TODO` is forgotten, and a comment that claims missing
behaviour hides a gap.

Good:

```zig
// TODO(#42): honour --dry-run here; today the file is always written.
try writeFile(path, data);
```

Bad:

```zig
// Respects --dry-run.
// TODO: fix
try writeFile(path, data);
```

*Status:* decided
*Check:* review.

### zig:comment-with-code — Change a comment in the same change as its code

Change the comment in the same change as the code it describes. A review
reads the comments around every changed line.

Why: a comment left behind by a change describes code that no longer
exists.

Good:

```zig
/// Returns the item, or null when it doesn't exist.
pub fn find(db: *Db, name: []const u8) !?Item { ... }
```

Bad:

```zig
/// Returns `error.NotFound` when the item doesn't exist.
pub fn find(db: *Db, name: []const u8) !?Item { ... } // now returns null
```

*Status:* decided
*Check:* review.

## Tests and build files

### zig:test-names — Test names describe behaviour

Test names describe behaviour: `test "a bool flag accepts --no-<name>"`.
Add a `//` comment for surprising setup or for the regression a test
guards against.

Why: a failing test's name then says what broke.

Good:

```zig
// Regression: an empty positional used to be read as a missing one.
test "an empty positional is accepted" { ... }
```

Bad:

```zig
test "test2" { ... }
```

*Status:* decided
*Check:* review.

### zig:build-comments — Comment a build step's purpose and every workaround

In `build.zig`, comment a step's purpose when its name doesn't say it, and
every workaround. Don't narrate straightforward wiring.

Why: build files are read rarely and changed carefully; the reason for an
odd step is what the next reader needs.

Good:

```zig
// Link libc only on Linux: the vendored library calls getauxval.
if (target.result.os.tag == .linux) exe.linkLibC();
```

Bad:

```zig
// add the executable
const exe = b.addExecutable(.{ .name = "stock", .root_module = mod });
// install it
b.installArtifact(exe);
```

*Status:* decided
*Check:* review.

## API reference

### zig:docs-step — A library exposes `zig build docs`

A library exposes `zig build docs`. The step installs the output of
`getEmittedDocs()` from the library's compile step (that is,
`-femit-docs`) under `zig-out/docs/`. This answers the generator question
in [documentation](../../general/documentation.md) for Zig: autodoc ships
with the pinned compiler and adds no dependency. Building the docs is not a
lint: it succeeds whether or not a declaration is documented.

Why: the API reference is then one command away, from the compiler the
repository already pins.

Good:

```zig
const docs = b.addInstallDirectory(.{
    .source_dir = lib.getEmittedDocs(),
    .install_dir = .prefix,
    .install_subdir = "docs",
});
b.step("docs", "Build the API reference").dependOn(&docs.step);
```

Bad:

```make
docs:
	npx some-doc-generator src/   # a second toolchain for what the compiler does
```

*Status:* proposed
*Check:* review.
*Applies:* library

### zig:undocumented-pub-check — A check lists `pub` declarations without `///`

A small check lists the `pub` declarations of a library that have no
`///`. It reports at first and fails once a repository has closed its gap.
ZLint 0.10.0 has no rule for this.

Why: `zig:pub-doc-comment` then holds without relying on review.

Good:

```sh
$ make check-doc-comments
src/store.zig:41: pub fn names has no /// comment
check-doc-comments: 1 undocumented (report only)
```

Bad: no check, so undocumented declarations surface only when a reviewer
happens to notice them.

*Status:* proposed
*Check:* review.
