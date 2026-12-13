# Build and tooling

The toolchain, the build settings around it, and how the shared format, tidy
and Doxygen configurations are run. See [CMake conventions](cmake.md) for
build-file organization, target and module declarations, dependency scope,
test registration, generation, and installation.

## Toolchain policy

### cpp:llvm-toolchain — C++26 with one coherent Clang/LLVM and libc++ installation

Use C++26, Clang/LLVM, libc++, CMake, and Ninja. Select a coherent
installation: compiler, standard-library headers and libraries, module
metadata, formatter, and tidy must agree. The platform baseline is macOS and
Linux.

Why: module artifacts, formatter output and tidy results differ between
LLVM versions; mixing them breaks builds and checks.

Good:

```cmake
# cmake/llvm-toolchain.cmake
set(LLVM_ROOT "$ENV{LLVM_ROOT}" CACHE PATH "Selected LLVM installation")
set(CMAKE_CXX_COMPILER "${LLVM_ROOT}/bin/clang++")
set(CMAKE_CXX_FLAGS_INIT "-stdlib=libc++")
set(SAMPLE_CLANG_FORMAT "${LLVM_ROOT}/bin/clang-format")
```

Bad:

```cmake
set(CMAKE_CXX_COMPILER g++)
find_program(SAMPLE_CLANG_FORMAT clang-format)   # whichever is first on PATH
```

*Status:* decided
*Check:* review.

### cpp:toolchain-versions — record the validated versions and resolve paths from the selected installation

Record the versions a project actually validates. Recheck module support and
formatter output on upgrades. CMake experimental gate identifiers belong in
the consuming build's version table; copying one UUID forever is
insufficient. Resolve libc++ module metadata and runtime paths from the
selected installation instead of hardcoding a particular package-manager
prefix. A pinned LLVM means a selected coherent installation with a checked
minimum major version, not necessarily an exact patch version.

Why: an unrecorded version cannot be reproduced, and a hardcoded prefix
works on one machine only.

Good:

```cmake
if(CMAKE_CXX_COMPILER_VERSION VERSION_LESS 23)
  message(FATAL_ERROR "LLVM 23 or newer required; found ${CMAKE_CXX_COMPILER_VERSION}")
endif()
set(LIBCXX_MODULES_JSON "${LLVM_ROOT}/lib/libc++.modules.json")
```

Bad:

```cmake
set(LIBCXX_MODULES_JSON "/opt/homebrew/opt/llvm/lib/c++/libc++.modules.json")
```

*Status:* decided
*Check:* review.

## Build organization

The CMake guide holds the preset, target and scope rules
(`cpp:cmake-presets`, `cpp:target-helpers`, `cpp:first-party-policy-scope`).
The rules below cover what the build must guarantee around them.

### cpp:out-of-source-builds — builds go in `build/<preset>/`; in-source builds are rejected

Reject in-source builds; use `build/<preset>/`.

Why: build products in the source tree get committed and confuse globbing
and search.

Good:

```cmake
if(CMAKE_SOURCE_DIR STREQUAL CMAKE_BINARY_DIR)
  message(FATAL_ERROR "In-source builds are not supported; use cmake --preset debug")
endif()
```

Bad:

```sh
cmake . && make
```

*Status:* decided
*Check:* review.

### cpp:gitignore — build trees and per-machine files stay out of git

Copy the entries of [.gitignore](../.gitignore) into the repository's
`.gitignore`: object files, libraries and executables, the build tree, and
the files CMake, CTest and clangd write for one machine. Add the general entries
([`git:no-generated-files`](../../general/git.md)) and your own output
paths.

Why: a build tree and a `compile_commands.json` hold absolute paths of one
machine and change on every configure.

Good:

```gitignore
*.o
*.a
/build/
CMakeUserPresets.json
compile_commands.json
Testing/
```

Bad: `git status` lists `compile_commands.json` and `Testing/` as untracked
after a test run.

