# Documentation

How documents are kept current and written, which documents each repository
has, and where they go. Each entry names the check that enforces it; a key
such as `docs:spec` is what the check prints ([standards](standards.md)).
The entries under [Proposed](#proposed) are reported by the checks and never
failed.

## Keeping docs current

### docs:same-change — Docs change in the same commit as the code they describe

A change that alters behaviour, an interface, a command, a configuration, a
status or a limit updates the documents that describe it in the same commit.

Why: a document updated later is wrong in between, and often never updated.

Good:

```text
feat(cli): add --dry-run to sync
  src/sync.zig
  docs/cli.md          # documents --dry-run
```

Bad:

```text
feat(cli): add --dry-run to sync
  src/sync.zig
# docs/cli.md still lists the old flags
```

*Status:* decided
*Check:* review.

### docs:one-source — Each fact has one source; link to it, do not copy it

Keep one detailed explanation of a topic in `docs/` and link to it from the
entry points.

Why: copies drift apart, and a reader cannot tell which one is right.

Good:

```markdown
Build and test commands: see [docs/build.md](docs/build.md).
```

Bad:

```markdown
Build: `cmake --preset debug && cmake --build build/debug`
<!-- the same commands, with a different preset, in docs/build.md -->
```

*Status:* decided
*Check:* review.

### docs:routing — Every document is registered in the routing table

A new README, guide or spec gets a row in the repository's context routing
table (in its `AGENTS.md`), or a link from a document that has one.

Why: a document nobody can find from the entry points is not read, and goes
stale unnoticed.

Good:

```markdown
| If the work is about… | Read first |
|---|---|
| Release steps | [docs/release.md](docs/release.md) |
```

Bad:

```text
docs/release.md added; no row in AGENTS.md and no link to it anywhere
```

*Status:* decided
*Check:* a docs check fails on a top-level document missing from the routing table (`docs:routing`).

### docs:status-as-fact — State only what is built as fact

Mark proposals as proposed and date status lines, such as
`Status (2026-12-05): …`. Keep current behaviour, planned work and historical
results apart.

Why: a reader acts on what a document says is true; a plan written as fact
misleads them.

Good:

```markdown
Status (2026-12-05): export to CSV works. Export to Parquet is proposed.
```

Bad:

```markdown
The tool exports to CSV and Parquet.   <!-- Parquet is not built -->
```

*Status:* decided
*Check:* review.

### docs:cross-repo-links — Links across repositories use full GitHub URLs

A link from one repository to a file in another uses
`https://github.com/<organization>/<repo>/blob/<branch>/<path>`, never a
relative path between clones.

Why: relative links between clones work on one machine and break on GitHub.

Good:

```markdown
[spec](https://github.com/example-org/docs/blob/main/tool/specs/spec.md)
```

Bad:

```markdown
[spec](../../docs/tool/specs/spec.md)
```

*Status:* decided
*Check:* review.

### docs:resolvable-references — Comments, user-visible strings, test names and docs cite only what their reader can open

A code comment, a user-visible string (an error, help text, a log message), a
test name or a document cites a decision record, a spec or architecture
section, a requirement, a task, a change or a ticket by its ID or number only
when the reader of that file can follow the citation:

- a link or a path into the same repository, such as
  `docs/adr/0003-header-first.md`;
- a link into a repository or site at least as visible as the file: a public
  repository cites only public places;
- a stable, prefixed ID defined in a document the reader can open from the
  file, such as a plugin's provenance line when its spec project is in the
  same repository
  ([plugins:provenance-lines](../plugins/docs/specs-and-references.md#provenance-lines));
- an outside reference with its own name, such as an RFC's section or a
  clause of a language standard.

Otherwise, state the reason in words: the constraint, and why it holds. This
holds in every language, in build files and scripts, and for code an agent
writes from a task that hands it such IDs. Commit messages, branch names and
pull requests carry the change's ID ([git](git.md)) and are not covered here.

Why: an ID the reader cannot open tells them nothing, and in a public
repository it points at documents they will never see. A reason written out
stays true when the record moves, is renumbered or is kept private.

Good:

```cpp
// Read the header before the body: the body's length is in the header, and a
// body may be larger than the buffer (docs/adr/0003-header-first.md).
TEST_CASE("a body larger than the buffer is read in parts") {
```

Bad:

```cpp
// Header first, per ADR-0012 and spec §4.2 (R14).
TEST_CASE("T-071 regression") {
```

*Status:* decided
*Check:* a check before a repository goes public fails on a decision,
section, requirement, task or change ID in the comments, strings and Markdown
of a public repository (`docs:resolvable-references`). Whether a citation in
a private repository resolves for its reader is review.
*Detect:* search: `ADR[- ]?[0-9]+|§ ?[0-9]|\bP-[0-9]{2,}\b|\b[RTCG]-?[0-9]{1,3}\b`
in comments, strings and Markdown, then judgement: a link the reader can
open, or an outside standard, is allowed.

### docs:links — Check every changed link, command, diagram and claim before finishing

Before a change is finished, check every link, command, diagram and claim it
touches against the files it describes.

Why: a broken link or a stale command is found by the next reader, at a
worse time.

Good:

```markdown
See [the protocol](spec/protocol.md#framing).   <!-- file and anchor exist -->
```

Bad:

```markdown
See [the protocol](spec/protocol.md#frames).    <!-- anchor was renamed -->
```

*Status:* decided
*Check:* a docs check fails on a relative link or anchor that does not resolve (`docs:links`). The rest is review.

## Writing

Diagrams are covered by [docs:mermaid](#diagrams).

### docs:for-newcomers — Write for someone new to the area

Lead with the purpose, define unfamiliar terms and use concrete examples.

Why: the reader who needs a document most is the one who does not know the
area yet.

Good:

```markdown
The scheduler decides which job runs next. A *lease* is the time a worker
holds a job before another may take it, for example 30 seconds.
```

Bad:

```markdown
Leases are renewed via the heartbeat path unless the TTL lapses.
```

*Status:* decided
*Check:* review.

### docs:evidence-for-claims — A claim about results names its evidence and scope

A claim about results, such as an eval or a benchmark, names the evidence
and the scope it supports.

Why: a result without its evidence and scope cannot be checked, and is read
as broader than it is.

Good:

```markdown
Median parse time fell from 41 ms to 29 ms on the 200-file corpus in
`bench/corpus/`, on one machine, release build.
```

Bad:

```markdown
Parsing is now much faster.
```

*Status:* decided
*Check:* review.

## Tone

### docs:tone — Write plainly and precisely; never sell

The reader is in the repository because they want what is in it. Tell them
what it is, what state it is in and how to use it, and stop.

- Write in a moderately academic register: precise, plain and to the point.
  State facts and limits; do not persuade.
- No sales pitch, anywhere: no superlatives ("powerful", "blazing fast",
  "seamless", "best-in-class"), no promises about how the reader will feel,
  no calls to action, no exclamation marks, no emoji in prose.
- Compare with alternatives only to say what differs, with evidence, never
  to rank.
- Say what something does not do as plainly as what it does.

Why: a reader looking for facts has to dig them out of a pitch, and stops
trusting the document.

Good:

```markdown
A key-value store for one process. It keeps data in one file and does not
support concurrent writers.
```

Bad:

```markdown
A blazing-fast, seamless storage engine you'll love! Get started today!
```

*Status:* decided
*Check:* review. A docs check reports, never fails, the marketing words and exclamation marks it finds in `README.md` and `docs/` (`docs:tone`).

## Layers

Each document type answers one question, so the same content is not written
in two of them:

| Document | Captures | Changes when |
|---|---|---|
| PRD | Why the product exists, for whom, and which features it offers. No technical implementation | The product's goals or features change |
| Spec | What the product does and how it behaves now: the living, authoritative description ([The spec](#the-spec)) | A proposal merges |
| Architecture document | How the system is built: its components, their boundaries and how they interact, as built | An architectural proposal merges |
| Verification strategy | How this product is tested and verified: which surfaces get which checks, and its acceptance checks. One per product, with a section for any component that needs its own approach | A proposal changes how the product is verified |
| ADR | One decision: the choice, the alternatives rejected and the reason | Never; a later ADR supersedes it |
| Proposal | One intended change: what will be different. It lists the products it affects, and covers architectural changes too | While it is in flight; once merged it is a closed record |
| Developer documentation | How to use what was built | It is regenerated |

```mermaid
flowchart TD
    proposal["Proposal<br/>one intended change"] -->|merges into| spec
    prd["PRD<br/>why, for whom, which features"] --> spec["Spec<br/>what it does now"]
    spec --> arch["Architecture<br/>how it is built"]
    spec --> verif["Verification strategy<br/>how it is checked"]
    adr["ADRs<br/>why a choice was made"] -.-> spec
    adr -.-> arch
    spec -->|generated from, with the code| dev["Developer documentation"]
```

### docs:layers — Each product has a PRD, a spec, an architecture document, ADRs and a verification strategy, each holding only its own layer

Each product has a PRD for why, a spec for what, an architecture document
for how, ADRs for why a choice was made, and a verification strategy for how
it is checked. Each holds only the question the table above gives it, and
links to the others for the rest.

Why: one question per document keeps each fact in one place; a document
that answers every question is out of date in some part of it.

Good:

```text
scheduler/prd.md
scheduler/specs/spec.md
scheduler/architecture/overview.md
scheduler/verification/strategy.md
scheduler/adrs/0004-lease-renewal.md
```

Bad:

```text
scheduler/design.md   # goals, behaviour, structure and decisions in one file
```

*Status:* decided
*Check:* review.

### docs:spec-is-now — The spec states what is true now

The spec carries no history and no rationale. It links to ADRs for the why.

Why: a spec mixed with history cannot be read as the current truth.

Good:

```markdown
A lease lasts 30 seconds ([ADR 0004](../adrs/0004-lease-renewal.md)).
```

Bad:

```markdown
Leases used to last 10 seconds, but we raised them to 30 after load tests
showed too many expirations.
```

*Status:* decided
*Check:* review.

### docs:adr-holds-decision — An ADR holds the decision and its reasoning, not the design

An ADR does not restate the design. It links to the spec and to the proposal
that prompted it. Its Decision section (see
[templates/adr.md](../templates/adr.md)) is a few paragraphs: the choice and
its reason.

Why: a design written in an ADR becomes a second, frozen copy of the spec.

Good:

```markdown
## Decision
Leases last 30 seconds. See the [spec](../specs/spec.md#leases) and
[proposal 0017](../../proposals/0017-longer-leases.md).
```

Bad:

```markdown
## Decision
The scheduler has three queues, a lease table with columns id, owner,
expires_at, and the renewal loop works as follows: …
```

*Status:* decided
*Check:* review.

### docs:proposal-is-change — A proposal describes the change, not the end state

A proposal spec describes one intended change. Once merged it is a closed
record and is not maintained. A proposal starts from
[templates/proposal.md](../templates/proposal.md), which has a "Decisions for
the owner" section: each decision with its options, a recommendation and its
cost, and the owner's answer recorded in place.

Why: the spec holds the end state; a maintained proposal would be a second
spec.

Good:

```markdown
## What changes
Leases grow from 10 to 30 seconds; the renewal interval stays 5 seconds.
```

Bad:

```markdown
<!-- a merged proposal edited a month later to match the current design -->
```

*Status:* decided
*Check:* review.

### docs:adr-when-lasting — Write an ADR only for a lasting decision

Not every proposal produces an ADR. An ADR is written only when a change
makes a lasting decision; a small fix usually makes none.

Why: ADRs for every fix bury the decisions that matter.

Good: a proposal to change the storage format from JSON to SQLite comes with
an ADR.

Bad: a proposal that fixes an off-by-one in pagination comes with an ADR.

*Status:* decided
*Check:* review.

### docs:methodology-by-scope — Methodology goes where its scope is

What would hold for any product is a standard here, such as
[verification](verification.md). What names one product's components is that
product's verification strategy.

Why: a method kept at the wrong scope is either too specific to reuse or too
general to apply.

Good: "Every bug fix starts with a red test" is in the standards; "the
scheduler's lease logic gets a property test" is in the scheduler's
verification strategy.

Bad: the standards name the scheduler's lease table as a surface to test.

*Status:* decided
*Check:* review.

## Required documents

A component repository is one that holds a product's code.

### docs:readme — A component repository has a README

A component repository has `README.md` at its root
([The README](#the-readme)).

Why: the README is the front page every reader opens first.

Good:

```text
scheduler-core/README.md
```

Bad:

```text
scheduler-core/docs/overview.md   # no README.md at the root
```

*Status:* decided
*Check:* a docs check (`docs:readme`).

### docs:agents — A component repository has an agent guide that names its product

A component repository has `AGENTS.md` at its root, built from the
[component template](../templates/AGENTS.md), and `CLAUDE.md` linking to it
([agent guides](agent-guides.md)). It names the owning product.

Why: agents and people need the repository's rules and routing in one known
place.

Good:

```markdown
# scheduler-core

Part of the scheduler product. …
```

Bad:

```text
CLAUDE.md with its own rules; no AGENTS.md
```

*Status:* decided
*Check:* a docs check (`docs:agents`).

### docs:tests-beside-code — Tests and evals live beside the code they exercise

Tests and evals live beside the code they exercise. A page on how the
repository is tested is generated from the product's verification strategy.

Why: tests kept apart from their code fall out of step with it.

Good:

```text
src/lease.py
tests/test_lease.py
```

Bad:

```text
src/lease.py          # its tests live in another repository
```

*Status:* decided
*Check:* review.

### docs:non-product-repos — A repository that is not a product component changes no spec

A repository that holds no product's code, such as infrastructure, a
website or a set of standards, is not a product component. Its changes
still start with a proposal, but change no spec: its own documents describe
it.

Why: there is no product spec for them to change, but changes still need a
recorded intent.

Good: a change to the website's build starts with a proposal that lists no
affected product.

Bad: a change to the website's build adds a product spec for the website.

*Status:* decided
*Check:* review.

### docs:one-manifest — One manifest says which repositories hold code, are public and are consumed

Which repositories hold code, which are public and which are consumed is
kept in one manifest.

Why: one list, read by every check, cannot disagree with itself.

Good:

```text
scheduler-core  code  private  consumed
website         code  public
```

Bad: one check reads public repositories from a script, another from a
README table.

*Subject:* organization
*Status:* decided
*Check:* review.

## The spec

### docs:spec — Each product's spec has one anchor document

- Each product's specs have one anchor document, `specs/spec.md`:
  the main spec, which states what the product does in its own words.
- The anchor references the specialized spec documents that hold the detail
  of one area, such as a protocol or a data model. A specialized document
  keeps its name and stays in use; the anchor links it and does not copy it.
- A product built from several repositories has one anchor, with a section,
  or a linked document, for each component that needs one.
- A document that is the spec under another name, and not a specialized
  part of it, is folded into the anchor completely, and the links to it are
  updated.
- The spec describes the product as it is. Why it exists, for whom and which
  features it offers belong to the PRD; the structure in depth belongs to
  the architecture document.

Why: a reader starts from one known document and reaches every detail from
it.

Good:

```text
scheduler/specs/spec.md        # links protocol.md and data-model.md
scheduler/specs/protocol.md
scheduler/specs/data-model.md
```

Bad:

```text
scheduler/specs/spec.md
scheduler/specs/design.md      # a second spec under another name
```

*Status:* decided
*Check:* a docs check (`docs:spec`).

### docs:architecture — Each product has an architecture document

Each product has an architecture document in `architecture/`.

Why: the structure in depth needs a home apart from the spec's behaviour.

Good:

```text
scheduler/architecture/overview.md
```

Bad: the component diagram and boundaries are spread across the README and
the spec.

*Status:* decided
*Check:* a docs check (`docs:architecture`).

### docs:adr — Each decision is an ADR in the product's `adrs/`

ADRs are `adrs/NNNN-<title>.md`, one decision each. An ADR is never
changed; a later ADR supersedes it. A new ADR starts from
[templates/adr.md](../templates/adr.md): its header block, then Context,
Decision, Alternatives rejected, Consequences, Revisit when and References. An
accepted ADR has no open points.

Why: a decision with its alternatives and reason stays findable after the
people who made it move on.

Good:

```text
scheduler/adrs/0004-lease-renewal.md
scheduler/adrs/0009-supersede-0004-push-leases.md
```

Bad:

```text
scheduler/adrs/0004-lease-renewal.md   # rewritten in place to the new choice
```

*Status:* decided
*Check:* a docs check (`docs:adr`).

### docs:adr-index — ADRs are indexed

ADRs are indexed in `adrs/README.md`.

Why: the index shows every decision and its state at a glance.

Good:

```markdown
| ADR | Title | Status |
|---|---|---|
| [0004](0004-lease-renewal.md) | Lease renewal | Superseded by 0009 |
```

Bad:

```text
adrs/ has twelve ADRs and no README.md
```

*Status:* decided
*Check:* a docs check (`docs:adr-index`).

## Developer documentation

A repository that others consume exposes the documents below. How the
developer documentation is generated and published is still open
([Generator and hosting](#generator-and-hosting)).

### docs:generated-dev-docs — Developer documentation is generated and served on GitHub Pages

A component repository's developer documentation is generated from its
product's specs and from the code, not
maintained by hand, and served as the repository's GitHub Pages site. GitHub
Pages is generated only for a public repository, so a private one publishes
nothing until it is public ([Publishing](#publishing)).

Why: the specs stay the single source of truth, so nothing is written twice.

Good: the site's "Leases" page is generated from `specs/spec.md#leases` and
the doc comments of `lease.py`.

Bad: `docs/leases.md` restates the spec by hand and drifts from it.

*Status:* decided
*Check:* review.

### docs:public-is-consumed — Treat every public repository as consumed

Treat every public repository, and every one about to become public, as
consumed.

Why: anyone can depend on a public repository, so it needs the documents a
consumer needs.

Good: a repository about to become public gets a quickstart before it does.

Bad: a public repository with no quickstart because "nobody uses it yet".

*Status:* decided
*Check:* review.

### docs:quickstart — A consumed repository has a quickstart

A consumed repository has a quickstart, written by hand.

Why: a new user needs one short path to a first result.

Good:

```text
docs/quickstart.md   # install, one command, its output
```

Bad: the only way to start is to read the full reference.

*Status:* decided
*Check:* a docs check (`docs:quickstart`).

### docs:guides — A consumed repository has guides

A consumed repository has guides, written by hand, one task each.

Why: a reference says what exists; a guide says how to do a task with it.

Good:

```text
docs/guides/retry-failed-jobs.md
docs/guides/custom-storage.md
```

Bad: task instructions scattered through the API reference.

*Status:* decided
*Check:* a docs check (`docs:guides`).

### docs:api-reference — A consumed repository has an API reference generated from source comments

A consumed repository has an API reference generated from comments in the
source, in the form the language guide requires. It goes where the
generator writes it; the generator is not chosen yet
([Generator and hosting](#generator-and-hosting)).

Why: a reference generated from the code it describes cannot drift from it.

Good:

```cpp
/// Renews the lease for `job`. Returns false if it has already expired.
bool renew(JobId job);
```

Bad:

```markdown
<!-- docs/api.md, written by hand -->
renew(job) – renews a job
```

*Status:* decided
*Check:* a docs check reports a missing API reference, never fails, until a generator is chosen (`docs:api-reference`).

### docs:dev-docs-locations — Hand-written developer documents have fixed locations

| Document | Where |
|---|---|
| A quickstart | `docs/quickstart.md` |
| Guides | `docs/guides/` |
| Examples | `examples/` |

Why: fixed places let a reader and a check find them in every repository.

Good:

```text
docs/quickstart.md
docs/guides/
examples/
```

Bad:

```text
GETTING_STARTED.md
doc/howto/
samples/
```

*Status:* proposed
*Check:* review.

## Examples

### docs:examples — Examples are real code that builds and runs

- Examples are real code in an examples directory, not snippets kept only
  in prose.
- They build and run under the repository's verify command, the one its
  `AGENTS.md` names.
- The documentation takes its snippets from them, so a snippet that stops
  working fails the build.

Why: a snippet kept only in prose stops working without anyone noticing.

Good:

```text
examples/retry/main.py           # run by `make verify`
docs/guides/retry.md             # includes examples/retry/main.py
```

Bad:

```markdown
<!-- docs/guides/retry.md -->
    client.retry(job, times=3)   # an API that was renamed last year
```

*Status:* decided
*Check:* a docs check checks that the directory exists (`docs:examples`). That the verify command builds and runs them, and that snippets come from them, is review.

## Publishing

### docs:publishing — Only a public repository publishes developer documentation

Developer documentation is published to a hosted site. Only a public
repository publishes.

Why: a private repository's documentation must not appear on a public site.

Good: a public library's reference is served from its GitHub Pages site.

Bad: a private service's API reference is uploaded to a public site.

*Status:* decided
*Check:* review. Nothing publishes developer documentation yet ([Generator and hosting](#generator-and-hosting)).

## Public and private repositories

Some repositories are public and some are private. What a public
repository carries, and what it may name or link, follows from that.

### docs:public-content — A public repository carries nothing about the business

A public repository carries nothing about strategy, revenue, funding,
competitors or anyone's employer.

Why: a public repository is read by anyone, for as long as it exists.

Good:

```markdown
## Status
Parsing and validation work. Streaming input is not supported.
```

Bad:

```markdown
## Status
Parsing works. Next quarter we target the enterprise segment ahead of
our main competitor.
```

*Status:* decided
*Check:* review.

### docs:private-links — A public repository never links to or names a private one

A public repository never links to or names a private repository, in any
file: routing tables, examples, sources and history included.

Why: a private repository's name and links leak what the organization keeps
private, and the links are dead for every outside reader.

Good:

```markdown
| Product specs | Kept by the organization; not public |
```

Bad:

```markdown
| Product specs | [docs-repo](https://github.com/example-org/docs-repo/tree/main/tool) |
```

*Status:* decided
*Check:* a docs check fails on a link to a private repository in a public repository (`docs:private-links`). That a public repository names no private one is review.

### docs:private-routing — Routing into private documents lives in a private guide

Routing into private documents, such as an owning product's specs or
architecture, is kept in a guide in a private repository, not in the public
repositories it routes from.

Why: the routing has to name private repositories, so it can live only in a
private one.

Good: a public repository's `AGENTS.md` says "the product's specs are not
in this repository"; a private guide maps the product to its spec folder.

Bad: a public repository's `AGENTS.md` lists the path of its product's spec
in a private repository.

*Status:* decided
*Check:* review.

## Diagrams

### docs:mermaid — Explain structure and flow with Mermaid diagrams kept in step with the code

- Use Mermaid diagrams to explain structure and flow wherever they help: a
  workflow, a state machine, an ownership boundary.
- Keep diagrams in step with the code they describe.

Why: a diagram shows structure faster than prose, and Mermaid is text that
is reviewed and diffed with the code.

Good:

```mermaid
stateDiagram-v2
    [*] --> Queued
    Queued --> Leased
    Leased --> Done
    Leased --> Queued: lease expired
```

Bad:

```text
docs/states.png   # a screenshot; the "Retrying" state was removed last year
```

*Status:* decided
*Check:* a docs check parses every Mermaid block where a Mermaid parser is installed, and says so where none is (`docs:mermaid`). Where a diagram would help is review.

## Repository files

Every repository uses the same files in the same places, so a reader who
knows one knows them all.

## The root

The root holds these documents:

| File | Holds | Required in |
|---|---|---|
| `README.md` | The front page ([The README](#the-readme)) | Every repository |
| `AGENTS.md`, with `CLAUDE.md` linking to it | Rules and routing for agents and people working in it ([agent guides](agent-guides.md)) | Every repository |
| `LICENSE` | The licence; GitHub detects it only at the root | Every public repository |
| `CHANGELOG.md` | What changed in each release, newest first, with an `## Unreleased` section | Every repository that tags releases |
| `CONTRIBUTING.md` | How someone outside contributes ([docs:contributing](#contributing)) | Every public repository that holds code |

### docs:root-files — The root holds only the listed documents

The root holds the documents in the table above and no others.
`CODE_OF_CONDUCT.md` and `SECURITY.md` are kept once for the organization
([Community files](#community-files)). Every other document goes in `docs/`.

Why: a root full of documents hides the few every reader needs.

Good:

```text
README.md  AGENTS.md  CLAUDE.md  LICENSE  CHANGELOG.md  CONTRIBUTING.md
docs/design-notes.md
```

Bad:

```text
README.md  AGENTS.md  CLAUDE.md  DESIGN_NOTES.md  TODO.md
```

*Status:* decided
*Check:* a docs check fails on any other Markdown file at the root (`docs:root-files`).

### docs:license — Every public repository has a LICENSE at its root

Every public repository has a `LICENSE` file at its root.

Why: GitHub detects the licence only at the root, and without one nobody may
use the code.

Good:

```text
LICENSE
```

Bad:

```text
docs/LICENSE.txt
```

*Status:* decided
*Check:* a docs check fails on a missing `LICENSE` (`docs:license`).

### docs:changelog — A repository that tags releases keeps a CHANGELOG

Every repository that tags releases has `CHANGELOG.md` at its root. It records what changed in each release, newest first, with an
`## Unreleased` section.

Why: a user upgrading needs to know what changed without reading the
history.

Good:

```markdown
## Unreleased
- Add `--dry-run` to `sync`.

## 1.2.0
- Retry failed jobs.
```

Bad:

```markdown
## 1.0.0
- First release.
## 1.2.0
- Retry failed jobs.
```

*Status:* decided
*Check:* a docs check fails on a missing `CHANGELOG.md` (`docs:changelog`).

## The README

### docs:readme-sections — The README has its required sections, in order

The README is the front page, not the manual. It says what the repository
is, what state it is in, how to start, and where everything else is. It has
these parts, in this order:

1. `# <name>`, then one paragraph: what it is and what it is for, in plain
   terms ([docs:tone](#tone)).
2. `## Status`: what works today, what does not, and the date. Not in a
   repository without code.
3. `## Getting started`: how to install or build it and one first use,
   taken from `examples/` where there is one. Not in a repository without
   code.
4. `## Documentation`: a table linking the documents in `docs/` a reader
   needs, a link to the owning product's specs first. This table is the
   index of `docs/`; there is no `docs/README.md`.
5. `## License`: one line naming the licence and linking `LICENSE`. Only
   where there is a `LICENSE`.

Other sections may come between 3 and 4 when a reader needs them before the
documentation (requirements, a short layout table). A template is in
[templates/repository-README.md](../templates/repository-README.md).

Why: a reader who knows one README finds the same thing in the same place in
every other.

Good:

```markdown
# jobq
A job queue for one host, backed by SQLite.
## Status
## Getting started
## Documentation
## License
```

Bad:

```markdown
# jobq
## Documentation
## Features
## Getting started
```

*Status:* decided
*Check:* a docs check fails when a required section is missing or out of order (`docs:readme-sections`). Whether each part holds only its own content is review.

### docs:readme-length — The README stays under 300 lines

The README stays under 300 lines. Feature tours, full command or API
references, architecture, roadmaps and history go in `docs/` and are linked.

Why: a front page that is also the manual is too long to be either.

Good:

```markdown
## Documentation
| Topic | Document |
|---|---|
| Commands | [docs/cli.md](docs/cli.md) |
```

Bad:

```markdown
## Commands
### sync
… 400 lines of command reference …
```

*Status:* decided
*Check:* a docs check fails when the README is over 300 lines (`docs:readme-length`).

## CONTRIBUTING

### docs:contributing — A public repository that holds code has a short CONTRIBUTING

`CONTRIBUTING.md` is short and specific to the repository:

- The prerequisites: the pinned toolchain and optional tools.
- How to build and test: it links the "verify before reporting done"
  commands in `AGENTS.md` rather than repeating them, so they have one
  source.
- The pull request rules: one change per pull request, a branch named by
  intent, the CHANGELOG entry, the verification result.
- Where to report a bug, and that security issues go by the
  [security policy](#community-files).

A template is in [templates/CONTRIBUTING.md](../templates/CONTRIBUTING.md).

Why: an outside contributor needs the few rules that differ here, not a
copy of the agent guide.

Good:

```markdown
## Build and test
Run the commands under "Verify before reporting done" in
[AGENTS.md](AGENTS.md).
```

Bad:

```markdown
## Build and test
cmake --preset debug && ctest   <!-- a second copy that drifts -->
```

*Status:* decided
*Check:* a docs check fails on a missing `CONTRIBUTING.md` (`docs:contributing`). Its content is review.

## Community files

### docs:community — The code of conduct and security policy live once, in `.github`

`CODE_OF_CONDUCT.md` and `SECURITY.md` live once, in the organization's
public `.github` repository. GitHub shows them in every repository that has
no file of its own, so they are the same everywhere by construction. A
repository keeps its own `SECURITY.md` only to add what is specific to it,
such as the scope of its attack surface, and its own `CODE_OF_CONDUCT.md`
never.

Why: one copy cannot differ between repositories.

Good:

```text
.github/CODE_OF_CONDUCT.md
.github/SECURITY.md
service/SECURITY.md    # adds: the admin API is out of scope
```

Bad:

```text
service/CODE_OF_CONDUCT.md   # a copy, edited
```

*Subject:* organization
*Status:* decided
*Check:* a docs check fails when `.github` lacks either file and reports a repository's own copy (`docs:community`). Whether a copy adds anything is review.

## docs/

Everything a reader needs beyond the README is in `docs/`:

| Kind | Location |
|---|---|
| What the product does, how it is built, why a choice was made | The product's spec, architecture document and ADRs ([Layers](#layers)), kept in one place for the product |
| Developer documentation, in a consumed repository | `docs/quickstart.md`, `docs/guides/`, the generated API reference ([Developer documentation](#developer-documentation)) |
| One topic in depth for a developer: CLI usage, dependencies, toolchain, release | `docs/<topic>.md`. A topic that states behaviour, such as a data model or a protocol, is part of the spec |
| API contracts | In the code, in the form the language guide requires (Doxygen `///` for C++) |

### docs:docs-dir — Everything beyond the README goes in `docs/`, by the table above

Every document a reader needs beyond the README is in `docs/`, at the
location the table above gives for its kind.

Why: one place for every document, sorted by kind, is where a reader looks.

Good:

```text
docs/cli.md
docs/release.md
```

Bad:

```text
notes/cli.md
RELEASE_PROCESS.md
docs/protocol.md     # states behaviour: belongs in the spec
```

*Status:* decided
*Check:* the layer and developer documentation checks above; `docs:routing` for registration.

## Dated working material

### docs:dated — Dated working material stays out of component repositories

Assessments, reviews of a pull request, handoffs, session notes, plans and
eval results describe a moment, not the component. They do not go in a
component repository:

- Eval and test-run results, and assessments of a run, go where the runs
  are kept, outside the component repository.
- A dated document that ADRs or a spec still cite as evidence (an
  assessment, an old build brief) moves to the same place as the run
  records, keeping its name and anchors, and the citations link there.
- Handoffs, plans and open items go in the tracker or ledger the team keeps
  for work in flight.
- What stays true after the moment passes becomes an ADR, a spec section or
  a guide.

Why: dated material reads as current long after it stops being true.

Good:

```text
docs/cli.md
```

Bad:

```text
docs/reviews/pr-118.md
docs/plans/2026-q4.md
```

*Status:* decided
*Check:* a docs check fails on a tracked directory or file under `docs/` named for dated material (`assessments`, `reviews`, `handoff`, `notes`, `plans`, `sessions`) (`docs:dated`).

## Proposed

Nothing in this section is decided. A check reports these rules and never
fails on them.

### docs:order-of-authority — When documents disagree, the higher one is right

When one product's documents disagree, the one higher in this list is right,
and the lower one is fixed:

1. An accepted ADR.
2. The spec.
3. The architecture document.
4. The README and the developer documentation.

Each type answers its own questions ([Layers](#layers)): the PRD is right
about why, for whom and which features; the ADRs, spec and architecture are
right about what the product does and how it is built. Between the spec and
the code, the change's evaluation against its proposal decides. A
disagreement found between any two documents is reported.

Why: without an order, a disagreement is fixed in whichever document the
reader happened to open.

Good: the README says leases last 10 seconds, the spec says 30; the README
is fixed and the disagreement reported.

Bad: the spec is changed to 10 seconds to match the README.

*Status:* proposed
*Check:* review.

### docs:diagrams — An architecture document has a parts diagram and one per main flow

An architecture document has at least one diagram of the system's parts, and
one sequence or state diagram for each main flow.

Why: the parts and main flows are what a reader of an architecture document
most needs to see.

Good:

```markdown
## Parts
(flowchart of api, scheduler, store)
## Submitting a job
(sequence diagram)
```

Bad:

```markdown
## Parts
The system has an API, a scheduler and a store, which talk to each other.
```

*Status:* proposed
*Check:* a docs check reports, never fails (`docs:diagrams`). Which flows are main is review.

### docs:prd-acceptance-scenarios — PRD features have Given/When/Then scenarios where testable

Each feature in a PRD has acceptance scenarios in Given/When/Then form, tied
to the requirement's ID, only where a test or an acceptance check can be
mapped to it.

Why: a scenario tied to a requirement makes the requirement checkable.

Good:

```markdown
R-4: Given a job whose lease expired, when a worker polls, then it receives
that job.
```

Bad:

```markdown
R-4: Expired jobs are handled gracefully.
```

*Status:* proposed
*Check:* review.

### docs:shape — The required documents scale with the project's shape

The required documents scale with the project's [shape](../shapes/README.md).
Every cell below is proposed, including the cells that only restate a
decided rule for that shape.

| Shape | `README.md`, `AGENTS.md` | Spec, architecture, ADRs | Quickstart, guides, examples (if consumed) | API reference (if consumed) |
|---|---|---|---|---|
| Library | Required | Required | Required | Required, from source comments |
| Command-line tool | Required | Required | Required | Ask: whether the command reference (commands, exit codes) is the API reference |
| Service | Required | Required | Required | Required |
| Workflow | The host repository's | The host repository's | Workflows are the examples of their host | The host's |
| Desktop or mobile app | Required | Required | Ask | Ask |
| Agent plugin | Required | Required | Required | Ask: a plugin has no source comments to generate from |
| Test harness | Required | Required | Required | Ask, as for a command-line tool |
| Website | Required | Required as written, because it holds code; ask whether that is meant | Required as written if it is public; ask whether that is meant | Ask |
| Documents only (no code) | Required | Not required | Not required | Not required |

A repository with more than one shape meets the requirements of each.

Why: a documents-only repository needs less than a consumed library.

Good: a library that is also a command-line tool has an API reference and a
command reference.

Bad: a documents-only repository is failed for lacking a quickstart.

*Status:* proposed
*Check:* a docs check reports, never fails (`docs:shape`), reading each repository's shapes from the manifest ([docs:one-manifest](#required-documents)).

## Generator and hosting

Each public component repository's developer documentation is served as its
own GitHub Pages site ([docs:generated-dev-docs](#developer-documentation)).
Prefer the generator that ships with the language's toolchain, so the site
needs nothing new installed:

| For | Generators to consider |
|---|---|
| C++ API reference | Doxygen HTML from a publishing profile beside the [lint profile](../cpp/Doxyfile.lint) ([cpp comments](../cpp/docs/comments.md)) |
| Lua API reference | A hand-written reference of the host surfaces; Lua files take plain `--` comments ([lua style](../lua/docs/style.md)) |
| Python API reference | `pydoc`, which ships with CPython ([python comments](../python/docs/comments.md)) |
| Zig API reference | Zig's autodoc (`-femit-docs`) from a `zig build docs` step ([zig comments](../zig/docs/comments.md)) |
| Agent plugins | The skills, agents and references rendered as pages; the Markdown is the product ([plugins](../plugins/README.md)) |
| The site | A static site generator that wraps the references above, or the reference's own HTML on its own |

Adding a generator that is not yet used anywhere is a decision for whoever
owns the standards, made before the first site is built.

Only a public repository publishes ([docs:publishing](#publishing)), so a
consumed private repository publishes nothing until it is public. Until a
choice is made, nothing checks the generator; a docs check reports a missing
API reference, never fails ([docs:api-reference](#developer-documentation)).
