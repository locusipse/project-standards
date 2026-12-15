# Command-line programs

How a Zig program that takes commands on its command line is laid out:
what parses the arguments, what `main.zig` holds, and where each command's
code lives. It applies the [command-line tool shape](../../shapes/README.md)
and the rules for every shape to Zig, and mirrors the C++ layout's
`src/cmds/<command>/handlers/` ([C++ organization](../../cpp/docs/organization.md)).

Terms:
- **verb:** a command the user runs, such as `tool list` or `stock items
  add`. In the command tree it is a leaf command: one with no subcommands.
- **domain:** the area of the product a verb works on, such as `items` or
  `work`.
- **handler file:** the file that declares one verb, or a few closely
  related verbs, and runs it.

In the snippets, `cli` stands for the organization's CLI library; its names
(`cli.Cmd`, `cli.parse`, `cli.run`) are illustrations.

## Parse arguments

### zig:cli-etcli — Parse arguments with the organization's CLI library, declared as a comptime command tree

- Every first-party Zig program parses its arguments with the
  organization's CLI library. The command tree is data, checked at compile
  time, and the library generates help, completions, man pages and a JSON
  schema from that one tree.
- No hand-written argument loops. Don't index `argv` or compare arguments
  with `std.mem.eql`, and don't track which verb an option belongs to. No
  hand-written usage text either: `--help` comes from the tree.

Why: one declared tree gives every program the same parsing, help and
errors, checked by the compiler; a hand-written loop drifts from its usage
text and ties options to the wrong verbs.

Good:

```zig
const root: cli.Cmd = .{
    .name = "stock",
    .subcommands = &.{
        .{ .name = "list", .flags = &.{.{ .name = "all", .type = bool }} },
        .{ .name = "add", .positionals = &.{.{ .name = "item" }} },
    },
};
```

Bad:

```zig
const usage = "usage: stock list [--all] | stock add <item>\n";

while (args.next()) |arg| {
    if (std.mem.eql(u8, arg, "--all") and std.mem.eql(u8, command, "list")) {
        all = true;
    } else if (std.mem.eql(u8, arg, "--help")) return out.writeAll(usage);
}
```

*Status:* decided
*Check:* review (`zig:cli-etcli`).
*Detect:* search: `\beql?\(u8, (arg\b|args?\[|argv\[)|std\.process\.args|argsAlloc`
in first-party `*.zig` files (`eql?` also catches a local alias of
`std.mem.eql`, such as `eq`), then judgement: skip the CLI library itself,
code that reads something other than the command line, and the lone
`--version` check in `zig:cli-parse-mode`.
*Applies:* cli, test-harness

### zig:cli-parse-mode — Programs with handler files parse and call their handlers themselves

- `main.zig` calls the library's parse function and switches on the typed
  result.
  - A help request is printed with the library's help writer.
  - A parse error is printed with the library's error formatter and exits 2.
  - A match calls the matched handler file's `run` with the context.
- The context belongs to the program, and the library never sees it. The
  one argument check `main.zig` may write by hand is a lone `--version`
  (`argv.len == 2`), which the library's runner would otherwise handle.
- **A program with three verbs or fewer**, whose handlers need nothing but
  their arguments, may attach them to the tree and run it with the
  library's runner. That gives it the runner's help, `--version`,
  completion, environment fallback, deprecation warnings and exit codes.

Why: the handlers need a context the library has no reason to carry; the
runner suits only programs whose handlers need nothing else.

Good:

```zig
switch (cli.parse(root, argv, &diag)) {
    .help => |path| try cli.writeHelp(root, path, out),
    .err => { try cli.formatError(diag, err_out); return 2; },
    .match => |m| try runCommand(&ctx, m),
}
```

Bad:

```zig
var global_ctx: Context = undefined; // smuggled to handlers through a global

pub fn main() !void {
    global_ctx = try Context.init();
    return cli.run(root); // handlers read global_ctx
}
```

*Status:* decided
*Check:* review (`zig:cli-parse-mode`).
*Applies:* cli, test-harness

### zig:cli-validate-tree — Validate the command tree at compile time, next to it

Validate the tree where it is declared:
`comptime { cli.validate(root); }`.

Why: a duplicate name or a broken flag then fails the build, not a user's
run.

Good:

```zig
pub const root: cli.Cmd = .{ .name = "stock", .subcommands = &commands };
comptime {
    cli.validate(root);
}
```

Bad:

```zig
pub const root: cli.Cmd = .{ .name = "stock", .subcommands = &commands };
// validated only in a test, if someone remembers to run it
```

*Status:* decided
*Check:* review (`zig:cli-validate-tree`).
*Applies:* cli, test-harness

## What main.zig holds

### zig:cli-main — main.zig holds the configuration, the tree and running it

