# Go conventions

How we build, lay out, format, lint and test Go programs. This guide was
written before the code it governs, from the Go project's own guidance
and the shared rules here, so every rule is **proposed** until code
confirms or changes it. The baseline is the latest stable Go release.

## Doctrine

### go:stdlib-first — Use the standard library first

A third-party module enters only at a named boundary, wrapped in its own
`internal/` package, with a reason in the pull request that adds it.

Why: Go's standard library covers HTTP, archives, hashing and JSON; each
module added is code to review, vendor and update.

Good:

```go
import (
	"archive/tar"
	"compress/gzip"
	"crypto/sha256"
	"net/http"
)
```

Bad:

```go
import (
	"github.com/example/easyhttp"   // wraps net/http, adds nothing needed
	"github.com/example/sha256util" // crypto/sha256 already does this
)
```

*Status:* proposed
*Check:* review.
*Detect:* search: `require` lines in `go.mod`, then judgement: each module is
wrapped in one `internal/` package and has a stated reason.

### go:static-build — Build static binaries by cross-compiling

Release binaries build with `CGO_ENABLED=0`, cross-compiled with `GOOS`
and `GOARCH`, so one machine builds every platform without containers.

Why: a static binary runs on any machine of its platform with nothing
else installed, and one host can build every release.

Good:

```sh
for p in darwin/arm64 linux/amd64 linux/arm64; do
  CGO_ENABLED=0 GOOS=${p%/*} GOARCH=${p#*/} \
    go build -trimpath -o "dist/fetcher-${p%/*}-${p#*/}" ./cmd/fetcher
done
```

Bad:

```sh
go build ./cmd/fetcher   # cgo on, linked against this host's libc only
```

*Status:* proposed
*Check:* review.
*Detect:* search: `go build` lines without `CGO_ENABLED=0` in `Makefile` and
release scripts.
*Applies:* cli, test-harness, service

### go:errors-wrapped — Errors are values, wrapped with context

Wrap an error with what was being done (`fmt.Errorf("...: %w", err)`),
test it with `errors.Is` and `errors.As`, and never `panic` for a failure
that can be expected.

Why: a wrapped error says where it failed and still lets the caller test
its cause; a panic turns a user's bad input into a crash.

Good:

```go
f, err := os.Open(path)
if err != nil {
	return fmt.Errorf("open manifest %s: %w", path, err)
}
```

Bad:

```go
f, err := os.Open(path)
if err != nil {
	panic(err)
}
```

*Status:* proposed
*Check:* a lint (`go:errors-wrapped`) for unchecked errors; review for the rest.

### go:fail-closed — Refuse unclear input; never count a partial step as done

Refuse unclear input with a specific error. A missing checksum, a skipped
step or a partial download is a failure, never a success.

Why: a program that guesses past a missing check installs what it has not
verified.

Good:

```go
want, ok := sums[name]
if !ok {
	return fmt.Errorf("no checksum for %s: refusing to install", name)
}
```

Bad:

```go
if want, ok := sums[name]; ok && got != want {
	return errMismatch
}
// no checksum listed: installs anyway
```

*Status:* proposed
*Check:* review.

### go:atomic-write — Changes on disk are atomic and undone on failure

Write to a temporary path beside the target, `Sync` it, then `os.Rename`
it into place. Undo what a failed step did.

Why: a rename on the same file system is atomic, so a reader sees the old
file or the new one, never half of one.

Good:

```go
tmp, err := os.CreateTemp(filepath.Dir(dst), ".partial-*")
// write, then:
if err := tmp.Sync(); err != nil { ... }
if err := tmp.Close(); err != nil { ... }
return os.Rename(tmp.Name(), dst)
```

Bad:

```go
return os.WriteFile(dst, data, 0o755) // a crash leaves a truncated binary
```

*Status:* proposed
*Check:* review.

### go:context-deadline — Every network and process call has a deadline

Pass a `context.Context` with a deadline to every network request and
every child process.

Why: a call with no deadline can hang the program forever on a stalled
connection.

Good:

```go
ctx, cancel := context.WithTimeout(ctx, 30*time.Second)
defer cancel()
req, err := http.NewRequestWithContext(ctx, http.MethodGet, url, nil)
```

Bad:

```go
resp, err := http.Get(url) // no deadline
```

*Status:* proposed
*Check:* a lint (`go:context-deadline`) for `http.Get` and `exec.Command`; review.

### go:thin-main — `main` parses, calls, prints and exits

`main` parses arguments, calls the program's packages, prints the result
and returns the exit code. It holds no logic of its own.

Why: logic in `internal/` can be tested without starting a process.

Good:

```go
func main() {
	os.Exit(cli.Run(os.Args[1:], os.Stdout, os.Stderr))
}
```

Bad:

