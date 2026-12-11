# C++ style

Language rules for first-party C++: modules, naming, class layout,
formatting, ownership, errors, and text handling.

## Modules and imports

### cpp:named-modules — first-party code is named modules with `import std;`

Use named modules for first-party library and domain code, with
`import std;` for the standard library. Do not introduce a parallel
first-party header API. Include C, platform, and third-party headers in a
global module fragment when needed; expose the project's own vocabulary
across the module boundary. Executable entry points, Catch2 translation
units, and justified test harness headers are the practical exceptions.

Why: modules give each component one explicit interface and remove include
order and macro leakage between components.

Good:

```cpp
/// @file transport.cpp
/// @brief Implementation of the project's transport boundary.
module;

#include <curl/curl.h>

module project.transport;

import std;
```

Bad:

```cpp
// transport.hpp, a header API beside the module
#pragma once
#include <curl/curl.h>
#include <string>

CURL* open_transport(const std::string& url);
```

*Status:* decided
*Check:* review.

## Naming

### cpp:naming — names are `snake_case`; template parameters are CamelCase

| Kind | Convention | Example |
|---|---|---|
| Types, namespaces, functions, methods | `snake_case` | `transport_error`, `send_request` |
| Variables and parameters | `snake_case` | `request_body` |
| Enum types and enumerators | `snake_case` | `step_result::done` |
| Private/protected data members | Leading underscore | `_timeout` |
| Public data members and struct fields | Trailing underscore | `timeout_` |
| Template parameters | CamelCase | `ValueType` |

Why: one case for everything except template parameters keeps names
predictable and matches the standard library.

Good:

```cpp
export module project.steps;

export enum class step_result { done, retry };

export template <typename ValueType>
auto first_value(std::span<ValueType const> values) -> ValueType;
```

Bad:

```cpp
export module project.steps;

export enum class StepResult { Done, Retry };

export template <typename value_type>
auto FirstValue(std::span<value_type const> values) -> value_type;
```

*Status:* decided
*Check:* review. [`.clang-tidy`](../.clang-tidy) checks the cases; it is advisory.

### cpp:data-member-marks — every data member carries an underscore that says its access

A data member is always marked: a leading underscore when it is private or
protected, a trailing one when it is public, including every field of a plain
struct. So `run.status_` and `_status` are data and `status()` is a function,
wherever they are read. Serialization strips the trailing underscore from
field names (for example with an `underscore_keys<T>` helper), so JSON keys
stay bare.

Why: a reader can tell data from a call, and private from public, at the
point of use.

Good:

```cpp
export struct run_record {
  std::string id_;     ///< Run identifier.
  int         status_; ///< Last known status code.
};

export class run_cache {
private:
  std::map<std::string, run_record> _runs;
};
```

Bad:

```cpp
export struct run_record {
  std::string id;
  int         status;
};

export class run_cache {
private:
  std::map<std::string, run_record> runs_;
};
```

*Status:* decided
*Check:* review. [`.clang-tidy`](../.clang-tidy) checks the prefixes and suffixes; it is advisory.

### cpp:local-name-escapes — a trailing underscore on a local only escapes a keyword or a collision

For a local variable or parameter, a trailing underscore is an escape for a
keyword or a real name collision, such as `import_`. The Lua C API's `L` is an
explicit recognizable-name exception. Do not use double underscores or other
implementation-reserved identifiers. The tidy exclusions accept more
spellings than this rule intends; an accepted name is not proof that an
exception is justified.

Why: a trailing underscore otherwise marks public data, so locals use it
only when no plain name is possible.

Good:

```cpp
auto parse(std::string_view import_) -> module_ref;
auto push_value(lua_State* L, int value) -> void;
```

Bad:

```cpp
auto parse(std::string_view path_) -> module_ref;
auto __push_value(lua_State* _State, int value) -> void;
```

*Status:* decided
*Check:* review.

## Class layout

### cpp:members-first — data members come first in a class

Declare member variables at the top of the class, before constructors and
member functions. Do not put the data-member section at the bottom. Private
and protected member variables use a leading underscore, such as
`int _member;`, never a trailing underscore. The naming configuration checks
prefixes but does not enforce class layout. An exported class also needs the
API comments in [Doxygen and comments](comments.md).

Why: the state a class owns is the first thing a reader needs to understand
its functions.

Good:

```cpp
class counter {
private:
  int _member = 0;

public:
  counter() = default;

  auto increment() -> void {
    ++_member;
  }
};
```

Bad:

```cpp
class counter {
public:
  counter() = default;

  auto increment() -> void {
    ++member_;
  }

private:
  int member_ = 0;
};
```

*Status:* decided
*Check:* review.

## Formatting

### cpp:clang-format — the shared `.clang-format` decides layout

[`.clang-format`](../.clang-format) is authoritative for mechanical layout.
Do not maintain a competing formatting style by hand. Use the formatter from
the LLVM installation selected for the build. The configuration sets:

- LLVM base style, two-space indentation, 130-column limit.
- Attached opening braces; pointers and references align with the type.
- No single-line function bodies, `if` statements, loops, or blocks.
  Defaulted and deleted function declarations remain single-line
  declarations.
