# Doxygen and comments

Document the contract a caller relies on and the reasoning a maintainer cannot
recover from the code alone. Doxygen describes APIs; ordinary comments explain
implementation decisions; `docs/` describes architecture, workflows, and
operation. A comment, a user-visible string or a test name cites a decision,
spec section, requirement or task only where its reader can open it
([`docs:resolvable-references`](../../general/documentation.md#docsresolvable-references--comments-user-visible-strings-test-names-and-docs-cite-only-what-their-reader-can-open)).

## Comment forms

### cpp:doc-comment-forms — API documentation is `///` with `@brief`; members use `///<`

Use `///` immediately before a documented declaration. Begin with an explicit
`@brief` summary sentence, then add details where needed. Use a blank `///`
line between paragraphs. Use `///<` after a field or enumerator for a short
member description.
[Doxygen comment syntax](https://www.doxygen.nl/manual/docblocks.html).

Why: one form keeps the lint profile and readers in agreement on what is API
documentation.

Good:

```cpp
/// @brief Retry policy for outgoing requests.
///
/// Delays grow by `factor_` after each failed attempt.
export struct retry_policy {
  int    attempts_ = 3;   ///< Attempts before giving up; at least 1.
  double factor_   = 2.0; ///< Delay multiplier per attempt.
};
```

Bad:

```cpp
/**
 * Retry policy
 */
export struct retry_policy {
  int    attempts_ = 3;   // attempts
  double factor_   = 2.0;
};
```

*Status:* decided
*Check:* review. `doxygen Doxyfile.lint` gates the tagged parts.

### cpp:plain-comments — implementation and test commentary uses `//`, without banners or narration

Use ordinary `//` comments for implementation rationale and at the top of
test files. An implementation `.cpp` may have a Doxygen file header; keep the
public API contract on the declaration in its `.cppm`. Do not write
decorative banners, commented-out code, or comments that repeat an
identifier or narrate the next statement. Let clang-format handle wrapping
and alignment with the shared configuration.

Why: comments that restate code go stale without adding information, and
dead code belongs in version control history.

Good:

```cpp
// Retry once on SQLITE_BUSY: the writer lock is held only for a commit.
if (rc == SQLITE_BUSY) {
  rc = step(stmt);
}
```

Bad:

```cpp
//////////////////// STEP ////////////////////
// call step
rc = step(stmt);
// rc = step_with_retry(stmt, 3);
```

*Status:* decided
*Check:* review.

## Module and API documentation

### cpp:module-header — every `.cppm` starts with `@file` and `@brief`

Every `.cppm` starts with `@file` and `@brief`. Explain the module's purpose,
principal entry points, and error boundary. Keep detailed API contracts next
to their declarations rather than duplicating them in the file introduction.

Why: the header tells a reader what the module is for before they read its
declarations.

Good:

```cpp
/// @file limits.cppm
/// @brief Request limits and validation through validate().
/// Invalid limits are reported as limit_error values.
export module sample.limits;

import std;
```

Bad:

```cpp
export module sample.limits;

import std;
```

*Status:* decided
*Check:* review. `doxygen Doxyfile.lint` gates missing file documentation.

### cpp:exported-api-docs — every exported declaration is documented

Document each exported declaration, including types, functions, and
constants. Public members explain their meaning, units, defaults, and
constraints where these matter.

Why: the exported declarations are the contract other modules rely on.

Good:

```cpp
/// @brief Reasons request limits cannot be used.
export enum class limit_error {
  zero_capacity, ///< No requests would be admitted.
};

/// @brief Limits applied to one service instance.
export struct limits {
  std::size_t max_requests_ = 32; ///< Maximum simultaneous requests; must be nonzero.
};
```

Bad:

```cpp
export enum class limit_error {
  zero_capacity,
};

export struct limits {
  std::size_t max_requests_ = 32;
};
```

*Status:* decided
*Check:* review. `doxygen Doxyfile.lint` gates undocumented declarations it scans.

### cpp:doc-tags — tags state real contract information and match the signature

For functions, explain meaningful parameter constraints and result
semantics. Do not write filler such as “the value” or “returns the result.”
Keep tag names in sync with the signature. Include the parameter and return
documentation the lint profile requires even when the declaration looks
simple; a useful description can state units, valid ranges, ownership, or
failure behavior. Use `@return` to document `std::expected` errors, not
`@throws`. Invalid user input handled by an error return is not an unchecked
precondition. Do not promise exception freedom, thread safety, or atomicity
without an implementation that provides it.

Why: a tag that repeats the name or promises what the code does not do
misleads the caller.

Good:

```cpp
/// @brief Check whether request limits can be applied.
/// @param value Limits to validate; the call neither modifies nor retains them.
/// @return Success, or limit_error::zero_capacity when max_requests_ is zero.
export auto validate(const limits& value) -> std::expected<void, limit_error>;
```

Bad:

```cpp
/// @brief Validate.
/// @param limits The limits.
/// @throws limit_error If invalid.
/// @note Thread-safe and never fails.
export auto validate(const limits& value) -> std::expected<void, limit_error>;
```

*Status:* decided
*Check:* review. `doxygen Doxyfile.lint` gates missing and mismatched parameter tags.

Use these tags when they add contract information
([Doxygen command reference](https://www.doxygen.nl/manual/commands.html)):

| Tag | Use |
|---|---|
| `@param` | Parameter meaning, constraints, ownership, and direction when relevant |
| `@tparam` | Template parameter requirements beyond an obvious name |
| `@return` | Result meaning, including expected success and failure outcomes |
| `@pre` / `@post` | Actual caller obligations and guaranteed resulting state |
| `@throws` | Exceptions that are part of the documented contract |
| `@note` | A relevant qualification that does not fit the main description |
| `@see` | Related APIs or documentation that clarify the contract |

## Ownership and state

### cpp:ownership-docs — resource-owning and stateful types document ownership, lifetime and threading

For resource-owning or stateful types, document the facts callers need:

- Whether instances own or borrow resources, and when those resources are
  released.
- Whether copying or moving is supported and what operations remain valid
  after a move.
- How long returned references, pointers, spans, and views remain valid.
- Which operations mutate state, and what remains true after failure.
- Whether instances can be shared across threads, and who owns
  synchronization.
- Whether an operation blocks and how timeout or cancellation affects its
  result.

Cover the relevant facts rather than adding the entire list to every type.
Put the shared type-level contract on the type and operation-specific
qualifications on the corresponding members. Private invariants still
deserve comments even when private declarations are excluded from generated
documentation.

Why: these facts are not visible in a signature, and getting them wrong
causes leaks, dangling references and races.

Good:

```cpp
/// @brief An open database connection.
///
/// Owns the driver handle and closes it on destruction. Move-only; a
/// moved-from connection may only be destroyed or assigned. Not safe to share
/// across threads without external locking.
export class connection;
```

Bad:

```cpp
/// @brief A connection.
export class connection;
```

*Status:* decided
*Check:* review.

## Implementation comments

### cpp:comment-why — an implementation comment gives the concrete reason for a non-obvious choice

Explain a non-obvious choice, constraint, ordering requirement, or
workaround at the code it affects, with a concrete reason. If an explanation
grows into an architectural discussion, put it in `docs/` and link to it
from a short local comment. Keep API contracts on their declarations;
implementations explain how a difficult constraint is upheld without copying
the entire API comment.

Why: the reason is the one thing the code cannot show.

Good:

```cpp
// Publish only after the transaction commits, so readers cannot cache a value
// that a rollback would discard.
publish(value);
```

Bad:

```cpp
// Publish the value.
publish(value);
```

*Status:* decided
*Check:* review.

### cpp:workaround-comments — workarounds and TODOs name their cause and their exit; obsolete comments go

For a workaround, name the affected dependency or condition, link the issue
or recorded evidence where its reader can open it, and state what would permit removal.
For unfinished work, use a specific `TODO` tied to a tracked issue or
decision the reader can open and describe the remaining action. Do not use comments to imply
that missing behavior already works. Remove obsolete comments and dead code
when changing an implementation; version control preserves history.

Why: a workaround without an exit condition stays forever, and a vague TODO
is never done.

Good:

```cpp
// Workaround: the reference libc++ corrupts format_to output for some argument
// lengths. Remove once the toolchain upgrade test passes with format_to.
out += std::format("{}", value);

// TODO(#142): support resuming a partial download.
```

Bad:

```cpp
// HACK
out += std::format("{}", value);

// TODO: fix later
```

*Status:* decided
*Check:* review.

## Tests and build files

### cpp:test-comments — tests are described by their names and steps, not by Doxygen

Test names and BDD steps describe behavior. Add `//` comments for surprising
fixture setup, timing constraints, or the regression a scenario protects. Do
not add Doxygen file headers to `*.t.cpp` or document every assertion as an
API. The same applies to `integration_tests/<domain>/` scenarios.

Why: tests are not API; comments there should explain only what the names
cannot.

Good:

```cpp
// Regression: an empty batch used to commit a transaction with no rows.
SCENARIO("an empty batch writes nothing") {
  GIVEN("a store with no pending rows") {
```

Bad:

```cpp
/// @file store.t.cpp
/// @brief Tests.
TEST_CASE("test1") {
  REQUIRE(x == 1); ///< Check that x is 1.
```

*Status:* decided
*Check:* review.

### cpp:build-file-comments — CMake comments give rationale, option semantics and workarounds

Use `#` comments in CMake for rationale, option semantics, and toolchain
workarounds. A target name and a straightforward dependency declaration
usually need no narration. Keep user-facing build instructions in the CMake
guide or the consuming project's documentation.

Why: build files are read when something breaks, and the reason for an odd
line is what the reader is looking for.

Good:

```cmake
# libc++ module metadata lives beside the selected compiler, not on the system path.
set(LIBCXX_MODULES_JSON "${LLVM_ROOT}/lib/libc++.modules.json")
```

Bad:

```cmake
# Link libraries
target_link_libraries(sample_catalog PRIVATE sample_http)
```

*Status:* decided
*Check:* review.

## Documentation lint

### cpp:doc-lint — `doxygen Doxyfile.lint` is a gate and is never weakened

Run the checked-in profile from a consuming project's root. Keep the lint
gate enabled and fix the relevant comments instead of suppressing warnings
wholesale. If the source layout changes, update `INPUT` and exclusions
explicitly; root-level integration tests are outside the profile's scan. The
scan is a lint gate, not a complete audit of exported declarations or
comment truthfulness: review contracts for accuracy even when lint passes.
Run the formatter and documentation lint when changing API comments. For
changes to the profile itself, check both a valid documented API and a
deliberately malformed comment so a silently weakened gate is noticed. A
project publishing generated API docs also inspects the rendered result.

Why: documentation lint only protects contracts while it runs on every
change and fails on bad comments.

Good:

```sh
doxygen Doxyfile.lint
```

Bad:

```text
# Doxyfile.lint, edited locally
WARN_AS_ERROR          = NO
WARN_IF_UNDOCUMENTED   = NO
```

*Status:* decided
*Check:* review.

The [profile](../Doxyfile.lint) scans `src/` recursively for `.cppm` and
`.cpp`, maps `.cppm` to C++, enables documentation warnings as errors, and
keeps HTML output enabled under ignored `doxygen-lint-output/`. It excludes
private and static extraction and does not enable `EXTRACT_ALL`.
Configuration semantics are in the [Doxygen configuration
reference](https://www.doxygen.nl/manual/config.html).