```go
func main() {
	resp, _ := http.Get(os.Args[1])
	// 200 lines of download, verify and install
}
```

*Status:* proposed
*Check:* review.
*Detect:* judgement: every `cmd/*/main.go`.
*Applies:* cli, test-harness

## Layout

### go:layout — `cmd/<program>/` for entry points, `internal/` for the rest

Follow the [command-line tool shape](../shapes/README.md) and the Go
project's [module layout](https://go.dev/doc/modules/layout). Put
arguments, subcommands and exit codes in `cmd/<program>/`, logic in
`internal/<package>/`, one package per concern, tests beside the code and
fixtures in `testdata/`. Nothing goes in `pkg/`: packages stay `internal/`
until another module needs them.

Why: `internal/` keeps the program's packages private, so they can change
without breaking anyone.

Good:

```text
fetcher/
├── go.mod
├── go.sum
├── cmd/fetcher/main.go
└── internal/
    ├── manifest/
    │   ├── manifest.go
    │   ├── manifest_test.go
    │   └── testdata/
    └── install/
```

Bad:

```text
fetcher/
├── main.go          # everything here
├── pkg/util/        # public, named for nothing
└── tests/           # far from the code
```

*Status:* proposed
*Check:* review.
*Detect:* search: `^package main$` in `**/*.go` outside `cmd/*/`.

## Style and comments

### go:gofmt — `gofmt` decides formatting

