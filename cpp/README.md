# C++ conventions

How a C++ project is organized, how its C++ is written, and how the result is
built and verified. Each rule is an entry with an ID (`cpp:<name>`); the
documents below hold them by subject.

## Doctrine

The entries in the documents below follow from these principles:

- Use modern C++ with named modules and `import std;`. The baseline is C++26
  ([C++ style](docs/cpp-style.md), `cpp:named-modules`).
- Make architecture visible in directories, module names, and build targets.
  Dependencies point downward; shared vocabulary belongs in a lower layer
  ([organization](docs/organization.md)).
- Keep executable entry points thin. Put product behavior in domain modules
  and reusable infrastructure in library modules.
- Own resources explicitly. Represent expected failures in return values,
  and preserve invariant checks in release builds.
- Use one consistent style, mechanically formatted with the same LLVM
  toolchain that builds the project.
- Treat public contracts, documentation, and realistic tests as part of
  delivering behavior. A green command must prove the intended work ran.
- Keep dependencies reproducible and build policy explicit. Ambient machine
  configuration must not decide what the project means.

## Source hierarchy

```text
src/
├── cmds/<command>/       # command entry points and composition
├── services/<service>/   # service entry points and lifecycle, when needed
├── libs/<library>/       # reusable, domain-independent facilities
├── <domain>/             # project-specific behavior, organized by domain name
└── tools/<tool>/         # optional development tools
```

Unit and focused component tests sit beside their modules as `*.t.cpp`.
System integration scenarios sit in root-level `integration_tests/<domain>/`,
with external test stacks where needed. See [integration
testing](docs/testing.md#integration-testing). The [full directory
map](docs/organization.md#directory-hierarchy) covers module files, build
configuration, documentation, and dependency caches.

## Reference

| Document | Covers |
|---|---|
| [Project organization](docs/organization.md) | Directories, module boundaries, dependency direction, build targets |
| [C++ style](docs/cpp-style.md) | Naming, formatting, modules, ownership, errors, documentation |
| [Doxygen and comments](docs/comments.md) | API contracts, comment forms, ownership documentation, implementation rationale, documentation lint |
| [Build and tooling](docs/tooling.md) | LLVM, CMake, dependency acquisition, lint configurations |
| [CMake conventions](docs/cmake.md) | Build-file hierarchy, presets, modules, CPM package management, dependency scope, tests, installation |
| [Testing](docs/testing.md) | Colocated tests, BDD integration scenarios, external test stacks, isolation, meaningful gates |

## Reusable configurations

[.gitignore](.gitignore) holds the C++ entries for a repository's
`.gitignore` ([`cpp:gitignore`](docs/tooling.md)).

### cpp:shared-configs — copy the shared format, tidy and Doxygen configs into the project root

Copy [.clang-format](.clang-format), [.clang-tidy](.clang-tidy), and
[Doxyfile.lint](Doxyfile.lint) into a project's root. The Clang configs apply
to first-party C++, including integration tests. The Doxygen profile scans API
documentation under `src/`. These files configure tools; they do not install
tools or create build and CI targets. Follow [the integration
requirements](docs/tooling.md#integration) when adopting them.

Why: one copy of the mechanical settings keeps every C++ project formatted,
named and documented the same way.

Good:

```text
.
├── .clang-format      # identical to the shared copy
├── .clang-tidy        # identical to the shared copy
├── Doxyfile.lint      # identical to the shared copy
└── src/
```

Bad:

```text
.
├── .clang-format      # local edits: ColumnLimit 100, Allman braces
└── src/
```

*Status:* decided
*Check:* review.

## How these documents are written

Explicit rules are entries. Code patterns that are not established policy are
marked **observed** and are not checks. This directory supplies documentation
and lint configs, not an application build.

Each document owns its subject: organization defines placement and dependency
boundaries; C++ style defines language and naming rules; comments defines
documentation contracts; CMake defines build and package policy; testing
defines scenario and gate requirements. Tooling explains how to run the
checks. The configurations govern the mechanical checks they implement; rules
such as member placement and comment accuracy also require review.
