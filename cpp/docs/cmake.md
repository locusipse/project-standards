# CMake conventions

CMake owns the build graph: targets, dependencies, generated sources, tests,
and installation. Presets select supported configurations, and the Makefile
provides entry points that invoke them. Examples describe a consuming
project's build; this directory supplies no CMake scaffold or target helpers.

## File organization

```text
CMakeLists.txt                      # project setup and composition
CMakePresets.json                   # shared configure/build/test presets
cmake/
├── CPM.cmake                       # pinned package-manager script
├── llvm-toolchain.cmake            # compiler and libc++ selection
├── dependencies.cmake              # pinned application dependencies
├── targets.cmake                   # first-party target helpers and policy
└── architecture.cmake              # dependency-boundary checks
src/
├── CMakeLists.txt                  # compose libraries, domains, executables
├── libs/<library>/CMakeLists.txt
├── <domain>/CMakeLists.txt
├── cmds/<command>/CMakeLists.txt
├── services/<service>/CMakeLists.txt
└── tools/<tool>/CMakeLists.txt      # when development tools are present
integration_tests/
├── CMakeLists.txt                  # compose integration suites
└── <domain>/CMakeLists.txt
```

Helper filenames are descriptive; split them further when their
responsibilities warrant it.

### cpp:cmake-layout — each directory declares its own targets; the root only composes

Each directory declares its own targets or composes child directories with
`add_subdirectory()`. Keep the root file small and do not collect every
source file into one global list. The root establishes the supported CMake
version and policies, rejects in-source builds, enables languages, loads
dependency and target helpers, enables testing, adds source and
integration-test directories, then validates the completed architecture
graph. Include optional directories only when the corresponding feature is
enabled.

Why: targets declared next to their sources are found and reviewed with
them, and a fixed root order makes the architecture check see every target.

Good:

```cmake
cmake_minimum_required(VERSION 4.3)
project(sample LANGUAGES CXX)
include(cmake/dependencies.cmake)
include(cmake/targets.cmake)
include(CTest)
add_subdirectory(src)
add_subdirectory(integration_tests)
sample_check_architecture()
```

Bad:

```cmake
cmake_minimum_required(VERSION 3.20)
project(sample)
file(GLOB_RECURSE ALL_SOURCES src/*.cpp src/*.cppm)
add_executable(sample ${ALL_SOURCES})
```

*Status:* decided
*Check:* review.

## Configure and presets

### cpp:cmake-configure — the root declares a tested minimum, the needed languages and the toolchain first

Declare a tested minimum with `cmake_minimum_required()`. Enable only
required languages in `project()`; include C when vendored C dependencies
require it. Select the toolchain before language detection. Where the chosen
CMake release requires it, enable its matching experimental `import std`
gate before `project()` enables C++. Keep the supported gate/version mapping
explicit.

Why: language detection reads the toolchain once, and an unknown CMake
version with a stale gate fails in confusing ways.

Good:

```cmake
cmake_minimum_required(VERSION 4.3)
set(CMAKE_TOOLCHAIN_FILE "${CMAKE_CURRENT_LIST_DIR}/cmake/llvm-toolchain.cmake")
include(cmake/import-std-gate.cmake)   # maps known CMake minors to gate IDs
project(sample LANGUAGES CXX)
```

Bad:

```cmake
cmake_minimum_required(VERSION 3.5)
project(sample LANGUAGES C CXX ASM)
set(CMAKE_CXX_COMPILER clang++)
```

*Status:* decided
*Check:* review.

### cpp:cmake-presets — a committed `CMakePresets.json` defines `debug` and `release`