- Aligned consecutive assignments, declarations, and macros.
- Reflowed comments, preserving the configured documentation pragmas.
- The latest language dialect supported by the selected formatter.

Why: a mechanical format ends layout discussion in review, and a formatter
from another LLVM version formats differently.

Good:

```cpp
auto is_ready(job const& value) -> bool {
  return value.state_ == job_state::ready;
}
```

Bad:

```cpp
auto is_ready(job const &value) -> bool { return value.state_ == job_state::ready; }
```

*Status:* decided
*Check:* review. The formatter's `--dry-run --Werror` run is a gate ([tooling](tooling.md#integration)).

**Observed idioms**, not checks: trailing return types (`auto read() ->
result`), `auto const` for immutable locals, `enum class`, designated
initialization of plain records, anonymous namespaces for implementation
helpers, and RAII wrappers for C handles. Both `const T&` and `T const&`
appear; the configuration imposes no const placement. Constants sometimes use
`k_`; it is not a required prefix.

## Ownership, state, and errors

### cpp:raii-ownership — owned resources are RAII types, not raw handles in exported signatures

Use RAII for owned resources. Use move-only handles, deleted copy operations,
destructor cleanup, and explicit lifetime contracts where they express the
resource semantics. Keep raw third-party handles out of exported function
signatures where a first-party wrapper can express ownership.

Why: cleanup that runs in the destructor cannot be forgotten on an error
path, and a wrapper states who owns the resource.

Good:

```cpp
export class connection {
private:
  sqlite3* _handle = nullptr;

public:
  connection(connection const&)            = delete;
  connection(connection&& other) noexcept;
  ~connection();
};
```

Bad:

```cpp
export auto open_connection(char const* path) -> sqlite3*;
export auto close_connection(sqlite3* handle) -> void;
```

*Status:* decided
*Check:* review.

### cpp:expected-errors — expected failures are `std::expected` with a module-owned error type

Return `std::expected<T, E>` for expected failures at API boundaries.
Translate dependency failures into a module-owned error type. This can be an
enum or a record carrying the necessary details, such as a driver code and
message. Do not force every error into an enum and lose information.

Why: the caller sees every expected failure in the signature, and dependency
error codes stay behind the module that owns the dependency.

Good:

```cpp
export struct db_error {
  int         code_;    ///< Driver result code.
  std::string message_; ///< Driver message.
};

export auto open(std::string_view path) -> std::expected<connection, db_error>;
```

Bad:

```cpp
// Throws std::runtime_error on a missing file; returns SQLITE_* codes otherwise.
export auto open(std::string_view path, connection& out) -> int;
```

*Status:* decided
*Check:* review.

### cpp:release-invariants — invariant guards survive release builds; `assert()` is not one

Reserve exceptions for unrecoverable conditions. An invariant guard expresses
a condition believed impossible and terminates if it fails. Use a guard that
survives release builds (a project-owned `check` helper), never `assert()`,
for such runtime protection. Expected bad input, missing data, and network
failures belong in error returns. `static_assert` remains appropriate.

Why: `assert()` disappears under `NDEBUG`, so a release build would continue
with a broken invariant.

Good:

```cpp
import project.core;

auto pop(queue& q) -> item {
  project::check(!q.empty(), "pop on an empty queue");
  return q.take_front();
}
```

Bad:

```cpp
#include <cassert>

auto pop(queue& q) -> item {
  assert(!q.empty());
  return q.take_front();
}
```

*Status:* decided
*Check:* review.

### cpp:no-global-state — no global mutable application state

Avoid global mutable application state. Pass resources and cancellation
explicitly; use signals or atomics where appropriate. Document
synchronization and thread safety. Encapsulated one-time dependency
initialization, such as a wrapper-local `std::once_flag`, belongs inside the
dependency wrapper.

Why: explicit resources make ownership and test isolation visible; hidden
globals couple unrelated code.

Good:

```cpp
export auto run_command(app_context& ctx, std::stop_token stop) -> int;
```

Bad:

```cpp
export inline app_context* g_context = nullptr;
export inline bool         g_cancelled = false;

export auto run_command() -> int;
```

*Status:* decided
*Check:* review.

## Text and documentation

### cpp:format-append — append formatted text with `out += std::format(...)`

Append formatted text with `out += std::format(...)`, not
`std::format_to(std::back_inserter(out), ...)`. The reference libc++ has a
recorded stack-buffer problem in the latter when an argument's byte length
is a nonzero multiple of 256. Revalidate the workaround when upgrading the
toolchain.

Why: the workaround avoids a known standard-library defect at a small cost.

Good:

```cpp
auto out = std::string{};
out += std::format("{}: {}\n", key, value);
```

Bad:

```cpp
auto out = std::string{};
std::format_to(std::back_inserter(out), "{}: {}\n", key, value);
```

*Status:* decided
*Check:* review.

Follow [Doxygen and comments](comments.md) for module headers, exported API
contracts, ownership and thread-safety documentation, implementation
comments, and lint requirements.
