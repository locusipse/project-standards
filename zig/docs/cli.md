# Command-line programs

How a Zig program that takes commands on its command line is laid out:
what parses the arguments, what `main.zig` holds, and where each command's
code lives. It applies the
[command-line tool shape](../../shapes/README.md#shape-specific-rules) and the
[rules for every shape](../../shapes/README.md#rules-for-every-shape) to Zig,
and mirrors the C++ layout's
[`src/cmds/<command>/handlers/`](../../cpp/docs/organization.md).

Terms:
- **verb:** a command the user runs, such as `planar list` or `stock items
  add`. In etcli it is a leaf `cli.Cmd`: one with no subcommands.
- **domain:** the area of the product a verb works on, such as `items` or
  `work`.
- **handler file:** the file that declares one verb, or a few closely
  related verbs, and runs it.

## Parse arguments with etcli

- Every first-party Zig program parses its arguments with
  [etcli](https://github.com/locusipse/etcli-zig), the org's Zig CLI
  library. Its command tree is data (`cli.Cmd`), checked at compile time,
  and it generates help, completions, man pages and a JSON schema from that
  one tree.
- No hand-written argument loops. Don't index `argv` or compare arguments
  with `std.mem.eql`, and don't track which verb an option belongs to. No
  hand-written usage text either: `--help` comes from the tree.
- **Programs with handler files parse and call their handlers
  themselves.**
  - `main.zig` calls `cli.parse` and switches on the typed result.
  - A help request is printed with `cli.writeHelp(root, path, writer)`.
  - A parse error is printed with `cli.formatError` and exits 2.
  - A match calls the matched handler file's `run` with the context
    (next sections).

  The context belongs to the program, and etcli never sees it. The one
  argument check `main.zig` may write by hand is a lone `--version`
  (`argv.len == 2`), which `cli.run` would otherwise handle.
- **A program with three verbs or fewer**, whose handlers need nothing
  but their arguments, may attach them with `cli.handler` and run the
  tree with `cli.run`. That gives it the runner's help, `--version`,
  completion, environment fallback, deprecation warnings and exit codes.
- Validate the tree at compile time, next to it:
  `comptime { cli.validate(root); }`.

Bad, Planar's `native/main.zig` at `de50b62`: a 21-branch loop in
`Options.parse` (`main.zig:38`) ties options to verbs with checks such as
`eq(u8, arg, "--all") and eq(u8, o.command, "list")`. A hand-written `usage`
string sits at `main.zig:7`, and `run()` dispatches on `if` chains.
`work.zig` parses the work verbs' own arguments by hand too.

*Check:* review (`zig:cli-etcli`).
*Detect:* search: `\beql?\(u8, (arg\b|args?\[|argv\[)|std\.process\.args|argsAlloc`
in first-party `*.zig` files (`eql?` also catches a local alias of
`std.mem.eql`, such as Planar's `eq`), then judgement: skip etcli itself,
code that reads something other than the command line, and the lone
`--version` check above. On Planar at
`de50b62` it finds `native/main.zig` (21 lines) and `native/work.zig`
(`work.parse`, a second hand-written parser). Examples: bad
`planar:native/main.zig:47`, good `etcli-zig:examples/quickstart.zig:16`.

## What main.zig holds

`main.zig` is where the program is put together. It holds:

1. **Configuration:** the program's name, version, defaults, and anything
   read once at startup.
2. **The command tree:** the root `cli.Cmd`, assembled from the handler
   files, with `comptime { cli.validate(root); }`.
3. **Running it:**
   - `pub fn main` builds the context the handlers need, such as the
     writers, the allocator and open resources.
   - It parses with `cli.parse`, or calls `cli.run` (see above).
   - It prints help and parse errors, calls the matched handler file, and
     maps handler errors to messages and exit codes.

Nothing else: no product behaviour, no command bodies beyond those allowed
in the next section.

*Check:* review (`zig:cli-main`).
*Detect:* judgement: every `main.zig` of a Zig program (a file with
`pub fn main`). Examples: good `etcli-zig:examples/organized/main.zig:22`.

## Up to three verbs stay in main.zig

- A program with **three verbs or fewer** may declare them and their
  handler functions in `main.zig`. Count leaf commands, not groups.
- From the **fourth** verb, every verb moves into a handler file under
  `handlers/<domain>/`, and `main.zig` keeps only what the previous section
  lists. Move all of them at once, so one program doesn't mix both layouts.

*Check:* review (`zig:cli-handlers`).
*Detect:* search: every tracked `main.zig` with `pub fn main`, saying
whether it imports etcli and, if it does, how many `.run = ` lines it has.
A program not on etcli yet has no `.run = ` to count, so it is listed for
the reader to count its verbs:
```sh
for f in $(git ls-files '*main.zig'); do
  grep -q 'pub fn main' "$f" || continue
  if grep -Eq '@import\("(cli|etcli)"\)' "$f"; then
    echo "$f: on etcli, $(grep -c '\.run = ' "$f") .run in main.zig"
  else
    echo "$f: not on etcli"
  fi
done
```
then judgement: more than three verbs declared in `main.zig` or in the
file that holds its tree, or a `handlers/` directory beside `main.zig`
while `main.zig` still declares verbs; for a program not on etcli, more than three
verbs in its hand-written dispatch. On Planar at `9a5149d` it lists
`native/main.zig: not on etcli`, which dispatches about 20 verbs; the first
version of this line counted only `.run = ` and missed it. Examples: good
`etcli-zig:examples/quickstart.zig:16` (two verbs, in `main`), good
`etcli-zig:examples/organized/main.zig:22` (four verbs, in handler files).

## Handler files

```text
src/                      (native/ in Planar)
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

- **One file per verb**, in `handlers/<domain>/<verb>.zig`. A file may hold a
  few verbs of one domain when they share most of their flags and code,
  such as `claim`, `renew` and `release`. The directory groups by domain
  whether or not the command line has a group command: flat verbs such as
  `planar new` and `planar update` still live in `handlers/work/`.
- **A handler file declares its verb and runs it.** It exports:
  - `pub const cmd: cli.Cmd`: the verb's name, description, flags,
    positionals and `doc`, **without** `.run`;
  - `pub fn run(ctx: *Context, args: anytype) !void`: the handler.
- **`main.zig` calls the handlers.**
  - The tree holds each file's `cmd` as it is.
  - One function switches on `cli.ResultUnion(root)` and calls
    `handlers.<domain>.<verb>.run(ctx, args)` for each leaf, one line
    per verb.
  - The switch is exhaustive: a verb added to the tree without a line
    does not compile, and neither does a `run` given another verb's
    arguments.
  - Handler files don't import `main.zig`, and don't name their own path
    in the tree.
- **A handler is thin.** It reads its arguments, calls domain code and
  writes the result. Rules, storage and anything a second verb could use
  live in domain modules, never in another handler file
  ([entry points are thin](../../shapes/README.md#rules-for-every-shape)).
- **Process resources come through the context.** `main` builds it and
  passes it to `run`. There's no global the handler reads, and no
  file-scope variable in `main.zig`.
- **Test a handler** by parsing a real command line with `cli.parse` and
  calling its `run` with a test context, as in
  `etcli-zig:examples/organized/main.zig` ("a handler runs on a real parse
  result and a test context").

Good, etcli's `examples/organized/`:
- `handlers/items/add.zig:8` declares `cmd`, and `handlers/items/add.zig:20`
  its `run`.
- `main.zig:54` (`runCommand`) calls it, and `main.zig:68` (`run`) parses
  and prints help and errors.
- `docs/guides/organizing-a-cli.md` explains the example.

*Check:* review (`zig:cli-handler-file`).
*Detect:* judgement: every file under a Zig program's `handlers/`.
Examples: good `etcli-zig:examples/organized/handlers/items/add.zig:8`.

## Sources

- The owner decided on 2026-12-09 that every first-party Zig CLI parses its
  arguments with etcli, and on its layout: `main.zig` holds the
  configuration, builds the tree and runs it; with only a couple of verbs
  everything may stay there; as the program grows, each verb or group of
  verbs of one domain gets a file in `handlers/<domain>/` that defines the
  verb, its arguments and its handler, and `main.zig` or a helper builds the
  tree. The same day the owner set the limit at three verbs.
- The handler-file exports (`cmd` without `.run`, and `run(ctx, args)`),
  `handlers.zig` and the testing pattern come from etcli's
  `examples/organized/`, which `zig build test` in etcli-zig builds and
  runs. The owner confirmed this layout on 2026-12-09, while specifying
  Planar's refactor, the first program to follow this page.
- Parse mode for programs with handler files is the owner's decision of
  2026-12-09: the context belongs to the program, and the library has no
  reason to carry it. Programs parse with `cli.parse` and call their
  handlers themselves. etcli exports `cli.writeHelp` for the help this
  needs
  ([etcli-zig#20](https://github.com/locusipse/etcli-zig/pull/20)). It
  replaces the file-scope context variable this page used to accept as a
  known gap.
- The thin-handler and context rules apply the
  [rules for every shape](../../shapes/README.md#rules-for-every-shape).
- The `*Detect:*` lines use the
  [proposed format](../../general/standards.md#how-a-rule-says-where-it-is-broken).
- Planar's `native/main.zig` at `de50b62` is the example that breaks the
  rules. It was written before them.