*Status:* decided
*Check:* a repository check: the repository fails when a probe path for each
entry of [.gitignore](../.gitignore) is not ignored there (`cpp:gitignore`).
A repository uses C++ when it tracks a `*.cpp`, `*.cppm`, `*.cc`, `*.c`,
`*.h` or `*.hpp` file outside `vendor/` and `extern/`.

### cpp:compile-commands — export `compile_commands.json` and build modules before tidy

Export `compile_commands.json`. Build module artifacts before clang-tidy: a
compilation database alone does not materialize imported modules.

Why: tidy cannot parse a translation unit whose imported modules have not
been built.

Good:

```sh
cmake --preset debug
cmake --build --preset debug
clang-tidy -p build/debug src/libs/http/http.cpp
```

Bad:

```sh
cmake --preset debug
clang-tidy -p build/debug src/libs/http/http.cpp   # modules not built yet
```

*Status:* decided
*Check:* review.

### cpp:version-metadata-opt-in — live Git version metadata is opt-in for install builds

Keep live Git SHA/dirty metadata opt-in for install builds. Routine commits
should not invalidate the module graph merely to change version text.

Why: a version string that changes on every commit rebuilds every module
that imports it.

Good:

```cmake
option(SAMPLE_EMBED_GIT_VERSION "Embed the Git commit in install builds" OFF)
```

Bad:

```cmake
execute_process(COMMAND git describe --dirty OUTPUT_VARIABLE SAMPLE_VERSION)
configure_file(version.cppm.in version.cppm)   # changes on every commit
```

*Status:* decided
*Check:* review.

### cpp:null-build — a no-change build does no work

A no-change build should perform no work. Never build concurrently in the
same build directory; investigate repeated full rebuilds as a defect.

Why: a build that always does work hides real dependency errors and wastes
every iteration.

Good:

```sh
cmake --build --preset debug
cmake --build --preset debug   # ninja: no work to do.
```

Bad:

```sh
cmake --build --preset debug   # [1/212] ... every time, accepted as normal
```

*Status:* decided
*Check:* review.

### cpp:makefile-targets — a Makefile wraps the presets with fixed target names

Expose stable convenience commands through a Makefile wrapping CMake
presets: `build`, `test`, `test-all`, `fmt`, `fmt-check`, `cpp-lint`, and
`help`. The consuming project supplies these targets.

Why: the same command names work in every C++ project, for people and
agents alike.

Good:

```make
build:
	cmake --preset debug && cmake --build --preset debug
fmt-check:
	$(CLANG_FORMAT) --dry-run --Werror $(CPP_SOURCES)
```

Bad:

```make
compile:
	./scripts/do_build.sh
check_style:
	clang-format -i src/*.cpp
```

*Status:* decided
*Check:* review.

## Dependencies

