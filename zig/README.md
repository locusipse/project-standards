# Zig conventions

Planar uses Zig for a standalone ledger executable. Impulsor uses the Zig
compiler to build its vendored terminal library. Those projects pin the
compiler independently.

## Toolchain and builds

- **Observed.** Impulsor pins Zig 0.17.1 and fails configuration when the
  compiler differs. Planar's native build checks the same version. Record
  the exact compiler and target when reporting a passing build.
- **Shared build rule.** Pin and vendor or cache dependencies so the build
  can run offline. Keep third-party source separate from first-party Zig.
  Follow the [project shape rules](../shapes/README.md#rules-for-every-shape).
- **Proposed.** Run `zig fmt --check` over first-party Zig files in the
  verification target. The formatter takes its rules from the pinned Zig
  toolchain. Planar uses this check. There is no organization-wide linter
  configuration for Zig.

## Command-line programs

Apply the [CLI shape](../shapes/README.md#shape-specific-rules). Planar's
entry point parses arguments, its SQLite module owns the C declarations and
statement lifetimes, and its capture module owns receipt publication.
Keep process resources explicit. Review ownership at C boundaries, including
the lifetime of buffers supplied to SQLite. Use Zig error returns for expected
failures and translate them into diagnostics and exit codes at the CLI boundary.

**Proposed.** Verify a standalone program by running the installed artifact
outside the source tree with its declared runtime dependencies. A port of
an existing CLI should exercise both programs against equivalent data and
compare their public output and durable effects. Cross-compilation alone
provides build evidence for a target. Record separately where the artifact
actually ran.

## Sources

The owner requested standalone tools and a Zig guide on December 8, 2026.
The [Impulsor toolchain](https://github.com/locusipse/impulsor/blob/main/docs/toolchain.md#zig-and-libghostty-vt)
records its compiler pin and dependency policy. The CLI layout, error and
resource rules derive from the [shared shapes](../shapes/README.md).
Planar's native ledger is the first application of the proposed CLI checks.
