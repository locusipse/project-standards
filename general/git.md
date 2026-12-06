# Git, commits and pull requests

## Branches

- Branch by intent: `feat/`, `fix/`, `docs/`, `chore/`, followed by a short
  description (`feat/child-runs`, `docs/adr-0025-shared-commands`).
- Never commit to a repository's default branch. The only exception is the
  first commit of a new, empty repository.
- Put worktrees where the repository's guide or Planar puts them. Don't make
  a second clone of a repository to get a second working tree.

## Commits

- Conventional commit subjects: `type(scope): subject`, with type `feat`,
  `fix`, `docs`, `chore`, `refactor` or `test`, and scope the module or area
  (`feat(store): add run leases`).
- Commits are authored under the owner's identity. Don't add AI co-author
  trailers.
- Stage explicit paths. Don't use `git add -A` or `git add .`.
- Sign off every commit with `git commit -s` (DCO), in every repository.
- **Bug fixes start with a red test**: commit a failing test first, with a
  subject starting `Red test:`, then the fix. This holds in every repository
  that has a test suite.

## Pull requests

- Open a **draft** PR. The owner reviews and merges. Agents never merge.
- Use the repository's PR template; new repositories copy
  [templates/pull_request_template.md](../templates/pull_request_template.md)
  to `.github/pull_request_template.md`.
- One PR per repository. Work that spans repositories is one branch and one
  PR in each, linked to each other, each saying which must merge first.
- Before marking a PR ready, run the repository's "verify before done"
  command (named in its `AGENTS.md`) and say in the PR what you ran.

## Sources

The rules come from the guides of centurion-engine, impulsor and planar, and
the locumipsum workspace guide, as of December 2026. centurion-engine and
planar required sign-off, and centurion-engine required red tests; the owner
made both rules org-wide on 2026-12-06. The `refactor` and `test` commit types
and the one-PR-per-repository rule are additions that match current
practice.