Use CPM.cmake for C++ package management. The [CPM
guide](cmake.md#package-management-with-cpm) is the authoritative package
policy: central declarations, versioned archive URLs and SHA256 hashes, a
pinned CPM bootstrap, and builds from source. Third-party source caches are
committed under `vendor/`; first-party dependencies are submodules under
`extern/` ([dependencies](../../general/dependencies.md)). Document
platform-library exceptions and any network requirements.

## Integration

The [Doxygen and comments guide](comments.md) defines what to document and
how to write and validate comments with the shared lint profile.

The root [format](../.clang-format) and [tidy](../.clang-tidy) files define
the shared style settings. [Doxyfile.lint](../Doxyfile.lint) holds the
source-lint settings: recursive `src/` scanning, `.cppm` mapping to C++,
documentation warnings as errors, and `export=` preprocessing. HTML
generation remains enabled so Doxygen performs the documentation checks; its
output goes to the disposable `doxygen-lint-output/` directory. Other
unlisted options use the installed Doxygen defaults.

### cpp:llvm-tool-resolution — format and tidy come from the compiler's LLVM installation

Resolve `clang-format` and `clang-tidy` from the compiler installation or an
explicit override. Fail if missing; do not silently choose a different LLVM
from `PATH`.

Why: a formatter from another LLVM version rewrites code differently and
flips the format gate.

Good:

```make
CLANG_FORMAT ?= $(LLVM_ROOT)/bin/clang-format
ifeq ($(wildcard $(CLANG_FORMAT)),)
$(error clang-format not found at $(CLANG_FORMAT); set CLANG_FORMAT)
endif
```

Bad:

```make
CLANG_FORMAT := $(shell which clang-format || echo true)
```

*Status:* decided
*Check:* review.

### cpp:format-gate — the formatter runs as a `--dry-run --Werror` gate over all first-party C++

Run the formatter on first-party sources with `--dry-run --Werror` as a
gate; use `-i` for the explicit formatting command. Include `src/`,
`integration_tests/`, owned harness headers, and standalone C++ probes.
Exclude vendored code and generated outputs.

Why: a check that reformats instead of failing hides unformatted code from
review; a check that skips tests lets them drift.

Good:

```make
CPP_SOURCES := $(shell find src integration_tests probes -name '*.cpp' -o -name '*.cppm' -o -name '*.hpp')
fmt-check:
	$(CLANG_FORMAT) --dry-run --Werror $(CPP_SOURCES)
```

Bad:

```make
fmt-check:
	$(CLANG_FORMAT) -i $(shell find . -name '*.cpp')   # also rewrites vendor/
```

*Status:* decided
*Check:* review.

### cpp:tidy-advisory — clang-tidy checks naming against the build database and is advisory

Tidy enables only `readability-identifier-naming`; it is **advisory** and has
no `WarningsAsErrors` setting. The written style remains a review
requirement. Configure and build the chosen preset before running tidy with
`-p build/<preset>`. Tidy only sources represented by that build database,
including configured integration tests; standalone toolchain probes may need
separate handling. Keep advisory tidy separate from the required gate.

Why: the naming check accepts some names the style rejects and rejects none
the style needs to allow, so it informs review rather than deciding it.

Good:

```make
cpp-lint: build
	run-clang-tidy -p build/debug -quiet || true   # advisory
```

Bad:

```make
test-all: cpp-lint   # tidy failures block the gate
cpp-lint:
	clang-tidy -warnings-as-errors='*' src/**/*.cpp
```

*Status:* decided
*Check:* review.

### cpp:doc-lint-gate — `doxygen Doxyfile.lint` runs from the project root as a gate

Run `doxygen Doxyfile.lint` from the project root as a gate. Change `INPUT`
and exclusions if the project uses another source layout.

Why: the profile's paths are relative to the root, and a scan of the wrong
directory passes trivially.

Good:

```make
doc-lint:
	cd $(CURDIR) && doxygen Doxyfile.lint
```

Bad:

```make
doc-lint:
	cd src && -doxygen ../Doxyfile.lint
```

*Status:* decided
*Check:* review.

### cpp:full-gate — the full gate composes tests, discovery, format, doc lint and contract checks

Compose the project's full gate from tests, discovery checks, formatting,
documentation lint, and applicable contract checks, following the
[full-gate requirements](testing.md#gates-that-prove-work-ran).

Why: each check covers something the others miss; the gate is only
meaningful with all of them.

Good:

```make
test-all: fmt-check doc-lint test-discovery
	ctest --preset debug --output-on-failure
```

Bad:

```make
test-all:
	ctest --preset debug -LE integration
```

*Status:* decided
*Check:* review.

### cpp:worker-assert-lint — projects with concurrent tests add a check for assertions on worker threads

Add checks for Catch2 assertions reached from worker threads where
concurrent tests are used (`cpp:assert-on-test-thread` in
[testing](testing.md)). The three configs here do not implement that check
or the architecture checker; the project supplies both.

Why: the mistake is easy to make and hard to see in review, especially
through helper functions.

Good:

```make
test-all: fmt-check doc-lint thread-assert-lint
thread-assert-lint:
	python3 scripts/thread_assert_lint.py src integration_tests
```

Bad: a project starts worker threads in its tests and relies on review
alone to keep `REQUIRE` out of them.

*Status:* decided
*Check:* review.
