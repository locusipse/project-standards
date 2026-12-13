# Git, commits and pull requests

How every repository names branches, keeps worktrees, writes commits, opens
and merges pull requests, and cleans up after a merge.

## Branches

### git:branch-prefix — a branch is named `<prefix>/<description>` by its intent

Name a branch `<prefix>/<description>`. The prefix says the change's intent
and is one of:

| Prefix | For |
|---|---|
| `feat/` | new behaviour |
| `fix/` | a bug fix |
| `ref/` | a refactor that changes no behaviour |
| `docs/` | documentation only: ADRs, specs, guides, licenses |
| `test/` | tests only |
| `build/` | toolchains, CI, dependencies, dependency pin bumps, packaging |
| `spike/` | an experiment that may never merge |

No other prefix: not `chore/`, `feature/`, `epic/`, `task/` or
`prototype/`. A branch that mixes intents takes the prefix of its main one.

Why: the prefix tells a reader what kind of change to expect before opening
it, and lets a check sort branches by intent.

Good:

```sh
git switch -c fix/lease-expiry-off-by-one
git switch -c ref/split-config-loader
```

Bad:

```sh
git switch -c chore/cleanup
git switch -c feature/new-stuff
```

*Status:* decided
*Check:* a git history check reports, as `git:branch-prefix`, each remote
branch made after the rule took effect whose prefix is not in the
table. It never fails: older branches keep their names.

### git:branch-description — the description is short kebab-case and leads with its ADR or issue

The description is short, lowercase kebab-case, and starts with the ADR or
issue number when there is one.

Why: a short, predictable name is easy to type and to match to the decision
or issue it carries out.

Good:

```text
feat/child-runs
docs/adr-0025-shared-commands
```

Bad:

```text
feat/Child_Runs_For_The_New_Scheduler
docs/shared-commands-adr-0025-draft-v2
```

*Status:* decided
*Check:* review.

### git:no-default-branch-commits — never commit to the default branch

Never commit to a repository's default branch. The only exception is the
first commit of a new, empty repository.

Why: every change reaches the default branch through a reviewed pull
request.

Good:

```sh
git switch -c fix/empty-config
git commit -s -m "fix(config): accept an empty file"
```

Bad:

```sh
git switch main
git commit -s -m "fix(config): accept an empty file"
```

*Status:* decided
*Check:* review.

## Worktrees and scratch files

### git:worktrees — work on a branch in its own worktree

- Work on a branch in a worktree (`git worktree add`), never by switching a
  clone another session may be using, and never in a second clone of the
  repository.
- Put the worktree where the repository's guide says. Where it says nothing,
  put it in one `.worktrees/` directory beside the clones, outside any
  repository, as `.worktrees/<repo>-<branch with / replaced by ->`.
- Never put a worktree inside a directory a tool owns, such as a tool's
  state directory, or inside another repository.
- One branch, one worktree. The session that makes a worktree owns it
  until the branch merges or is dropped.

Why: sessions that share a clone switch branches under each other; one
worktree per branch, in one known place, keeps them apart and easy to clean
up.

Good:

```sh
git -C ../parser worktree add \
  ../.worktrees/parser-ref-split-lexer -b ref/split-lexer
```

Bad:

```sh
cd ../parser && git switch ref/split-lexer      # a clone others use
git clone git@example.com:org/parser.git parser-2
```

*Status:* decided
*Check:* review.

### git:scratch-files — scratch stays out of repositories and worktrees

Scratch files, such as logs, screenshots, recordings, drafts of pull request
bodies and throwaway scripts, go in the session's own scratch directory, or
in a reports directory outside every repository when they must outlast the
session. They never go in a repository or a worktree. Evidence a reviewer needs goes in the pull request.

Why: scratch left in repositories and worktrees grows without bound and
ends up committed by accident.

Good:

```sh
./run-tests.sh > "$SCRATCH/test-run.log" 2>&1
```

Bad:

```sh
./run-tests.sh > test-run.log 2>&1    # in the worktree
```

*Status:* decided
*Check:* review.

## Commits

### git:conventional-subject — commit subjects are `type(scope): subject`

Conventional commit subjects: `type(scope): subject`, with type `feat`,
`fix`, `docs`, `refactor`, `test` or `build`, and scope the module or area.
There is no `chore` type: work that was a chore is `build` (toolchain, CI,
dependencies, pins) or `docs`.

Why: a fixed type and scope let a reader scan history by kind and area, and
let a check read it.

Good:

```text
feat(store): add run leases
build(ci): pin the compiler to 0.14.1
```

Bad:

```text
chore: misc updates
Added leases to the store.
```

*Status:* decided
*Check:* a git history check (`git:conventional-subject`).

### git:no-ai-trailer — commits are authored under the owner's identity

Commits are authored under the owner's identity. Don't add AI co-author
trailers.

