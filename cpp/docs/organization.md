# Project organization

Where first-party C++ code, tests and build files live, which way
dependencies point, and how modules map to build targets.

## Directory hierarchy

### cpp:source-tree — first-party code lives under `src/` by responsibility

Organize first-party code under `src/` by responsibility. Commands live in
`src/cmds/`, services in `src/services/`, reusable libraries in `src/libs/`,
and project domains directly under `src/<domain>/`. Use the domain's actual
name, such as `catalog`, `rendering`, or `scheduling`. Create only the
directories the project needs. A small domain can keep its module files
directly in `src/<domain>/`; add subdirectories as distinct responsibilities
emerge.

Why: the directory a file is in tells the reader its role and what it may
depend on.

Good:

```text
src/
├── cmds/catalog/main.cpp
├── libs/http/http.cppm
└── catalog/item/item.cppm
```

Bad:

```text
src/
├── main.cpp
├── utils/http.cppm
└── modules/item.cppm
```

*Status:* decided
*Check:* review.

The full layout, with placeholders in angle brackets:

```text
.
├── CMakeLists.txt
├── CMakePresets.json
├── Makefile
├── .clang-format
├── .clang-tidy
├── Doxyfile.lint
├── cmake/                          # toolchain, dependencies, target helpers
├── src/
│   ├── CMakeLists.txt              # compose first-party targets
│   ├── cmds/                       # executable entry points and composition
│   │   └── <command>/
│   │       ├── CMakeLists.txt
│   │       ├── main.cpp
│   │       ├── handlers/           # command families, when needed
│   │       ├── internal/           # invocation context and private support
│   │       └── <scenario>.t.cpp
│   ├── services/                   # service executables, when needed
│   │   └── <service>/
│   │       ├── CMakeLists.txt
│   │       ├── main.cpp
│   │       ├── handlers/           # request or event adapters, when needed
│   │       ├── internal/           # lifecycle and private support
│   │       └── <scenario>.t.cpp
│   ├── libs/                       # reusable, domain-independent facilities
│   │   └── <library>/
│   │       ├── CMakeLists.txt
│   │       ├── <library>.cppm
│   │       ├── <library>.cpp
│   │       └── <library>.t.cpp
│   ├── <domain>/                   # behavior specific to this project
│   │   ├── CMakeLists.txt
│   │   └── <module>/
│   │       ├── CMakeLists.txt
│   │       ├── <module>.cppm
│   │       ├── <module>.cpp
│   │       └── <module>.t.cpp
│   └── tools/                      # optional project-development tools
│       └── <tool>/
├── integration_tests/              # system integration and BDD scenarios
│   ├── CMakeLists.txt              # compose integration suites
│   ├── <domain>/                   # workflows, fixtures, test registration
│   └── support/                    # optional shared harness and stack setup
├── docs/                           # maintained reference documentation
├── scripts/                        # build, validation, maintenance scripts
├── vendor/                         # committed third-party source cache
├── extern/                         # first-party submodules (general/dependencies.md)
└── build/<preset>/                 # ignored, out-of-source build products
```

Each domain is its own directory directly under `src/`. Interface-only
modules need no implementation file.

## Where code belongs

| Location | Responsibility |
|---|---|
| `src/cmds/<command>/` | Parse inputs, assemble dependencies, call domain/library APIs, render results, map exit codes |
| `src/services/<service>/` | Assemble dependencies, manage startup and shutdown, adapt requests or events to domain/library APIs |
| `src/libs/<library>/` | Reusable facilities such as HTTP, logging, process execution, or storage wrappers |
| `src/<domain>/` | Product concepts, rules, operations, and state transitions |
| `src/tools/<tool>/` | Development tooling used to build, validate, or maintain the project |
| `integration_tests/<domain>/` | System integration scenarios, including end-to-end workflows where appropriate |

### cpp:thin-entry-points — commands and services only compose; behavior lives in domains and libraries

