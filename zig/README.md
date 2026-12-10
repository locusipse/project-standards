# Zig conventions

Planar uses Zig for a standalone ledger executable. Impulsor uses the Zig
compiler to build its vendored terminal library. Each repository pins the latest stable compiler for reproducible builds.

## Toolchain and builds

- **Use the latest stable Zig release.** Keep an exact repository pin and
  compare it with the latest stable entry on the [official releases page](https://ziglang.org/download/).
  Verify the installed compiler against the pin during builds. Run the
  upstream comparison in an online check so ordinary builds work offline.
  When a stable release ships, update the pin and rerun the target tests.
- **Shared build rule.** Third-party source is committed under `vendor/`;
  locusipse repositories, such as etcli-zig, are submodules under `extern/`
  that `build.zig.zon` names as `.path` dependencies
  ([dependencies](../general/dependencies.md)). The build then runs offline.
  Keep third-party source separate from first-party Zig.
  Follow the [project shape rules](../shapes/README.md#rules-for-every-shape).
- **Format and lint first-party Zig.** Run `zig fmt --check` and ZLint
  with `--deny-warnings` in verification. Pin the lint tool in CI and
  keep third-party code outside the first-party check.

## Comments

Doc comments (`//!`, `///`), doctests and the autodoc API reference:
[docs/comments.md](docs/comments.md).

## Command-line programs

Apply the [CLI shape](../shapes/README.md#shape-specific-rules). Parse
arguments with etcli, and lay out the program as
[docs/cli.md](docs/cli.md) says: `main.zig` holds the configuration, builds
the command tree and runs it, and from the fourth verb each verb lives in
`handlers/<domain>/`. In Planar, its SQLite module owns the C declarations
and statement lifetimes, and its capture module owns receipt publication.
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

The owner requested standalone tools and a Zig guide, the latest stable compiler and enforced Zig linting on December 8, 2026.
The [Impulsor toolchain](https://github.com/locusipse/impulsor/blob/main/docs/toolchain.md#zig-and-libghostty-vt)
records its compiler pin and dependency policy. The CLI layout, error and
resource rules derive from the [shared shapes](../shapes/README.md).
Planar's native ledger is the first application of the proposed CLI checks.
