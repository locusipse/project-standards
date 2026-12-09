# Git, commits and pull requests

## Branches

- Name a branch `<prefix>/<description>`. The prefix says the change's
  intent and is one of:

  | Prefix | For |
  |---|---|
  | `feat/` | new behaviour |
  | `fix/` | a bug fix |
  | `ref/` | a refactor that changes no behaviour |
  | `docs/` | documentation only: ADRs, specs, guides, inbox items, licenses |
  | `test/` | tests only |
  | `build/` | toolchains, CI, dependencies, engine pin bumps, packaging |
  | `spike/` | an experiment that may never merge |

  No other prefix: not `chore/`, `feature/`, `epic/`, `task/` or
  `prototype/`. A branch that mixes intents takes the prefix of its main
  one.
- The description is short, lowercase kebab-case, and starts with the ADR
  or issue number when there is one (`feat/child-runs`,
  `docs/adr-0025-shared-commands`).
- Never commit to a repository's default branch. The only exception is the
  first commit of a new, empty repository.
- Put worktrees where the repository's guide or Planar puts them. Don't make
  a second clone of a repository to get a second working tree.

*Check:* `make check-standards` in the workspace reports, as `git:branch-prefix`,
each remote branch made on or after 2026-12-09 whose prefix is not in the
table. It never fails: older branches keep their names.

## Commits

- Conventional commit subjects: `type(scope): subject`, with type `feat`,
  `fix`, `docs`, `refactor`, `test` or `build`, and scope the module or area
  (`feat(store): add run leases`). There is no `chore` type: work that was
  a chore is `build` (toolchain, CI, dependencies, pins) or `docs`.
- Commits are authored under the owner's identity. Don't add AI co-author
  trailers.
- Stage explicit paths. Don't use `git add -A` or `git add .`.
- Sign off every commit with `git commit -s` (DCO), in every repository.
  The merge commits GitHub makes when a pull request merges are exempt: they
  add no code of their own.
- **Bug fixes start with a red test**: commit a failing test first, with a
  subject starting `Red test:`, then the fix. This holds in every repository
  that has a test suite.

## Pull requests

- Open a **draft** PR. The owner reviews and merges.
- A session merges a pull request only when the owner tells it to merge that
  pull request, in that session. The instruction covers the pull requests it
  names and no others. No kind of change merges automatically: not docs, and
  not inbox items.
- Use the repository's PR template; new repositories copy
  [pr-templates/pull_request_template.md](../pr-templates/pull_request_template.md)
  to `.github/pull_request_template.md`.
- One PR per repository. Work that spans repositories is one branch and one
  PR in each, linked to each other, each saying which must merge first.
- Before marking a PR ready, run the repository's "verify before done"
  command (named in its `AGENTS.md`). In the PR’s Verification section,
  describe what you ran and what you observed. Attach relevant artifacts to
  the PR description and caption them. Include a screenshot or video from
  the running application for visual changes (owner, 2026-12-07). Upload
  PR-only verification media directly and keep it outside Git. Review the
  saved description for inline images and playable videos (owner, 2026-12-08).

## After a merge

- Delete the merged branch on the remote and in the local clone, so no
  merged branch is left behind. Whoever merges does it: the owner, or the
  session the owner told to merge.
- Confirm the pull request is merged before deleting. Delete the local
  branch with `git branch -d`, which refuses a branch that is not merged;
  never force it with `-D`.
- Remove the branch's worktree, if it had one, before deleting the branch.
- Never delete a branch that is not merged, or one another session is using.

*Check:* review. GitHub's "Automatically delete head branches" setting would
enforce the remote half in each repository; turning it on is **proposed**.

## Sources

The rules come from the guides of centurion-engine, impulsor and planar, and
the locumipsum workspace guide, as of December 2026. centurion-engine and
planar required sign-off, and centurion-engine required red tests; the owner
made both rules org-wide on 2026-12-06. On 2026-12-08 the owner exempted GitHub's
pull-request merge commits from sign-off. The `refactor` and `test` commit types
and the one-PR-per-repository rule are additions that match current
practice. On 2026-12-09 the owner replaced `chore/` with the branch prefixes
above, chose `ref/` for refactors, and replaced the `chore` commit type with
`build`. The owner decided on 2026-12-06 that a session may merge a pull
request on the owner's explicit instruction, that nothing merges
automatically, and that a merged branch is deleted on the remote and locally.
