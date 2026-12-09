# Contributing to <name>

The organization's code of conduct and security policy apply; GitHub links
them from this repository.

## Prerequisites

<The pinned toolchain and where the pin lives. Optional tools, and what the
build does when they are absent.>

## Build and test

Run the commands under "verify before reporting done" in
[AGENTS.md](AGENTS.md#workflow) before pushing. They are the gate: CI does
not run by itself.

## Pull requests

- One logical change per pull request, on a branch named by intent
  (`feat/`, `fix/`, `ref/`, `docs/`, `test/`, `build/`).
- Add an entry under `## Unreleased` in `CHANGELOG.md` for any change a user
  can see.
- Give the result of the verify commands in the pull request.
- Say when a change breaks compatibility.
- <Repository-specific requirements, such as `git commit -s`.>

## Reporting bugs

Open an issue with your versions, your platform and a minimal reproduction.
Report security issues privately, as the security policy says, not in an
issue.