Why: the owner is accountable for every commit.

Good:

```text
fix(config): accept an empty file

Signed-off-by: A. Owner <owner@example.com>
```

Bad:

```text
fix(config): accept an empty file

Co-authored-by: Some Assistant <assistant@example.com>
```

*Status:* decided
*Check:* a git history check (`git:no-ai-trailer`).

### git:stage-explicit — stage explicit paths

Stage explicit paths. Don't use `git add -A` or `git add .`.

Why: staging everything picks up scratch files, secrets and unrelated
edits.

Good:

```sh
git add src/store/lease.c tests/store/lease_test.c
```

Bad:

```sh
git add -A
```

*Status:* decided
*Check:* review.

### git:no-generated-files — never commit a file a tool writes

Never commit a file that a build, an interpreter, a test run, an editor or
the operating system writes: bytecode, object files, build trees, caches,
installed packages, coverage output, `.DS_Store`. A repository's
`.gitignore` holds the entries of [general/.gitignore](.gitignore), the
entries of each language the repository uses (that language's
`<language>:gitignore` rule names its file), and the repository's own build
and output paths. Third-party code under `vendor/` and `extern/` is kept as
it comes and is not checked.

Why: a generated file is rewritten by the next run, so it shows as modified
in every working tree and is committed again by the next `git add`; it is
also machine-specific and can carry local paths.

Good:

```gitignore
# general
.DS_Store
# python
__pycache__/
*.py[cod]
# this repository
/runs/
```

Bad:

```sh
$ git ls-files | grep pycache
tools/__pycache__/report.cpython-313.pyc
```

*Status:* decided
*Check:* a repository check: the repository fails when its default branch
tracks a file that the general entries or the entries of a language it uses
would ignore, and when a probe path for each general entry is not ignored
there (`git:no-generated-files`).

### git:sign-off — every commit is signed off

Sign off every commit with `git commit -s` (DCO), in every repository. The
merge commits GitHub makes when a pull request merges are exempt: they add
no code of their own.

Why: the sign-off records that the author has the right to submit the
change.

Good:

```sh
git commit -s -m "fix(config): accept an empty file"
```

Bad:

```sh
git commit -m "fix(config): accept an empty file"
```

*Status:* decided
*Check:* a git history check (`git:sign-off`).

### git:red-test-first — a bug fix starts with a red test

Bug fixes start with a red test: commit a failing test first, with a
subject starting `Red test:`, then the fix. This holds in every repository
that has a test suite.

Why: the red test proves the bug existed and that the fix is what made it
pass.

Good:

```text
Red test: an empty config file is rejected
fix(config): accept an empty file
```

Bad:

```text
fix(config): accept an empty file, add test
```

*Status:* decided
*Check:* review.

## Pull requests

### git:draft-pr — open a draft; the owner merges

Open a **draft** pull request. The owner reviews and merges.

Why: the owner is the one reviewer every change passes.

Good:

```sh
gh pr create --draft --title "fix(config): accept an empty file"
```

Bad:

```sh
gh pr create --title "fix(config): accept an empty file" && gh pr merge
```

*Status:* decided
*Check:* review.

### git:proposal-first — a change starts from a written proposal, which merges last

Every change starts from a written proposal that says what will be
different. Each of its pull requests links to the proposal. The code pull
requests merge first and the proposal's last.

Why: the proposal records what the change sets out to do, and merging it
last records it as done only when the code is in.

Good: the proposal's pull request is opened first; `lib#18` and `app#40`
link to it and merge before it.

Bad: a pull request adds a feature that no proposal describes.

*Status:* decided
*Check:* review.

### git:merge-on-instruction — a session merges only what the owner names

A session merges a pull request only when the owner tells it to merge that
pull request, in that session. The instruction covers the pull requests it
names and no others. No kind of change merges automatically, not even
docs.

Why: merging is the owner's decision; an instruction for one pull request
is not consent for others.

Good: the owner says "merge #41"; the session merges #41 and leaves #42
open.

Bad: the session merges a docs-only pull request because it looked
harmless.

*Status:* decided
*Check:* review.

### git:pr-template — use the repository's pull request template

Use the repository's pull request template. New repositories copy
[pr-templates/pull_request_template.md](../pr-templates/pull_request_template.md)
to `.github/pull_request_template.md`.

The template asks for the change (its ID and the commit of the proposal the
pull request was built against), what changed, why, how it worked before and
how it works now, the acceptance checks met, the linked pull requests and
merge order, compatibility, the documents updated, security and verification.
Everything above the marker line that opens the Repository checklist is the
same in every repository's copy. A repository changes only the Repository
checklist part below the marker. A pull request opened with a body file (for example
`gh pr create --body-file`) still fills each section of the template.

Why: one template asks every pull request the same questions, and a body that
replaces the template leaves a reviewer without its answers.

