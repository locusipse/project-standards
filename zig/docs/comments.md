# Doc comments and comments

Document what a caller relies on and why the code is the way it is. Zig has
its own documentation generator, autodoc. It reads `//!` and `///` comments
and needs nothing else, so the contract lives in the source next to what it
describes. No linter checks these comments yet, so review enforces this
page.

Evidence, counted on 2026-12-09:

- **etcli-zig:** every one of its 16 source files opens with a `//!`
  comment, and 40 of its 125 top-level `pub` declarations have a `///`
  comment. Many of the other 85 are re-exports in `root.zig`.
- **Planar's `native/`:** none of its 9 files has a `//!` comment, and 1 of
  its 24 top-level `pub` declarations has a `///` comment.
- **Stale comments:** a review of etcli for its architecture document found
  12 comments that contradict the code. Examples: a documented signature
  with the wrong parameters, a dependency the comment denies, and compiler
  messages quoted from an older Zig.

## Comment forms

| Form | Where | Read by |
|---|---|---|
| `//!` | The top of a file, before any declaration: what the module is for, its main entry points, and what it never does | autodoc, as the module's description |
| `///` | Directly before a declaration, a struct or union field, an enum value or an error set member | autodoc, attached to that item |
| `//` | Anywhere: the reason behind the code | People only |

The compiler rejects a `///` that no declaration follows (`expected
statement, found 'a document comment'`), so a doc comment can't drift away
from its item. It can still be wrong, though. No banners, no commented-out
code, and no comments that repeat a name or narrate the next line.
`zig fmt` handles layout.

## Module comments

- Every file opens with a `//!` comment (the owner's decision of
  2026-12-09). etcli does this today; Planar's `native/` doesn't yet. One or two sentences are enough
  for an internal file. Say what the module owns, and what it refuses or
  never does:
  ```zig
  //! OS-isolated platform layer for the cli library.
  ```
