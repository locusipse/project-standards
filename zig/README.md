# Zig conventions

How we build, format, lint and verify Zig programs and libraries. Comments
are in [docs/comments.md](docs/comments.md); the layout of a command-line
program is in [docs/cli.md](docs/cli.md).

## Toolchain and builds

### zig:latest-stable — Build with the latest stable Zig, pinned exactly

Keep an exact compiler pin in the repository and compare it with the latest
stable entry on the [official releases page](https://ziglang.org/download/).
Verify the installed compiler against the pin during builds. Run the
upstream comparison in an online check, so ordinary builds work offline.
When a stable release ships, update the pin and rerun the target tests.

Why: Zig still changes between releases; an exact pin makes builds
reproducible, and following the latest stable release keeps the gap small.

Good:

```sh
$ cat .zig-version
0.17.1
$ make check-zig-version   # fails if `zig version` differs from the pin
```

Bad:

```sh
$ cat .zig-version
0.17      # not exact; any 0.17.x passes
$ zig build   # nothing compares the compiler with the pin
```

*Status:* decided
*Check:* review.

### zig:offline-build — Dependencies live in the repository; the build runs offline

Third-party source is committed under `vendor/`. The organization's own
libraries are Git submodules under `extern/`, which `build.zig.zon` names as
`.path` dependencies ([dependencies](../general/dependencies.md)). The build
then runs offline. Keep third-party source separate from first-party Zig,
and follow the [project shape rules](../shapes/README.md).

Why: a build that fetches at build time can break or change without a
commit; a path dependency builds the exact source the repository holds.

Good:

```zig
.dependencies = .{
    .cli = .{ .path = "extern/cli-lib" },
    .zstd = .{ .path = "vendor/zstd" },
},
```

Bad:

```zig
.dependencies = .{
    .cli = .{
        .url = "https://example.com/cli-lib/archive/main.tar.gz",
        .hash = "...",
    },
},
```

*Status:* decided
*Check:* review.

### zig:fmt-and-lint — Format and lint first-party Zig in verification

Run `zig fmt --check` and ZLint with `--deny-warnings` in verification. Pin
the lint tool's version in CI, and keep third-party code outside the
first-party check.

Why: formatting and lint findings fail the change that introduces them,
instead of piling up; vendored code is not ours to restyle.

Good:

```make
lint:
	zig fmt --check src build.zig
	zlint --deny-warnings src
```

Bad:

```make
lint:
	zig fmt .          # rewrites instead of checking, and reaches vendor/
	zlint src || true  # warnings never fail
```

*Status:* decided
*Check:* review.

### zig:gitignore — the build cache and `zig-out/` stay out of git

Copy the entries of [.gitignore](.gitignore) into the repository's
`.gitignore`, with the general entries
([`git:no-generated-files`](../general/git.md)) and your own output paths.

Why: `.zig-cache/` and `zig-out/` are rewritten by every build.

Good:

```gitignore
.zig-cache/
zig-out/
```

Bad: `git status` lists `zig-out/` as untracked after `zig build`.

*Status:* decided
*Check:* a repository check: the repository fails when a probe path for each
entry of [.gitignore](.gitignore) is not ignored there (`zig:gitignore`). A
repository uses Zig when it tracks a `*.zig` file.

## Comments

Doc comments (`//!`, `///`), doctests and the autodoc API reference:
[docs/comments.md](docs/comments.md).

## Command-line programs

Apply the [CLI shape](../shapes/README.md). Parse arguments with the
organization's CLI library, and lay out the program as
[docs/cli.md](docs/cli.md) says: `main.zig` holds the configuration, builds
the command tree and runs it, and from the fourth verb each verb lives in
`handlers/<domain>/`.

### zig:explicit-resources — Process resources are explicit

Allocators, writers, open files and database handles are created in one
place and passed to the code that uses them. No hidden globals.

Why: explicit resources show who owns what and when it is released, and let
a test pass its own.

Good:

```zig
pub fn main() !void {
    var gpa: std.heap.DebugAllocator(.{}) = .init;
    defer _ = gpa.deinit();
    var db = try store.open(gpa.allocator(), "state.db");
    defer db.close();
    try run(.{ .allocator = gpa.allocator(), .db = &db });
}
```

Bad:

```zig
var db: ?store.Db = null; // opened somewhere, closed never

pub fn listItems() !void {
    const rows = try db.?.query("SELECT * FROM items");
    _ = rows;
}
```

*Status:* decided
*Check:* review.

### zig:c-boundary-ownership — Review ownership at every C boundary

At a call into C, review who owns each pointer and how long it must live,
including buffers handed to a C library such as SQLite.

Why: the Zig compiler checks none of this across the boundary; a buffer
freed while C still holds it is a use-after-free.

Good:

```zig
// SQLITE_TRANSIENT: SQLite copies `text` before this returns.
_ = c.sqlite3_bind_text(stmt, 1, text.ptr, @intCast(text.len), c.SQLITE_TRANSIENT);
```

Bad:

```zig
const text = try std.fmt.allocPrint(alloc, "{d}", .{id});
defer alloc.free(text);
// SQLITE_STATIC: SQLite keeps the pointer until the step, after the free.
_ = c.sqlite3_bind_text(stmt, 1, text.ptr, @intCast(text.len), c.SQLITE_STATIC);
```

*Status:* decided
*Check:* review.

### zig:error-returns — Expected failures are error returns, mapped at the CLI boundary

Use Zig error returns for expected failures. Translate them into
diagnostics and exit codes at the CLI boundary, not deep in the code.

Why: the caller sees the failure in the type and decides; one place decides
what the user reads and which exit code the program returns.

Good:

```zig
fn runCommand(ctx: *Context) u8 {
    items.add(ctx, name) catch |err| switch (err) {
        error.Duplicate => { ctx.err("item exists: {s}", .{name}); return 1; },
        else => { ctx.err("add failed: {t}", .{err}); return 1; },
    };
    return 0;
}
```

Bad:

```zig
pub fn add(db: *Db, name: []const u8) void {
    if (db.has(name)) {
        std.debug.print("item exists\n", .{});
        std.process.exit(1);
    }
}
```

*Status:* decided
*Check:* review.

### zig:verify-installed — Verify a standalone program as installed

Verify a standalone program by running the installed artifact outside the
source tree, with only its declared runtime dependencies.

Why: a run inside the source tree can pick up files and tools the installed
program will not have.

Good:

```sh
zig build -Doptimize=ReleaseSafe --prefix "$tmp/install"
cd "$tmp" && env -i PATH=/usr/bin:/bin "$tmp/install/bin/tool" --version
```

Bad:

```sh
zig build run -- --version   # from the source tree, with the developer's PATH
```

*Status:* proposed
*Check:* review.

### zig:port-parity — A port runs both programs on the same data

A port of an existing CLI exercises both programs against equivalent data
and compares their public output and durable effects.

Why: a port promises the same behaviour; only a side-by-side run shows where
it differs.

Good:

```sh
old/tool list --json > "$tmp/old.json"
new/tool list --json > "$tmp/new.json"
diff "$tmp/old.json" "$tmp/new.json"
```

Bad:

```sh
new/tool list --json | jq length   # "it prints something"
```

*Status:* proposed
*Check:* review.

### zig:cross-compile-evidence — Cross-compilation is build evidence only

Cross-compiling for a target shows that the program builds for it, not that
it runs there. Record separately where the artifact actually ran.

Why: a binary that links for a target can still fail at run time on it.

Good: "Built for aarch64-linux and x86_64-macos; ran the test suite on
aarch64-macos and aarch64-linux only."

Bad: "Verified on Linux and macOS, x86_64 and ARM", when two of the four
targets were only cross-compiled.

*Status:* proposed
*Check:* review.