Commit a `CMakePresets.json` with a hidden base preset specifying Ninja,
`build/${presetName}`, the toolchain file, and compilation-database export.
Derive `debug` and `release` configurations, with corresponding build and
test presets. Use Debug with first-party warnings-as-errors and
RelWithDebInfo for release. Keep developer-specific paths in an ignored
`CMakeUserPresets.json` or explicit cache overrides. A project's documented
routine works through those presets.
[CMake presets reference](https://cmake.org/cmake/help/latest/manual/cmake-presets.7.html).

Why: every developer and CI job configures the same way, and personal
paths stay out of the shared file.

Good:

```json
{
  "version": 6,
  "configurePresets": [
    { "name": "base", "hidden": true, "generator": "Ninja",
      "binaryDir": "build/${presetName}",
      "toolchainFile": "cmake/llvm-toolchain.cmake",
      "cacheVariables": { "CMAKE_EXPORT_COMPILE_COMMANDS": "ON" } },
    { "name": "debug", "inherits": "base",
      "cacheVariables": { "CMAKE_BUILD_TYPE": "Debug" } }
  ]
}
```

Bad:

```json
{
  "version": 6,
  "configurePresets": [
    { "name": "mine", "binaryDir": "/Users/someone/build",
      "toolchainFile": "/opt/llvm-23/toolchain.cmake" }
  ]
}
```

*Status:* decided
*Check:* review.

The documented routine:

```sh
cmake --preset debug
cmake --build --preset debug
ctest --preset debug --output-on-failure
```

### cpp:build-dir-hygiene — reconfigure on option changes, start fresh on toolchain changes, one build at a time

Reconfigure after changing preset options. Use a fresh build directory when
changing compiler or standard-library installations. Never run simultaneous
builds against the same build directory.

Why: a cache built for another toolchain or a concurrent build leaves
module artifacts that fail in misleading ways.

Good:

```sh
rm -rf build/debug
cmake --preset debug      # after switching LLVM installations
```

Bad:

```sh
cmake --build --preset debug &
cmake --build --preset debug --target sample_tests
```

*Status:* decided
*Check:* review.

## Target policy

### cpp:target-names — target names are project-prefixed `snake_case`

Use project-prefixed, `snake_case` target names that make ownership clear,
such as `sample_catalog`, `sample_cmd_catalog`, and
`sample_service_catalog`. The installed executable name can differ from its
internal target name.

Why: a prefixed name cannot collide with a dependency's target and shows
which layer owns it.

Good:

```cmake
add_executable(sample_cmd_catalog)
set_target_properties(sample_cmd_catalog PROPERTIES OUTPUT_NAME catalog)
```

Bad:

```cmake
add_executable(Catalog)
add_library(utils)
```

*Status:* decided
*Check:* review.

### cpp:target-helpers — project-owned functions create every first-party target and apply its policy

Centralize first-party target creation and policy in project-owned
functions. Those helpers register production targets for architecture
checks, keep test dependencies separate, and apply:

- C++26, required standard support, extensions disabled, and module
  scanning.
- `CXX_MODULE_STD` on first-party targets using `import std;`.
- First-party warning options and the selected warnings-as-errors policy.
- Output locations, test registration, and installation rules as applicable.

Prefer functions to macros so temporary variables remain locally scoped.

Why: one helper applies the policy the same way to every target, and none
is forgotten by the architecture check.

Good:

```cmake
function(sample_module name)
  add_library(${name})
  sample_apply_policy(${name})
  sample_register_architecture(${name})
endfunction()
```

Bad:

```cmake
macro(make_lib name)
  add_library(${name})
  set(flags -Wall)   # leaks into the caller's scope
endmacro()
```

*Status:* decided
*Check:* review.

### cpp:first-party-policy-scope — compiler policy is set per target and stays off third-party targets

Use `target_compile_options()`, `target_compile_definitions()`,
`target_include_directories()`, and `target_link_options()` for target
policy. Do not spread directory-global flags or link directories through the
tree. Toolchain-wide compiler and runtime selection belongs in the toolchain
file. First-party warning policy, warnings-as-errors and narrowly justified
diagnostic suppressions apply to first-party targets only; scope a
suppression, such as an embedding-related warning workaround, to the targets
that need it. Opt into `CXX_MODULE_STD` per first-party target, never
globally across vendored targets.

Why: global flags reach vendored code that the project does not maintain,
and turn its warnings into the project's errors.

Good:

```cmake
target_compile_options(sample_catalog PRIVATE -Wall -Wextra -Werror)
set_target_properties(sample_catalog PROPERTIES CXX_MODULE_STD ON)
```

Bad:

```cmake
add_compile_options(-Wall -Wextra -Werror)
set(CMAKE_CXX_MODULE_STD ON)
link_directories(/usr/local/lib)
```

*Status:* decided
*Check:* review.

### cpp:feature-options — feature switches are prefixed, documented options that fail loudly

Define feature switches with project-prefixed `option()` names and document
their defaults and effects. Fail configure with an actionable diagnostic when
an explicitly requested feature lacks a required dependency.

Why: a requested feature that silently turns itself off produces a build
that is not what was asked for.

Good:

```cmake
option(SAMPLE_WITH_TLS "Build HTTPS support (needs OpenSSL)" ON)
if(SAMPLE_WITH_TLS AND NOT TARGET OpenSSL::SSL)
  message(FATAL_ERROR "SAMPLE_WITH_TLS=ON but OpenSSL was not found; install it or pass -DSAMPLE_WITH_TLS=OFF")
endif()
```

Bad:

```cmake
option(TLS "" ON)
if(NOT TARGET OpenSSL::SSL)
  set(TLS OFF)
endif()
```

*Status:* decided
*Check:* review.

## Modules and source ownership

### cpp:module-file-sets — module interfaces are listed in a `CXX_MODULES` file set

List production interfaces and implementation sources explicitly. Register
module interfaces in a `CXX_MODULES` file set; keep implementation units
private. Public module interfaces use `PUBLIC` file-set visibility. CMake
manages their scanning and build ordering. Do not hand-maintain BMI paths or
compiler module build order. An interface-only C++ module can still produce
build artifacts; it is not necessarily a CMake `INTERFACE` library.
Standard-module support also requires the chosen toolchain and CMake gate;
setting the target property alone is insufficient.
[CMake source file sets](https://cmake.org/cmake/help/latest/command/target_sources.html),
[CMake standard-module configuration](https://cmake.org/cmake/help/latest/variable/CMAKE_CXX_MODULE_STD.html).

Why: CMake can order module builds only for interfaces it knows about.

Good (the body of a module helper after it created `sample_catalog`; the
helper also applies policy and registers the target):

```cmake
target_sources(sample_catalog
  PUBLIC
    FILE_SET CXX_MODULES
    BASE_DIRS "${CMAKE_CURRENT_SOURCE_DIR}"
    FILES catalog.cppm
  PRIVATE
    catalog.cpp)

set_target_properties(sample_catalog PROPERTIES
  CXX_STANDARD 26
  CXX_STANDARD_REQUIRED ON
  CXX_EXTENSIONS OFF
  CXX_SCAN_FOR_MODULES ON
  CXX_MODULE_STD ON)
```

Bad:

```cmake
add_library(sample_catalog catalog.cpp catalog.cppm)
target_compile_options(sample_catalog PRIVATE
  -fmodule-file=sample.http=${CMAKE_BINARY_DIR}/http.pcm)
```

*Status:* decided
*Check:* review.

### cpp:tests-out-of-production — `*.t.cpp` never enters a production target

Keep `*.t.cpp` out of production targets. A helper may discover colocated
tests with a narrow `CONFIGURE_DEPENDS` glob, provided discovery is verified
and never silently drops tests. Do not use recursive globs that mix
unrelated domains, production files, fixtures, and generated code into a
single target.

Why: test code in a production target ships test dependencies and test
entry points.

Good:

```cmake
file(GLOB tests CONFIGURE_DEPENDS "${CMAKE_CURRENT_SOURCE_DIR}/*.t.cpp")
sample_module_tests(sample_catalog ${tests})
```

Bad:

```cmake
file(GLOB_RECURSE srcs "${CMAKE_SOURCE_DIR}/src/*.cpp")
target_sources(sample_catalog PRIVATE ${srcs})
```

*Status:* decided
*Check:* review.

## Package management with CPM

### cpp:cpm — CPM.cmake acquires C++ packages, declared in one file

Use **CPM.cmake** for C++ package management. Keep package acquisition and
configuration in `cmake/dependencies.cmake`; individual libraries, commands,
and services consume the resulting CMake targets. CPM configures CMake-based
dependencies and makes their targets available to the build; it uses
FetchContent internally.
[CPM documentation](https://github.com/cpm-cmake/CPM.cmake#usage).

Why: one declaration file shows every dependency and its pin at a glance.

Good:

```cmake
# cmake/dependencies.cmake
CPMAddPackage(NAME fmt VERSION 11.0.2 URL "..." URL_HASH "SHA256=...")

# src/libs/log/CMakeLists.txt
target_link_libraries(sample_log PRIVATE fmt::fmt)
```

Bad:

```cmake
# src/libs/log/CMakeLists.txt
FetchContent_Declare(fmt GIT_REPOSITORY https://example.org/fmt.git GIT_TAG master)
FetchContent_MakeAvailable(fmt)
```

*Status:* decided
*Check:* review.

## Bootstrap and declarations

### cpp:cpm-pinned — the CPM script is committed and pinned by release and hash

Keep a pinned `cmake/CPM.cmake` in the repository. Record its release and
SHA256; if a bootstrap download is provided, it must use that exact release
and verify the hash. Do not download `latest` during routine configuration.

Why: the package manager is part of the build and needs the same pinning as
any dependency.

Good:

```cmake
# CPM.cmake v0.40.2, SHA256 <recorded hash>
file(DOWNLOAD
  "https://github.com/cpm-cmake/CPM.cmake/releases/download/v0.40.2/CPM.cmake"
  "${CPM_PATH}" EXPECTED_HASH SHA256=<recorded hash>)
```

Bad:

```cmake
file(DOWNLOAD
  "https://github.com/cpm-cmake/CPM.cmake/releases/latest/download/CPM.cmake"
  "${CPM_PATH}")
```

*Status:* decided
*Check:* review.

### cpp:cpm-archive-hash — every package is a versioned archive URL with a SHA256

Include CPM before declaring packages. Use one explicit `CPMAddPackage()`
block per application dependency, with a versioned archive URL and
`URL_HASH SHA256`. The URL and hash identify the accepted source bytes; a
version label alone is not sufficient. Do not use Git shorthand, branches,
or alternate package-manager paths for these dependencies.

Why: a hash fixes the exact bytes built; a tag or branch can move.

Good (placeholders to replace with verified values):

```cmake
set(CPM_SOURCE_CACHE "${PROJECT_SOURCE_DIR}/vendor" CACHE PATH
  "Committed third-party source cache")
include("${CMAKE_CURRENT_LIST_DIR}/CPM.cmake")

CPMAddPackage(
  NAME Example
  VERSION 1.2.3
  URL "https://codeload.github.com/owner/example/tar.gz/refs/tags/v1.2.3"
  URL_HASH "SHA256=<verified-archive-sha256>"
  OPTIONS
    "EXAMPLE_BUILD_TESTS OFF"
    "EXAMPLE_BUILD_EXAMPLES OFF")
```

Bad:

```cmake
CPMAddPackage("gh:owner/example@1.2.3")
CPMAddPackage(NAME other GIT_REPOSITORY https://example.org/other.git GIT_TAG main)
```

*Status:* decided
*Check:* review.

### cpp:dependency-options — package options are set deliberately and first-party settings stay off dependencies

Set package-specific options deliberately, particularly upstream tests,
examples, tools, and installation behavior. Keep first-party warnings and
module settings out of dependency targets. For packages without a usable
CMake build, use `DOWNLOAD_ONLY YES` and define a small target wrapper over
the acquired sources; CPM exposes `<name>_SOURCE_DIR` for this purpose.
[CPM package arguments](https://github.com/cpm-cmake/CPM.cmake#usage).

Why: upstream defaults build and install things the project does not need,
and first-party policy breaks code the project does not own.

Good:

```cmake
CPMAddPackage(NAME minilib VERSION 2.0.0 URL "..." URL_HASH "SHA256=..." DOWNLOAD_ONLY YES)
add_library(sample_minilib STATIC "${minilib_SOURCE_DIR}/minilib.c")
target_include_directories(sample_minilib SYSTEM PUBLIC "${minilib_SOURCE_DIR}")
```

Bad:

```cmake
CPMAddPackage(NAME minilib VERSION 2.0.0 URL "..." URL_HASH "SHA256=...")
target_compile_options(minilib PRIVATE -Werror)
```

*Status:* decided
*Check:* review.

## Source caches and reproducibility

### cpp:vendor-cache — third-party sources are committed under `vendor/` and built from source

Use the committed `vendor/` cache for third-party sources and build them
from source. Configure `CPM_SOURCE_CACHE` before package acquisition. It
caches source trees; it does not replace each preset's build artifacts.
[CPM source caching](https://github.com/cpm-cmake/CPM.cmake#cpm_source_cache).

Why: a committed cache builds offline and keeps the accepted sources in
review.

Good:

```cmake
set(CPM_SOURCE_CACHE "${PROJECT_SOURCE_DIR}/vendor" CACHE PATH "Committed source cache")
include(cmake/CPM.cmake)
```

Bad:

```cmake
include(cmake/CPM.cmake)
set(CPM_SOURCE_CACHE "$ENV{HOME}/.cache/cpm")
```

*Status:* decided
*Check:* review.

### cpp:extern-submodules — first-party dependencies are submodules under `extern/`

First-party dependencies (the organization's other repositories) are git
submodules under `extern/`, never fetched into an ignored cache
([dependencies](../../general/dependencies.md#extern-first-party-dependencies-as-submodules)).
Add them with `add_subdirectory(extern/<repository>)` or CPM's `SOURCE_DIR`
pointing there. Document any first-configure network or credential
requirements. Validate offline claims from a fresh build directory using only
the committed sources, rather than relying on a developer's populated cache.

Why: a submodule pins the exact first-party commit in the consumer's
history.

Good:

```cmake
add_subdirectory(extern/core-lib)
target_link_libraries(sample_catalog PRIVATE core_lib)
```

Bad:

```cmake
CPMAddPackage(NAME core-lib GIT_REPOSITORY git@example.org:org/core-lib.git GIT_TAG main)
```

*Status:* decided
*Check:* review.

### cpp:no-local-packages — CPM never substitutes locally installed packages

Keep local package substitution out of supported reproducible builds. CPM's
`CPM_USE_LOCAL_PACKAGES` can try `find_package` before fetching sources;
leave it disabled. Declare necessary platform-library exceptions explicitly.
[CPM local-package option](https://github.com/cpm-cmake/CPM.cmake#cpm_use_local_packages).

Why: whatever happens to be installed on a machine would otherwise decide
what the build links.

Good:

```cmake
set(CPM_USE_LOCAL_PACKAGES OFF)
# Platform exception: the system TLS library, found with find_package(OpenSSL).
```

Bad:

```cmake
set(CPM_USE_LOCAL_PACKAGES ON)
```

*Status:* decided
*Check:* review.

## Consumption and updates

### cpp:dependency-consumption — one first-party module owns each dependency's integration

Link the dependency's exported target to the first-party module that owns
its integration, using the appropriate [scope](#dependency-scope). Keep
dependency details behind that module's API. Do not repeat package
declarations in consuming directories or edit cached source trees by hand to
fix integration issues.

Why: a dependency used in one place can be upgraded or replaced in one
place.

Good:

```cmake
# src/libs/http/CMakeLists.txt; other modules import project.http
target_link_libraries(sample_http PRIVATE CURL::libcurl)
```

Bad:

```cmake
# src/catalog/CMakeLists.txt and src/cmds/fetch/CMakeLists.txt
CPMAddPackage(NAME curl ...)
target_link_libraries(sample_catalog PRIVATE CURL::libcurl)
```

*Status:* decided
*Check:* review.

### cpp:dependency-updates — an update changes URL, version and hash together and is rebuilt fresh

For an update, change the release URL, version metadata, and verified hash
together; update the committed source cache for third-party packages.
Refresh ignored first-party caches without committing them. Review upstream
build-option and API changes, preserve required license files, then
configure a fresh build and run the affected tests. Review transitive
dependencies too: an upstream download or system-package fallback must not
silently evade the acquisition policy. Update CPM itself deliberately and
verify the build with its new pin.

Why: a partial update builds bytes no one reviewed, and a warm cache hides
a broken pin.

Good: one commit moves `VERSION`, `URL` and `URL_HASH` to 1.3.0, refreshes
`vendor/`, keeps the license file, and records a fresh `cmake --preset
debug` and test run.

Bad: a commit bumps `VERSION` to 1.3.0, leaves the 1.2.3 URL and hash, and
is tested only in an existing build directory.

*Status:* decided
*Check:* review.

## Dependency scope

| Scope | Intent |
|---|---|
| `PRIVATE` | Needed by this target's implementation |
| `PUBLIC` | Needed by this target and its consumers |
| `INTERFACE` | Required by consumers, not by this target's own compilation/linking |

### cpp:link-scope — link targets, with the scope the API requires

Link to targets, rather than hardcoded archive paths or global linker search
paths. Declare application dependencies centrally under the [dependency
acquisition policy](tooling.md#dependencies). Choose scope according to the
usage requirements of the API, rather than making every dependency public to
fix a build error. A private static-library dependency can still be needed
at the final link; `PRIVATE` is not a promise that the dependency disappears
from the final executable.
[CMake link dependency semantics](https://cmake.org/cmake/help/latest/command/target_link_libraries.html).

Why: targets carry their include paths and usage requirements; scope keeps
consumers from depending on another module's internals.

Good:

```cmake
target_link_libraries(sample_http PRIVATE CURL::libcurl)
```

Bad:

```cmake
target_link_libraries(sample_http PUBLIC /opt/local/lib/libcurl.a)
```

*Status:* decided
*Check:* review.

### cpp:test-dependency-scope — test dependencies stay on test targets; the production graph is validated without them

Keep test dependencies on test targets. Validate command, service, domain,
and library boundaries after all relevant targets exist. Check cycles and
both direct and propagated production edges. Test targets may compose
modules across those boundaries; production targets must never depend on
test targets or test support. An architecture checker must account for
conditional edges or reject forms it cannot evaluate reliably.

Why: a test-only edge on a production target ships test code and hides real
dependency violations.

Good:

```cmake
target_link_libraries(sample_catalog_tests PRIVATE sample_catalog sample_test_support)
```

Bad:

```cmake
target_link_libraries(sample_catalog PUBLIC sample_test_support)
```

*Status:* decided
*Check:* review.

## Unit and integration test targets

### cpp:ctest-registration — tests register through CTest and Catch2 discovery, or configure fails

Enable CTest at the root, commonly with `include(CTest)`, and honor
`BUILD_TESTING` when creating test targets. Link C++ tests against the module
under test, declared test-only dependencies, and the vendored Catch2 target.
Use Catch2 discovery to register individual cases. If testing is enabled but
the framework or registration helper is missing, fail configure rather than
silently omitting the suite.

Why: a suite that silently drops out reports green while running nothing.

Good:

```cmake
include(Catch)
if(NOT COMMAND catch_discover_tests)
  message(FATAL_ERROR "BUILD_TESTING is ON but Catch2 discovery is unavailable")
endif()
catch_discover_tests(sample_catalog_tests)
```

Bad:

```cmake
if(TARGET Catch2::Catch2WithMain)
  add_test(NAME catalog COMMAND sample_catalog_tests)
endif()
```

*Status:* decided
*Check:* review.

### cpp:integration-targets — integration suites are separate, labeled test targets

Add `integration_tests/` separately from `src/`, with a child directory per
domain. Build scenario executables as test targets; label their registered
cases `integration` and with their domain. Labels belong to CTest cases, not
just the executable target. Document which presets include stack-dependent
suites. The [full gate](testing.md#gates-that-prove-work-ran) must cover all
required suites, whether run locally or across required CI jobs.

Why: labels let a developer select or exclude integration cases on purpose.

Good:

```cmake
catch_discover_tests(sample_it_catalog PROPERTIES LABELS "integration;catalog")
```

Bad:

```cmake
set_target_properties(sample_it_catalog PROPERTIES LABELS integration)
catch_discover_tests(sample_it_catalog)
```

*Status:* decided
*Check:* review.

### cpp:stack-fixtures — external stacks start during test execution, as CTest fixtures

External stacks start during test execution, not configure or compilation.
CTest fixtures can model their lifecycle:

- A setup test with `FIXTURES_SETUP` provisions the stack and waits for
  readiness.
- Scenario tests declare `FIXTURES_REQUIRED` for that stack.
- A cleanup test with `FIXTURES_CLEANUP` releases resources owned by the run.

CTest orders fixture setup and cleanup, includes necessary fixture tests when
selecting a subset, and prevents dependent tests from running if setup
fails. Cleanup remains scheduled after scenario failures. Fixture ordering
does not isolate concurrent scenario data; the harness must do that.
Abruptly terminated runs also need recoverable cleanup. Use bounded test
timeouts and actionable setup diagnostics. Follow the [integration testing
conventions](testing.md#integration-testing) for BDD scenarios, isolation,
and resource ownership.
[CTest fixtures](https://cmake.org/cmake/help/latest/prop_test/FIXTURES_REQUIRED.html).

Why: a stack started at configure time outlives the run and is shared by
accident; fixtures tie it to the tests that need it.

Good:

```cmake
add_test(NAME catalog_stack_up COMMAND scripts/stack.sh up catalog)
set_tests_properties(catalog_stack_up PROPERTIES FIXTURES_SETUP catalog_stack TIMEOUT 120)
add_test(NAME catalog_stack_down COMMAND scripts/stack.sh down catalog)
set_tests_properties(catalog_stack_down PROPERTIES FIXTURES_CLEANUP catalog_stack)
catch_discover_tests(sample_it_catalog PROPERTIES FIXTURES_REQUIRED catalog_stack)
```

Bad:

```cmake
execute_process(COMMAND docker compose up -d)   # runs at configure time
catch_discover_tests(sample_it_catalog)
```

*Status:* decided
*Check:* review.

Discovery counts and empty selections are checked as the [testing
guide](testing.md#gates-that-prove-work-ran)
says.

## Generated files and installation

### cpp:generated-files — generated files go in the binary directory with declared inputs and outputs

Write generated files under `CMAKE_CURRENT_BINARY_DIR`. Use
`configure_file()` for configure-time substitutions and declared custom
commands for build-time generation. Give custom commands explicit outputs,
dependencies, and byproducts where appropriate, and use `VERBATIM` for
argument handling. Attach generated sources to the owning target so input
changes trigger the required work. Do not use always-running generators that
rewrite identical output on every build.

Why: declared outputs rebuild exactly when an input changes, and keep the
source tree clean.

Good:

```cmake
add_custom_command(
  OUTPUT "${CMAKE_CURRENT_BINARY_DIR}/schema.cpp"
  COMMAND sample_gen_schema "${CMAKE_CURRENT_SOURCE_DIR}/schema.json" -o schema.cpp
  DEPENDS sample_gen_schema schema.json
  VERBATIM)
target_sources(sample_catalog PRIVATE "${CMAKE_CURRENT_BINARY_DIR}/schema.cpp")
```

Bad:

```cmake
add_custom_target(gen_schema ALL
  COMMAND sample_gen_schema schema.json -o "${CMAKE_CURRENT_SOURCE_DIR}/schema.cpp")
```

*Status:* decided
*Check:* review.

### cpp:install — shipped executables install with `install(TARGETS)`; tests never install

Use `install(TARGETS ...)` for shipped commands and services. Respect the
install prefix and make required runtime resources relocatable. Install
neither tests nor temporary integration stacks by default. Keep build-tree
execution and installed-artifact verification distinct.

Why: an install that hardcodes paths or ships tests breaks when the prefix
changes.

Good:

```cmake
install(TARGETS sample_cmd_catalog RUNTIME DESTINATION "${CMAKE_INSTALL_BINDIR}")
install(DIRECTORY templates/ DESTINATION "${CMAKE_INSTALL_DATADIR}/sample")
```

Bad:

```cmake
install(TARGETS sample_cmd_catalog sample_catalog_tests DESTINATION /usr/local/bin)
```

*Status:* decided
*Check:* review.

## Reviewing a CMake change

### cpp:cmake-change-review — a CMake change is shown to configure, build, test and rebuild clean

Check that a clean preset configures and builds, relevant tests are
registered and run, and an immediate no-change rebuild performs no work. For
changes to installation, test installation into a scratch prefix. For new
architecture rules, verify that an intentionally forbidden dependency is
rejected.

Why: CMake changes break in ways an incremental build in an old directory
does not show.

Good: the pull request records a fresh `cmake --preset debug`, the build,
`ctest`, a second build that reports `ninja: no work to do`, and a
configure that fails on a deliberately forbidden edge.

Bad: the pull request says "builds locally" from a build directory created
before the change.

*Status:* decided
*Check:* review.
