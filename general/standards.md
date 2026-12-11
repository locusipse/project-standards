# Setting, applying and checking standards

How a rule that holds in more than one repository is set, how the
repositories come to follow it, what checks it, and the form every rule in
these guides takes.

```mermaid
flowchart LR
    need[A session needs a rule<br/>the standards lack] --> propose[Propose it here,<br/>in a draft pull request]
    propose --> merged[Merged here]
    merged --> adoption[The organization's tooling<br/>records the repositories that differ]
    adoption --> apply[Applied: one draft pull<br/>request per repository]
    merged --> check[The organization's checks<br/>detect and report]
    check --> owner{The owner chooses}
    owner --> repo[Change the repository]
    owner --> standard[Change the standard]
    owner --> exception[Record an exception]
```

## The rule entry

Every rule in these guides is one entry in this form:

````markdown
### <area>:<name> — <the rule in one line>

<The rule: what must hold, in a few sentences or bullets.>

Why: <the reason, one or two sentences.>

Good:

```<lang>
<a short snippet or tree written for this rule>
```

Bad:

```<lang>
<the same, breaking it>
```

*Status:* decided | proposed
*Check:* review | <check name> (`<area>:<name>`)
*Detect:* lint | search | judgement: …
````

- **The heading** carries the rule's ID, `<area>:<name>`, and the rule in
  one line. The area is the guide's language or topic (`cpp`, `zig`, `git`,
  `docs`). An ID never changes once it is merged, and it is unique across
  this repository.
- **The rule** says what must hold. **Why** gives the reason.
- **Good** and **Bad** are short snippets written for the rule, in the
  language the rule is about. Where the rule is about prose or process and
  no snippet fits, each is one or two sentences.
- ***Status:*** is `decided` or `proposed`. A proposed rule is reported by
  the checks, never failed.
- ***Check:*** says what enforces the rule: `review`, or the check that
  does, with the key it prints.