- *Check:* review (`zig:module-comment`). No tool checks it yet.
- *Detect:* search: every tracked `*.zig` file whose first line that is
  not blank or an `// SPDX-` line does not start with `//!`. One command
  lists them:
  ```sh
  awk 'FNR == 1 { done = 0 }
       !done && NF && !/^\/\/ SPDX-/ { done = 1; if ($0 !~ /^\/\/!/) print FILENAME }' \
    $(git ls-files '*.zig')
  ```
  Examples: bad `planar:native/main.zig:1`, good
  `etcli-zig:src/cli/app.zig:1`. (The *Detect:* format is
  [proposed](../../general/standards.md#how-a-rule-says-where-it-is-broken).)
- A program's `main.zig` names the commands it builds and points to the
  module that holds each one. For how a CLI's files are laid out, see the
  [command-line programs](../README.md#command-line-programs) section.

## Declarations

- Every `pub` declaration of a library module has a `///` comment (the
  owner's decision of 2026-12-09). That includes functions, types, constants, fields and error set
  members. Write the comment on the definition. A re-export
  (`pub const Cmd = cmd.Cmd;`) needs its own comment only when it changes
  the name or the meaning.
- *Check:* review (`zig:pub-doc-comment`); the check proposed under
  [API reference](#api-reference) would automate it.
- *Detect:* search: `^pub (fn|const|var) ` in a library's modules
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
  members, which the search doesn't reach. Examples: bad
  `etcli-zig:src/cli/artifacts.zig` at `dcb116e` (12 matches), good
  `etcli-zig:src/cli/cmd.zig` at the same commit (none). (Format
  [proposed](../../general/standards.md#how-a-rule-says-where-it-is-broken).)
- The first sentence states the result. The rest says what the signature
  can't. In Zig, that is usually:

| Fact | What to say |
|---|---|
| Errors | Each error in the returned set that a caller should handle, and when it happens. Zig has no exceptions, so this is the whole failure contract. |
| Memory | Who owns returned memory and which allocator frees it, or that the result borrows from an argument. |
| Lifetimes | How long a returned slice or pointer stays valid, e.g. "until the next call", or "as long as `argv`". |
| `comptime` | What a `comptime` parameter must satisfy, and which inputs end in `@compileError`. |
| State and threads | Whether the function keeps module state, is reentrant, or can run on more than one thread. |
| Units and ranges | Bytes or characters, milliseconds or seconds, inclusive or exclusive. |

  etcli's comment on its entry points shows the lifetime and reentrancy
  row done well:
  ```zig
  // Reentrancy: `parse`/`dispatch`/`run` use small module-static buffers for
  // resolved help paths, `rest_field` captures, list-flag slices, and the
  // runner's env-expanded argv. Those slices are valid only until the next
  // parse/dispatch/run invocation.
  ```
  That comment is a `//`, which autodoc doesn't show. **Proposed:** put a
  fact like this on each `pub` declaration it applies to, as `///`.
- Don't promise what the code doesn't do: thread safety, no allocation, a
  stable order, or a fixed set of errors when the set is inferred (`!T`).

## Examples are tests

- **Proposed:** show how to call a declaration with a doctest, a `test`
  named after it, not with code inside the comment:
  ```zig
  /// Adds two numbers.
  pub fn add(a: i32, b: i32) i32 {
      return a + b;
  }

  test add {
      try std.testing.expectEqual(3, add(1, 2));
  }
  ```
  `zig build test` runs it, so the example can't go stale. Autodoc shows a
  declaration's doctest as its usage example.
- Example code inside a comment isn't compiled. etcli's `parser.zig` header
  documents `parse(root, path, argv)`, but the real signature is
  `parse(root, argv, err_out)`. When a longer walkthrough is needed, link to
  an example under `examples/`, which the build compiles
  ([examples](../../general/documentation.md#examples)).

## Implementation comments

- Explain a choice, constraint, ordering or workaround at the code it
  affects, with a concrete reason.
- A comment that names a Zig version describes that compiler. When the pin
  in `.zig-version` moves, search for the old version number in comments
  and fix each one in the same change. etcli's comments still said "Zig
  0.16" after its port to 0.17.
- A `TODO` names a tracked issue or decision and the remaining action.
  Never let a comment suggest that missing behaviour works.
- Change the comment in the same change as the code it describes. A review
  reads the comments around every changed line.

## Tests and build files

- Test names describe behaviour: `test "a bool flag accepts --no-<name>"`.
  Add a `//` comment for surprising setup or for the regression a test
  guards against.
- In `build.zig`, comment a step's purpose when its name doesn't say it,
  and every workaround. Don't narrate straightforward wiring.

## API reference

- **Proposed:** a library exposes `zig build docs`. The step installs the
  output of `getEmittedDocs()` from the library's compile step (that is,
  `-femit-docs`) under `zig-out/docs/`. This answers the
  [generator question](../../general/documentation.md#generator-and-hosting)
  for Zig: autodoc ships with the pinned compiler and adds no dependency.
- Building the docs is not a lint. It succeeds whether or not a declaration
  is documented.
- **Proposed:** a small check lists the `pub` declarations of a library
  that have no `///`. It reports at first and fails once a repository has
  closed its gap. ZLint 0.10.0 has no rule for this.

## Sources

- The owner asked for a Zig comment guide to match the C++ and Python ones
  on 2026-12-09, and decided the same day that every file opens with `//!`
  and every `pub` declaration of a library module has `///`. Every rule
  still marked **Proposed** waits on the owner's decision.
- [Zig language reference: comments and doc comments](https://ziglang.org/documentation/0.17.1/#Comments)
  and the doctests and `-femit-docs` behaviour, checked against the pinned
  Zig 0.17.1 on 2026-12-09.
- The counts come from etcli-zig at the 0.17 port (locusipse/etcli-zig#9)
  and Planar's `native/` on master.
- [cpp/docs/comments.md](../../cpp/docs/comments.md) and
  [python/docs/comments.md](../../python/docs/comments.md), whose general
  rules this page follows.
