# Setting, applying and checking standards

How a rule that holds in more than one repository is set, how the
repositories come to follow it, and what checks it. **Decided** by the owner
on 2026-12-06.

```mermaid
flowchart LR
    need[A session needs a rule<br/>the standards lack] --> propose[Propose it here,<br/>in a draft pull request]
    propose --> merged[Merged here]
    merged --> adoption[adoption.md lists the<br/>repositories that differ]
    adoption --> apply[Applied: one draft pull<br/>request per repository]
    merged --> check[Workspace checks<br/>detect and report]
    check --> owner{The owner chooses}
    owner --> repo[Change the repository]
    owner --> standard[Change the standard]
    owner --> exception[Record an exception]
```

## Tooling lives in the workspace

- Tooling for how we work across the repositories, such as the inbox listing
  and the checks against these standards, lives only in the
  [workspace](https://github.com/locusipse/workspace) repository.
- A member repository carries its `AGENTS.md` for this purpose, and nothing
  more ([agent guides](agent-guides.md)). A repository's own build, test and
  verify scripts are its code, not this tooling.
- Every rule stays followable from the guides alone. A session without the
  workspace tooling can follow every rule by reading the guides; the tooling
  checks the rules and holds none of them.

*Check:* review.

## Set here first, applied second

- A new or changed rule for more than one repository is merged here before
  any repository is changed to follow it.
- Applying it is separate work: one draft pull request per repository.
  [adoption.md](adoption.md) says which repositories still differ.
- A session that wants a rule the standards lack proposes it here, in a
  draft pull request, and does not apply it in its own repository first.
- An exception is recorded in the repository's guide and in
  [adoption.md](adoption.md#known-differences).

*Check:* review. [`make check-standards`](https://github.com/locusipse/workspace/blob/main/scripts/check-standards.py)
in the workspace fails on any difference that adoption.md does not record as
known.

## Checks detect and report

- A check reports what differs. It changes nothing in the repository it
  reads.
- The owner chooses what to do about a difference: change the repository,
  change the standard, or record an exception.
- A difference recorded in [adoption.md](adoption.md#known-differences) is
  reported as known, not failed. A rule still marked proposed is reported,
  never failed.

*Check:* review of the checks themselves.

## The workspace checks

Each rule in `general/` names the check that enforces it, or says that review
does. The checks are make targets in the workspace:

| Target | Checks |
|---|---|
| [`make check-guides`](https://github.com/locusipse/workspace/blob/main/scripts/check-guides.py) | Every repository's agent guide ([agent guides](agent-guides.md#checked)) |
| [`make check-inbox`](https://github.com/locusipse/workspace/blob/main/scripts/check-inbox.py) | Inbox items' file names, status lines and destinations ([inbox](inbox.md#the-status-line)) |
| [`make check-docs`](https://github.com/locusipse/workspace/blob/main/scripts/check-docs.py) | Required documents, ADR indexes, routing rows, links and Mermaid blocks ([documentation](documentation.md)) |
| [`make check-shared`](https://github.com/locusipse/workspace/blob/main/scripts/check-shared.py) | Files that must stay identical across the C++ repositories ([cpp](../cpp/README.md)) |
| [`make check-standards`](https://github.com/locusipse/workspace/blob/main/scripts/check-standards.py) | All of the above, plus the pull request template and the [git](git.md) rules that history can show |

Each check prints one line per repository and rule, with the rule's key
(for example `docs:spec`). The key is the one named in the rule's *Check*
line, and the one [adoption.md](adoption.md) uses.

## How a rule says where it is broken

**Proposed.** A rule that code can break may carry a *Detect:* line beside
its *Check:* line. *Check:* says what enforces the rule; *Detect:* says how
to find the places that may break it, so the workspace can list candidates
to refactor. It gives one of:

- **lint**: the tool and the rule's name, such as
  `lint: clang-tidy readability-identifier-naming`;
- **search**: a ripgrep pattern and the files it runs on, such as
  `` search: `^pub (fn|const|var) ` in `src/**/*.zig` ``, or a short
  command where one pattern can't say it;
- **judgement**: the files the rule applies to, which a reader must judge
  one by one, such as `judgement: every docs/spec.md`.

A search may end with `then judgement: …` when its matches still need a
reader, for example to skip false positives. An optional
`Examples:` names a place in our own code that breaks the rule and one that
follows it, as `repository:path:line`.

```markdown
*Check:* review (`zig:module-comment`).
*Detect:* search: Zig files whose first line that is not blank or SPDX
does not start with `//!`. Examples: bad `planar:native/main.zig:1`, good
`etcli-zig:src/cli/app.zig:1`.
```

A match is a candidate, not a failure: *Check:* still decides whether the
rule is broken, and the owner chooses what to do
([checks detect and report](#checks-detect-and-report)).

*Check:* review.

## Sources

The owner's decision of 2026-12-06 set the three rules above. They extend
two rules this repository already had: changes reach the repositories through
[adoption.md](adoption.md) ([AGENTS.md](../AGENTS.md#rules)), and a
repository records its exceptions in its own guide
([README.md](../README.md#using-these-standards-in-a-repository)).

The owner asked on 2026-12-09 for the workspace to search the repositories
for code that breaks a rule and list candidates to refactor. *Detect:*
lines are the format that search reads; they stay **proposed** until the
owner decides them.