`main.zig` is where the program is put together. It holds:

1. **Configuration:** the program's name, version, defaults, and anything
   read once at startup.
2. **The command tree:** the root command, assembled from the handler
   files, with `comptime { cli.validate(root); }`.
3. **Running it:**
   - `pub fn main` builds the context the handlers need, such as the
     writers, the allocator and open resources.
   - It parses, or calls the library's runner (see `zig:cli-parse-mode`).
   - It prints help and parse errors, calls the matched handler file, and
     maps handler errors to messages and exit codes.

Nothing else: no product behaviour, no command bodies beyond those
`zig:cli-handlers` allows.

Why: one file that only assembles the program shows its shape at a glance;
behaviour in it can't be reused or tested apart from the process.

Good:

```zig
const version = "1.4.0";
const root: cli.Cmd = .{ .name = "stock", .version = version, .subcommands = &.{
    handlers.items.list.cmd, handlers.items.add.cmd, handlers.items.remove.cmd,
    handlers.tags.list.cmd,
} };
comptime { cli.validate(root); }

pub fn main() !u8 { ... } // builds ctx, parses, calls runCommand
```

Bad:

```zig
pub fn main() !u8 {
    // ...parse...
    const rows = try db.query("SELECT name, qty FROM items WHERE qty < ?", .{min});
    for (rows) |r| if (r.qty == 0) try out.print("{s} (empty)\n", .{r.name});
}
```

*Status:* decided
*Check:* review (`zig:cli-main`).
*Detect:* judgement: every `main.zig` of a Zig program (a file with
`pub fn main`).
*Applies:* cli, test-harness

## Up to three verbs stay in main.zig

### zig:cli-handlers — Up to three verbs stay in main.zig; from the fourth, every verb is in a handler file

- A program with **three verbs or fewer** may declare them and their
  handler functions in `main.zig`. Count leaf commands, not groups.
- From the **fourth** verb, every verb moves into a handler file under
  `handlers/<domain>/`, and `main.zig` keeps only what `zig:cli-main`
  lists. Move all of them at once, so one program doesn't mix both layouts.

Why: a few verbs read best in one file; past that, `main.zig` turns into a
dispatcher full of command bodies.

Good:

```text
src/
├── main.zig          the tree and running it
└── handlers/
    ├── items/{list,add,remove}.zig
    └── tags/list.zig
```

Bad:

```text
src/
├── main.zig          declares list, add and remove itself
└── handlers/
    └── tags/list.zig the fourth verb only
```

*Status:* decided
*Check:* review (`zig:cli-handlers`).
*Detect:* search: every tracked `main.zig` with `pub fn main`, saying
whether it imports the CLI library and, if it does, how many `.run = `
lines it has. A program not on the library yet has no `.run = ` to count,
so it is listed for the reader to count its verbs:
```sh
for f in $(git ls-files '*main.zig'); do
  grep -q 'pub fn main' "$f" || continue
  if grep -Eq '@import\("cli"\)' "$f"; then
    echo "$f: on the CLI library, $(grep -c '\.run = ' "$f") .run in main.zig"
  else
    echo "$f: not on the CLI library"
  fi
done
```
then judgement: more than three verbs declared in `main.zig` or in the
file that holds its tree, or a `handlers/` directory beside `main.zig`
while `main.zig` still declares verbs; for a program not on the library,
more than three verbs in its hand-written dispatch.
*Applies:* cli, test-harness

## Handler files

```text
src/
├── main.zig              configuration, the tree, running it
├── handlers.zig          one namespace per domain: handlers.<domain>.<verb>
├── handlers/
│   ├── items/
│   │   ├── list.zig      one verb
│   │   ├── add.zig
│   │   └── remove.zig
│   └── tags/
│       └── list.zig
├── context.zig           what every handler receives
└── <domain>.zig          domain code the handlers call
```

### zig:cli-handler-file — One handler file per verb declares the verb and runs it

- **One file per verb**, in `handlers/<domain>/<verb>.zig`. A file may hold
  a few verbs of one domain when they share most of their flags and code,
  such as `claim`, `renew` and `release`. The directory groups by domain
  whether or not the command line has a group command: flat verbs such as
  `tool new` and `tool update` still live in `handlers/work/`.
- **A handler file declares its verb and runs it.** It exports:
  - `pub const cmd: cli.Cmd`: the verb's name, description, flags,
    positionals and `doc`, **without** `.run`;
  - `pub fn run(ctx: *Context, args: anytype) !void`: the handler.

Why: a verb's arguments and its code sit in one file, so adding or changing
a verb touches one place.

Good:

```zig
//! `stock items add`: adds an item to the stock.
pub const cmd: cli.Cmd = .{
    .name = "add",
    .description = "Add an item",
    .positionals = &.{.{ .name = "item" }},
};

pub fn run(ctx: *Context, args: anytype) !void {
    try items.add(ctx.db, args.item);
    try ctx.out.print("added {s}\n", .{args.item});
}
```

Bad:

```zig
// handlers/items.zig: every items verb, with its flags declared in main.zig
pub fn add(name: []const u8) !void { ... }
pub fn list(all: bool) !void { ... }
pub fn remove(name: []const u8) !void { ... }
```

*Status:* decided
*Check:* review (`zig:cli-handler-file`).
*Detect:* judgement: every file under a Zig program's `handlers/`.
*Applies:* cli, test-harness

### zig:cli-dispatch — main.zig calls the handlers through one exhaustive switch

- The tree holds each file's `cmd` as it is.
- One function switches on the parse result's union type and calls
  `handlers.<domain>.<verb>.run(ctx, args)` for each leaf, one line per
  verb.
- The switch is exhaustive: a verb added to the tree without a line does
  not compile, and neither does a `run` given another verb's arguments.
- Handler files don't import `main.zig`, and don't name their own path in
  the tree.

Why: the compiler then guarantees that every verb reaches its handler with
its own arguments.

Good:

```zig
fn runCommand(ctx: *Context, result: cli.ResultUnion(root)) !void {
    switch (result) {
        .items_list => |a| try handlers.items.list.run(ctx, a),
        .items_add => |a| try handlers.items.add.run(ctx, a),
        .items_remove => |a| try handlers.items.remove.run(ctx, a),
        .tags_list => |a| try handlers.tags.list.run(ctx, a),
    }
}
```

Bad:

```zig
fn runCommand(ctx: *Context, name: []const u8, args: anytype) !void {
    if (std.mem.eql(u8, name, "add")) return handlers.items.add.run(ctx, args);
    if (std.mem.eql(u8, name, "list")) return handlers.items.list.run(ctx, args);
    // "remove" was forgotten, and still compiles
}
```

*Status:* decided
*Check:* review (`zig:cli-dispatch`).
*Applies:* cli, test-harness

### zig:cli-thin-handler — A handler is thin

A handler reads its arguments, calls domain code and writes the result.
Rules, storage and anything a second verb could use live in domain modules,
never in another handler file (entry points are thin, as the
[shape rules](../../shapes/README.md) say).

Why: domain code in a handler can't be shared or tested without the
command line.

Good:

```zig
pub fn run(ctx: *Context, args: anytype) !void {
    const low = try items.belowMinimum(ctx.db, args.min);
    for (low) |item| try ctx.out.print("{s}\t{d}\n", .{ item.name, item.qty });
}
```

Bad:

```zig
pub fn run(ctx: *Context, args: anytype) !void {
    const rows = try ctx.db.query("SELECT name, qty FROM items", .{});
    for (rows) |r| if (r.qty < args.min) try ctx.out.print("{s}\n", .{r.name});
    try handlers.tags.list.retag(ctx, rows); // reaches into another handler
}
```

*Status:* decided
*Check:* review (`zig:cli-thin-handler`).
*Applies:* cli, test-harness

### zig:cli-context — Process resources come through the context

`main` builds the context and passes it to `run`. There's no global the
handler reads, and no file-scope variable in `main.zig`.

Why: a handler that takes everything from its context can run in a test
with a test context.

Good:

```zig
pub const Context = struct {
    allocator: std.mem.Allocator,
    out: *std.Io.Writer,
    db: *store.Db,
};
```

Bad:

```zig
// main.zig
pub var db: store.Db = undefined;

// handlers/items/add.zig
const main = @import("../../main.zig");
pub fn run(args: anytype) !void { try main.db.insert(args.item); }
```

*Status:* decided
*Check:* review (`zig:cli-context`).
*Applies:* cli, test-harness

### zig:cli-handler-test — Test a handler on a real parse result and a test context

Test a handler by parsing a real command line with the library's parse
function and calling its `run` with a test context.

Why: the test then covers the verb's declared arguments as well as its
code.

Good:

```zig
test "items add stores the item" {
    var ctx = try Context.initTest(std.testing.allocator);
    defer ctx.deinit();
    const result = try cli.parseForTest(root, &.{ "items", "add", "bolt" });
    try handlers.items.add.run(&ctx, result.items_add);
    try std.testing.expect(try items.has(ctx.db, "bolt"));
}
```

Bad:

```zig
test "items add stores the item" {
    var ctx = try Context.initTest(std.testing.allocator);
    defer ctx.deinit();
    try handlers.items.add.run(&ctx, .{ .item = "bolt" }); // args built by hand
}
```

*Status:* decided
*Check:* review (`zig:cli-handler-test`).
*Applies:* cli, test-harness
