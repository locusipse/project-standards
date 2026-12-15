# Setting, applying and checking standards

How a rule that holds in more than one repository is set, how the
repositories come to follow it, what checks it, and the form every rule in
these guides takes.

```mermaid
flowchart LR
    need[A session needs a rule<br/>the standards lack] --> propose[Propose it here,<br/>in a draft pull request]
    propose --> merged[Merged here]
    merged --> apply[Applied: one draft pull<br/>request per repository]
    merged --> check[Checks detect<br/>and report]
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
*Check:* review | <kind of check> (`<area>:<name>`)
*Detect:* lint | search | judgement: …
*Subject:* catalog | organization | repository | component
*Applies:* <shapes>; scope: <scopes>; capability: <alternatives>
*Since:* <version>
*Changed:* <version>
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
  consumer checks, never failed. Invalid catalog syntax always fails,
  including inside a proposal. This tests the entry format independently
  of whether a consumer follows its recommendation.
- ***Subject:*** defaults to `repository` for general areas except `shapes`,
  and `component` for shapes and opt-in areas. Use `catalog` for the guides
  themselves and `organization` for shared administration. Consumer queries
  exclude both of those subjects.
- ***Check:*** says what enforces the rule: `review`, or the kind of check
  that does, such as `lint`, `a docs check` or `a git history check`, with
  the rule's ID as the key the check prints.
- ***Detect:*** is optional; see [`std:detect-line`](#stddetect-line--a-detect-line-says-where-the-rule-may-be-broken).
- ***Applies:*** is optional; see [`std:applies-line`](#stdapplies-line--an-applies-line-narrows-a-rule-to-shapes-and-scopes).
- ***Since:*** and ***Changed:*** are optional; see [`std:since-line`](#stdsince-line--a-rule-added-or-changed-after-the-first-release-says-in-which-version).

Real examples of code that follows or breaks a rule are not kept here.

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

*Subject:* catalog
*Status:* decided
*Check:* review.

### std:names-no-project — an entry names no project

An entry, and every other file in this repository, names no repository, no
GitHub organization or user, no commit and no path inside a particular
repository. Snippets are invented for the rule. Which repositories follow
a guide, and where a rule is followed or broken in real code, are kept
outside the standards.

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

*Subject:* catalog
*Status:* decided
*Check:* a docs check (`docs:standards-no-project`).

### std:detect-line — a *Detect* line says where the rule may be broken

A rule that code can break may carry a *Detect:* line beside its *Check:*
line. *Check:* says what enforces the rule; *Detect:* says how to find the
places that may break it, so a search can list candidates to refactor. It gives one of:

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

*Subject:* catalog
*Status:* proposed
*Check:* review.

## Setting and applying a rule

### std:guides-self-sufficient — every rule is followable from the guides alone

A session that runs no check can follow every rule by reading the guides.
The checks enforce the rules and hold none of them.

Why: a rule that lives only in a check script is invisible to anyone who
does not run it.

Good: a check prints `docs:links`, and the rule `docs:links` in the
documentation guide says what it requires.

Bad: a check fails on a rule that no guide states.

*Subject:* catalog
*Status:* decided
*Check:* review.

### std:set-here-first — a rule is set here first and applied second

- A new or changed rule for more than one repository is merged here before
  any repository is changed to follow it.
- Applying it is separate work: one draft pull request per repository.
- A session that wants a rule the standards lack proposes it here, in a
  draft pull request, and does not apply it in its own repository first.

Why: a rule applied before it is agreed spreads one session's choice to
every repository, and a rule merged here gives every repository the same
text to follow.

Good: a pull request here adds `py:no-bare-except`; after it merges, one
draft pull request per repository applies it.

Bad: a session adds a new lint to its own repository and copies it into
two others before proposing it here.

*Subject:* catalog
*Status:* decided
*Check:* review.

### std:exceptions-recorded — an exception is recorded in the repository's guide

A repository that needs a different rule records the exception and its
reason in its own guide. If the exception should apply everywhere, the standard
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

## The index, versions and profiles

How a rule is found by a program, how a repository says which rules it
follows, and how it learns that they changed.

### std:areas — every rule belongs to one area, general or opt-in

The part of a rule's ID before the colon is its area. An area is one of two
kinds:

| Kind | Areas | A repository follows it |
|---|---|---|
| General | `agents`, `deps`, `docs`, `git`, `log`, `shapes`, `std`, `verify` | for matching subjects |
| Opt-in | `cpp`, `go`, `lua`, `plugins`, `python`, `shell`, `sql`, `swift`, `typescript`, `zig` | when its profile names the area |

A new area is added to this table in the pull request that adds its first
rule.

Why: a program that selects the rules for one repository needs to know which
areas hold for every repository and which only for those that use them.

Good:

```markdown
### sql:migration-pairs — Each schema change is one versioned up and down pair
```

Bad:

```markdown
### database:migration-pairs — Each schema change is one versioned up and down pair
```

*Subject:* catalog
*Status:* decided
*Check:* an index check (`std:rule-entry`) fails on an area this table lacks.
*Detect:* lint: `make check`.

### std:applies-line — an *Applies* line narrows a rule to shapes and scopes

A rule holds for every shape and every scope unless it carries an *Applies:*
line. The line lists the shapes the rule holds for, then, after a semicolon
and `scope:`, the scopes. An optional `capability:` group lists alternatives. Omit any
group to leave that dimension unrestricted. Match at least one name in
each supplied group. Use each group at most once.

- Capabilities are `http-api` and `rpc-api` for providers, `http-client` for
  callers, `multi-tenant` for shared tenancy, and `persistence` for durable
  data. Declare all that the component uses.

- Shapes are the names in the [shapes table](../shapes/README.md): `cli`,
  `library`, `service`, `workflow`, `app`, `web-app`, `plugin`,
  `test-harness`.
- Scopes are the names in [scopes](../shapes/README.md#scopes):
  `vertical-slice`, `production`.

Why: a rule about exit codes means nothing for a library, and a rule about
zero-downtime migration costs a first vertical slice more than it returns;
without the line a reader or a program must guess which rules to skip.

Good:

```markdown
*Status:* decided
*Check:* review.
*Applies:* cli, test-harness
```

Bad:

```markdown
*Status:* decided
*Check:* review. This one is only for command-line tools, really.
```

*Subject:* catalog
*Status:* decided
*Check:* an index check (`std:rule-entry`) fails on a shape or scope the
tables lack.
*Detect:* lint: `make check`.

### std:rule-index — the catalog has a generated index, and it is current

`index/rules.json` lists every rule: its ID, title, file and anchor, status,
what checks it, how to detect a break, the shapes and scopes it applies to,
the version it arrived or changed in, and a digest of its text.
[index/README.md](../index/README.md) describes the fields. `make index`
writes it from the entries and `make check` fails when it is stale or when
an entry breaks [the form](#the-rule-entry). The guides remain the source: the
index states nothing they do not.

Why: 400 rules in Markdown can be read by a person a file at a time; a
program choosing the rules for one repository, or the rules that changed
since a version, needs them as data.

Good:

```sh
$ make check
ok: … at version 0.1.0
```

Bad:

```sh
$ git commit -m "docs(python): add python:no-mutable-defaults"   # index not rebuilt
$ make check
FAIL std:rule-index index/rules.json is stale; run `make index`
```

*Subject:* catalog
*Status:* decided
*Check:* an index check (`std:rule-index`).
*Detect:* lint: `make check`.

### std:versions — the catalog is released under a version

`VERSION` at the root holds the catalog's version, `MAJOR.MINOR.PATCH`, and
each release is tagged `v<version>` on the default branch with its entry in
`CHANGELOG.md` ([`docs:changelog`](documentation.md)).

- **Patch**: wording, snippets, links; no rule asks anything new.
- **Minor**: a rule is added, a proposed rule is decided, or a rule's
  detection or check instructions change, or applicability narrows.
- **Major**: a decided rule is removed, reversed, strengthened or extended
  to more consumers, including by a default change. A breaking index format
  change also increments `schema_version` independently. When several
  categories apply, use the largest bump.

The changelog entry names every rule added, changed or removed by its ID.

Why: a repository that records the version it follows can ask exactly what
changed since, instead of reading the whole catalog again.

Good:

```markdown
## 0.2.0
- Added: `python:no-mutable-defaults`.
- Decided: `lua:line-width`.
```

Bad:

```markdown
## 0.2.0
- Various Python and Lua updates.
```

*Subject:* catalog
*Status:* proposed
*Check:* review; an index check (`std:rule-entry`) fails when `VERSION` is
not a version.

### std:since-line — a rule added or changed after the first release says in which version

A rule added after version 0.1.0 carries `*Since:* <version>`. A rule whose
requirement changes carries `*Changed:* <version>`, updated at each such
change. A rule with neither line is as it was at 0.1.0. The index also
carries a digest of each entry's text, so a change that forgot its line still
shows between two versions of the index.

Why: the lines let a reader see at the rule itself how new it is; the digest
makes the same question answerable by a program.

Good:

```markdown
*Status:* decided
*Check:* lint (`python:no-mutable-defaults`).
*Since:* 0.2.0
```

Bad:

```markdown
*Status:* decided (new this month)
```

*Subject:* catalog
*Status:* proposed
*Check:* an index check (`std:rule-entry`) fails on a *Since:* or *Changed:*
value that is not a version.

### std:profile-recorded — a profile records the catalog version and component boundaries

Record the catalog version and each component's path, areas, shape,
scope and applicable capabilities in one place. A workspace can own the
pin and profiles centrally. Members need no profile files or links to
workspace configuration. A standalone project can keep its own profile.
The [profile reference](../index/README.md#profiles) defines path selection.

Why: a single pin and explicit component boundaries make the same query
repeatable for an agent, an author and a reviewer.

Good:

```toml
schema_version = 1
version = "0.1.0"

[[component]]
path = "."
areas = ["python", "sql"]
shape = "cli"
scope = "production"
capabilities = ["persistence"]
```

Bad: the guide says “follow the current standards” with no version or
component boundaries.

*Status:* proposed
*Check:* review the declared areas and capabilities against the code.
*Detect:* judgement: compare the selected components with the build targets.

## Checking

### std:checks-report — checks detect and report

- A check reports what differs. It changes nothing in the repository it
  reads.
- The owner chooses what to do about a difference: change the repository,
  change the standard, or record an exception.
- A difference recorded as an exception is reported as known, not failed. A rule still marked proposed is reported, never failed.

Why: a check that changes repositories would make choices that belong to
the owner.

Good: a docs check prints `FAIL repo-a docs:links README.md: broken link`
and exits non-zero.

Bad: a docs check rewrites the broken link in `repo-a` and commits the fix.

*Subject:* catalog
*Status:* decided
*Check:* review of the checks themselves.