Keep executable entry points thin. A feature belongs in a domain when it
expresses product behavior, even if several commands or services use it.
Move it into `libs/` when it is a reusable facility with no dependency on
product rules. Add `src/services/<service>/` when the project ships a
service; keep its entry point thin, with product rules in domain modules and
reusable transport or runtime facilities in libraries.

Why: behavior in an entry point cannot be reused or tested without running
the executable.

Good:

```cpp
// src/cmds/catalog/main.cpp
import project.catalog.item;
import project.cli;

auto main(int argc, char** argv) -> int {
  auto args = project::cli::parse(argc, argv);
  return project::cli::exit_code(project::catalog::update_item(args.item_));
}
```

Bad:

```cpp
// src/cmds/catalog/main.cpp
auto main(int argc, char** argv) -> int {
  // 200 lines that validate prices, write rows and update the cache
}
```

*Status:* decided
*Check:* review.
*Applies:* cli, service, test-harness

### cpp:test-placement — unit tests sit beside the code; integration scenarios sit at the root

Unit and focused component tests live beside the code as `*.t.cpp`. System
integration scenarios live at the repository root in
`integration_tests/<domain>/`. They may span commands, services, and external
resources such as a database or cache; see [integration
testing](testing.md#integration-testing). Keep generated files in the build
tree. Product data such as migrations and templates may have root
directories when needed.

Why: a module's tests move with the module, and scenarios that cross
modules belong to no single one.

Good:

```text
src/libs/http/http.cppm
src/libs/http/http.t.cpp
integration_tests/catalog/update_item.t.cpp
```

Bad:

```text
src/libs/http/http.cppm
tests/unit/http_test.cpp
src/cmds/catalog/integration/update_item.t.cpp
```

*Status:* decided
*Check:* review.

## Dependency direction

```text
src/cmds/<command> ────┐
                      ├→ src/<domain> → src/libs/<library> → third-party dependencies
src/services/<service>┘
```

### cpp:dependency-direction — production dependencies point downward and stay acyclic

Commands and services may use domains and libraries. Libraries may depend on
other libraries, provided the graph remains acyclic; they must not depend on
commands, services, or product domains. Command and service executables share
code through domain or library modules, not dependencies on one another.
Development tools follow the same direction as other executables.

Why: a downward graph lets each layer be built, tested and reused without
the layers above it.

Good:

```cmake
target_link_libraries(sample_cmd_catalog PRIVATE sample_catalog sample_http)
target_link_libraries(sample_catalog PRIVATE sample_http)
```

Bad:

```cmake
target_link_libraries(sample_http PRIVATE sample_catalog)
target_link_libraries(sample_cmd_report PRIVATE sample_cmd_catalog)
```

*Status:* decided
*Check:* review.

### cpp:domain-dependencies — each project declares which domains may depend on which

Define allowed dependencies between domains explicitly for each project. Keep
independent domains independent. When domains share a reusable primitive,
place that primitive in `libs/`; keep shared product concepts in an
explicitly owned domain module. Dependencies must remain acyclic and respect
the declared boundaries.

Why: undeclared edges between domains grow into a tangle no one chose.

Good:

```cmake
sample_allow_domain_dependency(billing catalog)
```

Bad:

```cmake
# billing and catalog import each other's modules; nothing declares either edge.
```

*Status:* decided
*Check:* review.

### cpp:architecture-check — the build rejects forbidden dependencies at configure time

Enforce the declared graph at CMake configure time. Register every
first-party production module, command, service, and tool target with the
architecture checker through common helpers. Check implementation and
interface link dependencies, and detect cycles explicitly. Product-specific
forbidden dependencies may need transitive checks. Test edges are kept
separate from the production graph when checking it.

Why: a rule that only review enforces erodes; a configure error does not.

Good:

```cmake
# Root CMakeLists.txt, after every target exists
sample_check_architecture()
```

Bad:

```cmake
# Targets created with plain add_library(); nothing reads the graph.
add_library(sample_catalog)
```

*Status:* decided
*Check:* review.

## Module and target shape

The [CMake guide](cmake.md) describes how to express this structure in the
build, including file sets, target helpers and test dependency scope.

### cpp:module-names — module names are a project prefix and a dotted path

Give a module a `.cppm` interface and `.cpp` implementation units as needed.
Use a project prefix and dotted module path, such as `project.http` for a
library or `project.catalog.item` for a domain module. Use nested C++
namespaces for the same conceptual ownership. Structural directory names
such as `libs` need not appear in the public module name.

Why: the module name, the namespace and the directory then tell the same
story.

Good:

```cpp
export module project.catalog.item;

export namespace project::catalog {
struct item;
}
```

Bad:

```cpp
export module item_module;

export namespace libs_catalog_items {
struct item;
}
```

*Status:* decided
*Check:* review.

### cpp:module-cmake — each module's `CMakeLists.txt` is small and explicit

Keep each module's `CMakeLists.txt` small. Declare interfaces,
implementation sources, production dependencies, and test-only dependencies
explicitly. Centralize target policy in project-owned module and executable
helpers. Every production target must participate in architecture
enforcement.

Why: explicit declarations make each module's dependencies reviewable in one
place.

Good:

```cmake
sample_module(catalog_item
  INTERFACE item.cppm
  SOURCES item.cpp
  DEPENDS sample_http
  TEST_DEPENDS sample_test_support)
```

Bad:

```cmake
file(GLOB_RECURSE srcs *.cpp *.cppm)
add_library(catalog_item ${srcs})
target_link_libraries(catalog_item PUBLIC sample_test_support)
```

*Status:* decided
*Check:* review.

### cpp:module-test-executable — each module's colocated tests build into their own executable

Build a separate test executable for each module's colocated tests.
Test-only dependencies must not create production edges. Command and service
tests can compile implementation sources with Catch2's entry point,
excluding the application's `main`; identify that entry-point file
explicitly in the build helper. Test targets may compose the modules a
scenario requires across production boundaries, but production targets must
never depend on test targets or test support.

Why: one executable per module keeps failures local and test dependencies
out of production code.

Good:

```cmake
sample_command(catalog
  MAIN main.cpp
  SOURCES run.cpp
  TESTS run.t.cpp)   # test executable gets run.cpp, not main.cpp
```

Bad:

```cmake
add_executable(all_tests ${every_t_cpp_in_the_tree})
target_link_libraries(sample_catalog PRIVATE Catch2::Catch2)
```

*Status:* decided
*Check:* review.

## Boundaries

### cpp:boundaries — parsing, presentation and lifecycle stay out of domains; third-party APIs stay behind modules

Keep command parsing, presentation, and service lifecycle separate from
domain behavior. Wrap third-party APIs behind first-party modules. Carry
process resources through explicit context objects rather than global
mutable application state.

Why: domains stay usable from any entry point, and a dependency can be
replaced in one module.

Good:

```cpp
export module project.catalog.item;

import project.storage;

export auto update_item(project::storage::session& db, item_update const& change)
    -> std::expected<item, update_error>;
```

Bad:

```cpp
export module project.catalog.item;

import std;
#include <sqlite3.h>   // third-party API in a domain interface

export auto update_item(sqlite3* db, int argc, char** argv) -> int;
```

*Status:* decided
*Check:* review.

### cpp:reference-docs — reference documentation lives in `docs/` and changes with the code

Reference documentation belongs in `docs/` and changes alongside behavior or
architecture.

Why: documentation that is updated in a later change is wrong in between.

Good: a change that adds a module dependency also updates the dependency
diagram in `docs/architecture.md`.

Bad: a change renames a command's flags and leaves `docs/` describing the
old ones for a follow-up.

*Status:* decided
*Check:* review.