Good:

```sh
cp ../project-standards/pr-templates/pull_request_template.md \
   .github/pull_request_template.md
```

Bad: a pull request body that is only "fixes stuff", or a body file that
leaves out the template's sections.

*Status:* decided
*Check:* a docs check (`pr-template`) compares each copy with the source up
to the marker line; only the Repository checklist may differ.

### git:one-pr-per-repo — one pull request per repository

One pull request per repository. Work that spans repositories is one branch
and one pull request in each, linked to each other, each saying which must
merge first.

Why: each repository is reviewed and merged on its own, and the links keep
the order visible.

Good: `lib#18` says "merge first"; `app#40` says "merge after lib#18" and
links it.

Bad: one pull request in `app` that also vendors an edited copy of `lib`.

*Status:* decided
*Check:* review.

### git:pr-verification — a pull request shows what was verified

Before marking a pull request ready, run the repository's "verify before
done" command (named in its `AGENTS.md`). In the pull request's
Verification section, describe what you ran and what you observed. Attach
relevant artifacts to the description and caption them. Include a
screenshot or video from the running application for visual changes.
Upload pull-request-only verification media directly and keep it outside
Git. Review the saved description for inline images and playable videos.

Why: a reviewer judges the change by evidence, not by a claim that it
works.

Good:

```markdown
## Verification

Ran `make test-all`: 412 passed. The empty-config case is
`tests/config/empty_test.c`.

Settings page after the change:
![Settings page with the new toggle](https://example.com/upload/1.png)
```

Bad:

```markdown
## Verification

Tested locally, works.
```

*Status:* decided
*Check:* review.

## After a merge

### git:merged-remote-branch — delete a merged branch, remotely and locally

- Delete the merged branch on the remote and in the local clone, so no
  merged branch is left behind. Whoever merges does it: the owner, or the
  session the owner told to merge.
- Confirm the pull request is merged before deleting. Delete the local
  branch with `git branch -d`, which refuses a branch that is not merged;
  never force it with `-D`.

Why: merged branches left behind hide the ones still in progress; `-d`
makes git refuse to delete unmerged work.

Good:

```sh
gh pr view 41 --json state -q .state    # MERGED
git push origin --delete fix/empty-config
git branch -d fix/empty-config
```

Bad:

```sh
git branch -D fix/empty-config
```

*Status:* decided
*Check:* review. A git history check reports merged remote branches (`git:merged-remote-branch`). GitHub's "Automatically delete head
branches" setting would enforce the remote half in each repository; turning
it on is **proposed**.

### git:remove-worktree — remove the worktree, then fast-forward, then delete the branch

- Remove the branch's worktree, if it had one, before deleting the branch,
  with `git worktree remove`, which refuses a worktree with uncommitted
  changes; never force it. One exception: git refuses any worktree with a
  checked-out submodule, even a clean one. Such a worktree may be removed
  with `git worktree remove --force`, but only after
  `git status --porcelain --ignore-submodules=none` prints nothing in it.
- In this order: remove the worktree, fast-forward the clone's default
  branch to the remote, then delete the branch with `git branch -d`. If
  `-d` refuses, stop and look.

Why: each step refuses to destroy unsaved or unmerged work, so following
the order loses nothing.

Good:

```sh
git worktree remove .worktrees/parser-fix-empty-config
git switch main && git pull --ff-only
git branch -d fix/empty-config
```

Bad:

```sh
git worktree remove --force .worktrees/parser-fix-empty-config
git branch -D fix/empty-config
```

*Status:* decided
*Check:* review.

### git:cleanup-after-merge — the owning session cleans up as soon as its branch merges

The session that owns a worktree removes it as soon as its branch is
merged, in the same session when it can. A branch stacked on another keeps
its worktree until it merges itself; the worktree of the branch below goes
as soon as that one merges.

Why: the owning session knows the worktree is finished; left for later,
worktrees pile up.

Good: `ref/split-lexer` merges; its session removes its worktree and branch
before it ends.

Bad: the session ends with the merged branch's worktree still in
`.worktrees/`.

*Status:* decided
*Check:* review.

### git:cleanup-needs-go-ahead — other cleanup waits for the owner

- A worktree whose pull request was closed without merging, and its branch,
  go only on the owner's go-ahead: `-d` refuses them, which is the point.
- A sweep of other sessions' worktrees and branches runs only on the
  owner's go-ahead, and only on what is merged: a worktree may belong to a session still working.
- Never delete a branch that is not merged, or one another session is using.

Why: unmerged work and other sessions' worktrees may still be needed, and
only the owner knows.

Good: a pull request is closed unmerged; the session asks the owner before
removing its worktree.

Bad: a session removes every worktree in `.worktrees/` older than a day.

*Status:* decided
*Check:* review.
