# Go conventions

The first Go program is the tool that installs and updates the
organization's releases (owner's decision, 2026-12-10): one binary that
downloads, verifies, installs and updates them, fetched by a short
bootstrap script. No Go code exists in the organization yet, so this guide
was written before the code, from the Go project's own guidance and the
organization's shared rules. Every rule below is **proposed** until that
program's code confirms or changes it. The baseline is the latest stable
Go release (1.27 on 2026-12-10).

## Doctrine

- Use the standard library first. A third-party module enters only at a
  named boundary, with a reason in the pull request that adds it.
- Build static binaries: `CGO_ENABLED=0`, cross-compiled with `GOOS` and
  `GOARCH`, so one machine builds every platform without Docker.
- Errors are values. Wrap them with context (`fmt.Errorf("...: %w", err)`),
  test them with `errors.Is` and `errors.As`, and never `panic` for an
  expected failure.
- Fail closed. Refuse unclear input with a specific error; never treat a
  missing checksum, a skipped step or a partial download as success.
- Make changes on disk atomic: write to a temporary path beside the target,
  `fsync` it, then `os.Rename`. Undo what a failed step did.
- Bound every network and process call with a `context.Context` deadline.
- Keep `main` thin: it parses arguments, calls the program's packages,
  prints the result and returns the exit code.

## Layout

The command-line tool [shape](../shapes/README.md), with the layout the Go
project describes ([Organizing a Go module](https://go.dev/doc/modules/layout)):

```text
<repository>/
├── go.mod                    # module path, go and toolchain lines
├── go.sum                    # committed
├── cmd/<program>/main.go     # argument parsing, exit codes; nothing else
├── internal/<package>/       # the program's logic, one package per concern
│   ├── <file>.go
│   ├── <file>_test.go        # tests beside the code
│   └── testdata/             # fixtures the go tool ignores when building
└── vendor/                   # only when the module has dependencies
```

| Code | Place |
|---|---|
| Arguments, subcommands, exit codes | `cmd/<program>/` |
| Logic that can be tested without a process | `internal/<package>/` |
| A wrapper around a third-party module | its own `internal/` package |
| Fixtures | `testdata/` beside the test that reads them |

Nothing goes in `pkg/`: a program's packages are `internal/` until another
repository needs them.

## Style and comments

- Follow [Effective Go](https://go.dev/doc/effective_go) and
  [Go Code Review Comments](https://go.dev/wiki/CodeReviewComments).
- `gofmt` decides formatting. Names are short and mixed-caps; a package is
  named for what it provides, never `util` or `common`.
- Every exported identifier and every package has a doc comment
  ([Go Doc Comments](https://go.dev/doc/comment)), as the library shape asks.
- A command-line program follows the
  [CLI shape](../shapes/README.md#shape-specific-rules): documented exit
  codes, errors to stderr, results to stdout, and a JSON form for output
  that scripts read. Parse arguments with the standard `flag` package and a
  small subcommand table until a second Go program needs more.

## Build, dependencies and tooling

- `go.mod` names the exact compiler with a `toolchain` line, and the `go`
  line gives the minimum language version.
- Dependencies follow the [shared rule](../general/dependencies.md): a
  third-party module is committed with `go mod vendor`, so builds run
  offline; `go mod verify` runs in verification.
- Release builds use `-trimpath` and set the version with
  `-ldflags "-X main.version=<tag>"`, so the same tag builds the same bytes.
- Verification runs `gofmt -l .` (empty output), `go vet ./...`,
  [staticcheck](https://staticcheck.dev/) at a pinned version, and the tests.
  A `Makefile` names the whole gate as one target.

## Testing

- `go test -race -count=1 ./...` is the gate; `-count=1` stops cached
  results from standing in for a run.
- Table-driven tests with `t.Run` subtests; `t.TempDir()` for files.
- No test reaches the network: serve fixtures from `net/http/httptest`.
- Test the failure paths: an interrupted download, a wrong checksum, a
  full disk where it can be simulated, and what is left behind afterwards.
- A program is also verified as the built binary, run outside the source
  tree, as the [Zig guide](../zig/README.md#command-line-programs) proposes
  for standalone programs.

## Sources

The owner chose Go for the install tool on 2026-12-10, over Zig and Rust, for
its mature standard library for downloads and archives, simple cross-builds
and stable releases. The rules come from the Go documents linked above, the
organization's [shapes](../shapes/README.md) and
[dependencies](../general/dependencies.md), and the
[Python guide](../python/README.md)'s fail-closed and atomic-write rules.
They are revised from the install tool's code once it exists.