Format with `gofmt`; `gofmt -l .` prints nothing. Follow
[Effective Go](https://go.dev/doc/effective_go) and
[Go Code Review Comments](https://go.dev/wiki/CodeReviewComments).

Why: one formatter ends every argument about layout.

Good:

```sh
$ gofmt -l .
$
```

Bad:

```sh
$ gofmt -l .
internal/install/install.go
```

*Status:* proposed
*Check:* a lint (`go:gofmt`).

### go:package-names — A package is named for what it provides

Names are short and mixed-caps. A package is named for what it provides,
never `util`, `common` or `helpers`.

Why: the package name is part of every call (`manifest.Parse`), so it
must say what the package is for.

Good:

```go
package manifest

func Parse(r io.Reader) (Manifest, error)
```

Bad:

```go
package util

func ParseManifestFromReader(r io.Reader) (Manifest, error)
```

*Status:* proposed
*Check:* review.

### go:doc-comments — Every package and exported identifier has a doc comment

Write doc comments as the [Go Doc Comments](https://go.dev/doc/comment)
guide describes, starting with the identifier's name.

Why: `go doc` and generated references show only these comments.

Good:

```go
// Package manifest reads release manifests.
package manifest

// Parse reads a manifest and checks its schema version.
func Parse(r io.Reader) (Manifest, error)
```

Bad:

```go
package manifest

func Parse(r io.Reader) (Manifest, error)
```

*Status:* proposed
*Check:* a lint (`go:doc-comments`).

### go:cli-contract — A command-line program keeps the CLI shape's contract

Document exit codes, write errors to stderr and results to stdout, and
offer a JSON form for output that scripts read, as the
[CLI shape](../shapes/README.md) asks. Parse arguments with the standard
`flag` package and a small subcommand table until a program needs more.

Why: scripts depend on exit codes and on stdout holding only results.

Good:

```go
if err != nil {
	fmt.Fprintln(stderr, "fetcher:", err)
	return 2 // documented: 2 = verification failed
}
```

Bad:

```go
if err != nil {
	fmt.Println("error:", err) // on stdout, mixed with results
	return 1                   // every failure the same code
}
```

*Status:* proposed
*Check:* review.
*Applies:* cli, test-harness

## Build, dependencies and tooling

### go:toolchain-pin — `go.mod` pins the exact toolchain

The `go` line gives the minimum language version, and a `toolchain` line
names the exact compiler.

Why: the same source and the same compiler build the same binary.

Good:

```text
module example.com/fetcher

go 1.27
toolchain go1.27.2
```

Bad:

```text
module example.com/fetcher

go 1.27
```

*Status:* proposed
*Check:* review.
*Detect:* search: `go.mod` files with no `^toolchain go\d+\.\d+\.\d+$` line.

### go:vendor — Third-party modules are vendored

A third-party module is committed with `go mod vendor`, following the
[dependencies rule](../general/dependencies.md), so builds run offline.
`go mod verify` runs in verification.

Why: a build that fetches can fail or change without a commit.

Good:

```sh
$ go mod vendor && git add vendor/ go.mod go.sum
$ go build -mod=vendor ./...
```

Bad:

```sh
$ echo vendor/ >> .gitignore   # every build fetches from the network
```

*Status:* proposed
*Check:* review.
*Detect:* search: directories with a `go.mod` that has a `require` line and no
`vendor/modules.txt`.

### go:reproducible-release — Release builds are reproducible

Release builds use `-trimpath` and set the version with
`-ldflags "-X main.version=<tag>"`.

Why: the same tag then builds the same bytes on any machine, so a
published checksum can be rebuilt and compared.

Good:

```sh
go build -trimpath -ldflags "-X main.version=v1.4.0" -o dist/fetcher ./cmd/fetcher
```

Bad:

```sh
go build -o dist/fetcher ./cmd/fetcher   # embeds local paths, no version
```

*Status:* proposed
*Check:* review.
*Applies:* cli, test-harness, service

### go:gate — One target runs the whole gate

A `Makefile` target runs `gofmt -l .` (empty output), `go vet ./...`,
[staticcheck](https://staticcheck.dev/) at a pinned version, and the
tests.

Why: one command gives the same answer on every machine.

Good:

```make
check:
	test -z "$$(gofmt -l .)"
	go vet ./...
	go run honnef.co/go/tools/cmd/staticcheck@2026.1 ./...
	go test -race -count=1 ./...
```

Bad:

```make
check:
	go build ./...
```

*Status:* proposed
*Check:* review.

### go:gitignore — built programs, test binaries and coverage stay out of git

Copy the entries of [.gitignore](.gitignore) into the repository's
`.gitignore`, with the general entries
([`git:no-generated-files`](../general/git.md)) and your own output paths.
This rule is decided, unlike the rest of this guide.

Why: `dist/`, test binaries and coverage profiles are rewritten by every
build and test run.

Good:

```gitignore
/dist/
*.test
*.out
```

Bad: `git status` lists `dist/fetcher` as untracked after a build.

*Status:* decided
*Check:* a repository check: the repository fails when a probe path for each
entry of [.gitignore](.gitignore) is not ignored there (`go:gitignore`). A
repository uses Go when it tracks a `*.go` file.

## Testing

### go:test-gate — Tests run with `-race -count=1`

`go test -race -count=1 ./...` is the gate.

Why: `-race` finds data races, and `-count=1` stops cached results from
standing in for a run.

Good:

```sh
go test -race -count=1 ./...
```

Bad:

```sh
go test ./...   # may print cached results
```

*Status:* proposed
*Check:* review.
*Detect:* search: `go test` lines without both `-race` and `-count=1` in
`Makefile`, `scripts/` and workflow files.

### go:table-tests — Table-driven tests with subtests and temporary directories

Write table-driven tests with `t.Run` subtests, and use `t.TempDir()` for
files.

Why: one table shows every case, and each case reports by name.

Good:

```go
for _, tc := range []struct{ name, in string; ok bool }{
	{"valid", "v1.2.3", true},
	{"no prefix", "1.2.3", false},
} {
	t.Run(tc.name, func(t *testing.T) { ... })
}
```

Bad:

```go
func TestParse1(t *testing.T) { ... }
func TestParse2(t *testing.T) { ... }
```

*Status:* proposed
*Check:* review.

### go:no-network-tests — No test reaches the network

Serve fixtures from `net/http/httptest`.

Why: a test that reaches the network fails when the network does, and
tests what someone else's server returns today.

Good:

```go
srv := httptest.NewServer(http.FileServer(http.Dir("testdata")))
defer srv.Close()
```

Bad:

```go
resp, err := http.Get("https://releases.example.com/latest.json")
```

*Status:* proposed
*Check:* review.
*Detect:* search: `http\.(Get|Post|Head)\(|net\.Dial|net\.Lookup` in
`**/*_test.go`, then judgement: the target is not an `httptest` server.

### go:failure-path-tests — Test the failure paths and what they leave behind

Test an interrupted download, a wrong checksum, a full disk where it can
be simulated, and what is left on disk afterwards.

Why: the failure paths are where a program that changes the disk does
harm.

Good:

```go
t.Run("wrong checksum leaves nothing", func(t *testing.T) {
	err := install(ctx, badSumServer.URL, dir)
	if !errors.Is(err, ErrChecksum) { t.Fatal(err) }
	assertEmpty(t, dir)
})
```

Bad:

```go
func TestInstall(t *testing.T) { /* happy path only */ }
```

*Status:* proposed
*Check:* review.

### go:binary-test — The built binary is tested outside the source tree

Run the built binary from a temporary directory outside the source tree,
as a user would.

Why: a test inside the tree can pass on files the shipped binary never
has.

Good:

```go
bin := filepath.Join(t.TempDir(), "fetcher")
exec.Command("go", "build", "-o", bin, "./cmd/fetcher").Run()
out, err := exec.CommandContext(ctx, bin, "--version").Output()
```

Bad:

```sh
go run ./cmd/fetcher --version   # from the repository root only
```

*Status:* proposed
*Check:* review.
*Applies:* cli, test-harness