- ***Detect:*** is optional; see [`std:detect-line`](#stddetect-line--a-detect-line-says-where-the-rule-may-be-broken).

Real examples of code that follows or breaks a rule are not kept here. The
organization's tooling keeps them, by rule ID, beside the candidates its
searches find.

### std:rule-entry — every rule is a catalog entry

Every rule in these guides is written as an entry in the form above, with
an ID, the rule, Why, Good, Bad, *Status* and *Check*. Text between entries
explains or gives reference material; it sets no rule of its own.

Why: one form lets a reader, a reviewer and a check find a rule by its ID
and see at once what it asks, why, and what enforces it.

Good:

```markdown
### py:no-bare-except — catch named exceptions only
...
*Status:* decided
*Check:* lint (`py:no-bare-except`)
```

Bad:

```markdown
## Errors

Try to avoid catching everything; it is usually better to be specific.
```

*Status:* decided
*Check:* review.

### std:names-no-project — an entry names no project

An entry, and every other file in this repository, names no repository, no
GitHub organization or user, no commit and no path inside a particular
repository. Snippets are invented for the rule. Which repositories follow
a guide, and where a rule is followed or broken in real code, are facts the
organization's tooling records.

Why: the standards are a style guide anyone can read and apply. A rule that
cites particular code ties it to code that changes and reads as a report on
one project.

Good:

```markdown
Good:

    src/cli/main.zig      // parses arguments, calls the domain
```

Bad:

```markdown
Good: see `<repository>:src/cli/main.zig:1` at commit `<hash>`.
```

*Status:* decided
*Check:* check-docs (`docs:standards-no-project`).

### std:detect-line — a *Detect* line says where the rule may be broken

A rule that code can break may carry a *Detect:* line beside its *Check:*
line. *Check:* says what enforces the rule; *Detect:* says how to find the
places that may break it, so the organization's tooling can list candidates
to refactor. It gives one of:

- **lint**: the tool and the rule's name, such as
  `lint: clang-tidy readability-identifier-naming`;
- **search**: a ripgrep pattern and the files it runs on, such as
  `` search: `^pub (fn|const|var) ` in `src/**/*.zig` ``, or a short
  command where one pattern can't say it;
- **judgement**: the files the rule applies to, which a reader must judge
  one by one, such as `judgement: every docs/spec.md`.

A search may end with `then judgement: …` when its matches still need a
reader, for example to skip false positives. A match is a candidate, not a
failure: *Check:* still decides whether the rule is broken, and the owner
chooses what to do
([`std:checks-report`](#stdchecks-report--checks-detect-and-report)).

Why: a rule that says how to find its breaks can be searched for across
every repository, instead of waiting for a reviewer to notice.

Good:

```markdown
*Check:* review (`zig:module-comment`).
*Detect:* search: Zig files whose first line that is not blank or SPDX
does not start with `//!`.
```

Bad:

```markdown
*Detect:* look around for files that seem to lack a module comment.
```

*Status:* proposed
*Check:* review.

## Setting and applying a rule

### std:tooling-in-org — cross-repository tooling lives in the organization's tooling

Tooling for how we work across the repositories, such as the inbox listing
and the checks against these standards, lives only in the organization's
tooling, a private repository
([public and private repositories](documentation.md)). A member repository
carries its `AGENTS.md` for this purpose, and nothing more
([agent guides](agent-guides.md)). A repository's own build, test and verify
scripts are its code, not this tooling.

Why: one copy of the cross-repository tooling stays consistent; copies in
each repository drift apart.

Good: a repository holds `AGENTS.md` and its own `make test`; the inbox
listing and `check-standards` run from the organization's tooling.

Bad: a repository adds `scripts/check-all-repos.sh`, which clones its
sibling repositories and checks them.

*Status:* decided
*Check:* review.

### std:guides-self-sufficient — every rule is followable from the guides alone

A session without the organization's tooling can follow every rule by
reading the guides. The tooling checks the rules and holds none of them.

Why: a rule that lives only in a check script is invisible to anyone who
does not run it.

Good: a check prints `docs:links`, and the rule `docs:links` in the
documentation guide says what it requires.

Bad: a check fails on a rule that no guide states.

*Status:* decided
*Check:* review.

### std:set-here-first — a rule is set here first and applied second

- A new or changed rule for more than one repository is merged here before
  any repository is changed to follow it.
- Applying it is separate work: one draft pull request per repository. The
  organization's tooling records which repositories still differ.
- A session that wants a rule the standards lack proposes it here, in a
  draft pull request, and does not apply it in its own repository first.

Why: a rule applied before it is agreed spreads one session's choice to
every repository, and a rule merged here gives every repository the same
text to follow.

Good: a pull request here adds `py:no-bare-except`; after it merges, one
draft pull request per repository applies it.

Bad: a session adds a new lint to its own repository and copies it into
two others before proposing it here.

*Status:* decided
*Check:* review. The organization's `check-standards` fails on any
difference that the organization's tooling does not record as known.

### std:exceptions-recorded — an exception is recorded in the repository's guide

A repository that needs a different rule records the exception and its
reason in its own guide, and the organization's tooling records it as a
known difference. If the exception should apply everywhere, the standard
changes here instead.

Why: an exception written down with its reason can be reviewed and
reported as known; an unwritten one looks like a break.

Good:

```markdown
## Rules

- Exception to `cpp:exceptions-off`: the parser throws on malformed input,
  since its generated code requires exceptions.
```

Bad: the repository turns the rule's lint off in its config with no note
anywhere.

*Status:* decided
*Check:* review.

## Checking

### std:checks-report — checks detect and report

- A check reports what differs. It changes nothing in the repository it
  reads.
- The owner chooses what to do about a difference: change the repository,
  change the standard, or record an exception.
- A difference the organization's tooling records as known is reported as
  known, not failed. A rule still marked proposed is reported, never failed.

Why: a check that changes repositories would make choices that belong to
the owner.

Good: `check-docs` prints `FAIL repo-a docs:links README.md: broken link`
and exits non-zero.

Bad: `check-docs` rewrites the broken link in `repo-a` and commits the fix.

*Status:* decided
*Check:* review of the checks themselves.

## The organization's checks

Each rule names the check that enforces it, or says that review does. The
checks are commands of the organization's tooling:

| Check | Checks |
|---|---|
| `check-guides` | Every repository's agent guide ([agent guides](agent-guides.md#checked)) |
| `check-inbox` | Inbox items' file names, status lines and destinations (the inbox pattern, in the organization's tooling guide) |
| `check-docs` | Required documents, ADR indexes, routing rows, links, Mermaid blocks, and that this repository names no project ([documentation](documentation.md), [`std:names-no-project`](#stdnames-no-project--an-entry-names-no-project)) |
| `check-shared` | Files that must stay identical across the C++ repositories ([cpp](../cpp/README.md)) |
| `check-standards` | All of the above, plus the pull request template and the [git](git.md) rules that history can show |

Each check prints one line per repository and rule, with the rule's key
(for example `docs:spec`). The key is the one named in the rule's *Check*
line.
