# Dependencies: vendor/ and extern/

Where a repository keeps the source code it builds but does not write
itself. There are two kinds, each with its own directory at the
repository root:

- **Third-party code** is code from outside the organization, such as
  SQLite, Catch2 or zstd. It goes in `vendor/`.
- **First-party dependencies** are other locusipse repositories, such as
  centurion-engine or etcli-zig. They go in `extern/`.

These rules hold in every language. The language guides say how each
build system reads the two directories.

## vendor/: third-party code, committed

- Third-party source is committed under `vendor/<name>/`, or under the
  language's source root where its guide says so (Planar keeps SQLite in
  `native/vendor/`). It is pinned to a release, by version and archive
  hash, as the language guide says. The C++ form is CPM's committed source
  cache ([cmake](../cpp/docs/cmake.md#source-caches-and-reproducibility)).
- Vendored code is never edited in place. An update replaces it with a
  later release in its own change.
- Linters and formatters skip `vendor/`.

*Check:* review (`deps:vendor`).
*Detect:* search: first-party code under a vendor directory, that is, a
`vendor/` or `*/vendor/` entry named like a repository in the workspace's
`repos.txt`, or holding a file with a locusipse SPDX header or a
`github.com/locusipse/` URL. Examples: good `impulsor:vendor/zstd`.

## extern/: first-party dependencies, as submodules

- A repository that builds another locusipse repository's code adds it as
  a git submodule at `extern/<repository>`. It never copies that code into
  the tree, and never fetches it into an ignored cache.
- The submodule URL is relative, `../<repository>.git`, so it resolves
  from the consumer's own remote, over SSH or HTTPS, private or public.
- The submodule commit is the pin. It points at a tag, or at a commit on
  the dependency's default branch while a tag is pending. A pin never
  points at an unmerged branch.
- A pin moves in its own change, which says what the new pin brings and
  what was run. Where the consumer records its pin in a document, as
  impulsor and centurion do for centurion-engine (`docs/engine.md`), the
  pointer and that document move together.
- Nothing under `extern/` is edited in the consumer. A fix goes to the
  dependency's own repository first ("engine first" in the workspace guide),
  and the consumer then moves its pin.
- The build reads the dependency from `extern/` and nowhere else. If the
  submodule isn't checked out, the build fails and says to run
  `git submodule update --init`. It never falls back to a network fetch or
  a copy on the machine.
- Linters and formatters skip `extern/`. Every workflow that builds checks
  out submodules.

*Check:* review (`deps:extern`).
*Detect:* search: `.gitmodules` entries whose `path` is not under
`extern/` or whose `url` is not `../<repository>.git`, plus build files
that name a locusipse repository by URL (`github.com/locusipse/` in
`build.zig.zon`, `CMakeLists.txt`, `cmake/**`, `Makefile`), then
judgement: is it a first-party dependency the build reads? Examples: good
`impulsor:.gitmodules:1`.

## Why submodules for our own code

We control both ends. A submodule pins an exact commit and keeps the
dependency's history and authorship. It moves with a one-line pointer
change that review can see, and it lets a developer work on the
dependency in place. Copying our own code into `vendor/` gives a second
copy to keep in sync and loses that history. An ignored cache leaves the
pin out of the repository.

This applies to consumers of a repository, not to the workspace. The
workspace lists its member repositories instead of pinning them
([why not submodules](https://github.com/locusipse/workspace/blob/main/docs/why-not-submodules.md)).

## Sources

- The owner's decision of 2026-12-09, made while specifying Planar's move
  onto etcli-zig: `extern/` is reserved for locusipse repositories the
  organization controls, pinned by submodule; third-party code stays in
  `vendor/`; we don't vendor or commit our own repositories. The same
  decision made this a standard for every repository.
- Existing practice: centurion and impulsor pin centurion-engine (and
  centurion pins impulsor) as `extern/` submodules with relative URLs.
  centurion-engine, impulsor, etcli-cpp and Planar commit third-party code
  under `vendor/`.
- The rule replaces the C++ guide's ignored `external/` cache for
  first-party dependencies, which no repository used.
