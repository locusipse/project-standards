# Dependencies: vendor/ and extern/

Where a repository keeps the source code it builds but does not write
itself. There are two kinds, each with its own directory at the
repository root:

- **Third-party code** is code from outside the organization, such as
  SQLite, Catch2 or zstd. It goes in `vendor/`.
- **First-party dependencies** are other repositories of the same
  organization, such as a shared command-line parsing library. They go in
  `extern/`.

These rules hold in every language. The language guides say how each
build system reads the two directories.

## vendor/: third-party code, committed

### deps:vendor — third-party code is committed under `vendor/`, pinned and unedited

- Third-party source is committed under `vendor/<name>/`, or under the
  language's source root where its guide says so (for example
  `native/vendor/` when the source root is `native/`). It is pinned to a
  release, by version and archive hash, as the language guide says. The C++
  form is CPM's committed source cache
  ([cmake](../cpp/docs/cmake.md#source-caches-and-reproducibility)).
- Vendored code is never edited in place. An update replaces it with a
  later release in its own change.
- Linters and formatters skip `vendor/`.

Why: committed, pinned source builds the same everywhere without the
network, and an unedited copy can be replaced by the next release without
losing local changes.

Good:

```text
vendor/
  sqlite/          # 3.46.1, archive sha256 recorded in vendor/README.md
    sqlite3.c
    sqlite3.h
```

Bad:

```text
vendor/
  sqlite/
    sqlite3.c      # patched by hand to add a busy-timeout default
  cli-args/        # our own library, copied in
```

*Status:* decided
*Check:* review (`deps:vendor`).
*Detect:* search: first-party code under a vendor directory, that is, a
`vendor/` or `*/vendor/` entry named like a repository in the list of
repositories the organization's tooling keeps, or holding a file with the
organization's SPDX header or a URL under the organization's GitHub
account.

## extern/: first-party dependencies, as submodules

### deps:extern — first-party dependencies are `extern/` submodules

- A repository that builds another of the organization's repositories adds
  it as a git submodule at `extern/<repository>`. It never copies that code
  into the tree, and never fetches it into an ignored cache.
- The submodule URL is relative, `../<repository>.git`, so it resolves
  from the consumer's own remote, over SSH or HTTPS, private or public.
- The submodule commit is the pin. It points at a tag, or at a commit on
  the dependency's default branch while a tag is pending. A pin never
  points at an unmerged branch.
- A pin moves in its own change, which says what the new pin brings and
  what was run. Where the consumer records its pin in a document, such as
  a `docs/<dependency>.md`, the pointer and that document move together.
- Nothing under `extern/` is edited in the consumer. A fix goes to the
  dependency's own repository first, and the consumer then moves its pin.
- The build reads the dependency from `extern/` and nowhere else. If the
  submodule isn't checked out, the build fails and says to run
  `git submodule update --init`. It never falls back to a network fetch or
  a copy on the machine.
- Linters and formatters skip `extern/`. Every workflow that builds checks
  out submodules.

Why: a submodule pins an exact commit of code we control, keeps its history,
and moves with a one-line change review can see
([why submodules](#why-submodules-for-our-own-code)).

Good:

```ini
[submodule "extern/cli-args"]
	path = extern/cli-args
	url = ../cli-args.git
```

Bad:

```ini
[submodule "deps/cli-args"]
	path = deps/cli-args
	url = https://github.com/example-org/cli-args.git
```

*Status:* decided
*Check:* review (`deps:extern`).
*Detect:* search: `.gitmodules` entries whose `path` is not under
`extern/` or whose `url` is not `../<repository>.git`, plus build files
that name one of the organization's repositories by URL (the
organization's GitHub URL in `build.zig.zon`, `CMakeLists.txt`,
`cmake/**`, `Makefile`), then judgement: is it a first-party dependency
the build reads?

## Why submodules for our own code

We control both ends. A submodule pins an exact commit and keeps the
dependency's history and authorship. It moves with a one-line pointer
change that review can see, and it lets a developer work on the
dependency in place. Copying our own code into `vendor/` gives a second
copy to keep in sync and loses that history. An ignored cache leaves the
pin out of the repository.

This applies to consumers of a repository, not to the organization's
tooling, which lists the repositories it works across instead of pinning
them.
