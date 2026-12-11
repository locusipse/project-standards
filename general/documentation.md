# Documentation

How we keep documents current, how we write them, which documents each
repository has and where they go. The rules under [Layers](#layers) to
[Diagrams](#diagrams) were **decided** by the owner on 2026-12-06,
[Tone](#tone) and [Repository files](#repository-files) on 2026-12-09,
[Public and private repositories](#public-and-private-repositories) on
2026-12-10, and on 2026-12-09 the owner moved specs, architecture documents,
verification strategies and ADRs into the product repository ([Layers](#layers),
[Required documents](#required-documents)). The rules under
[Proposed](#proposed) are **proposed** until the owner confirms them.
Where each repository stands against them is in
[adoption.md](adoption.md#documentation-layers-and-developer-documentation).

Each rule says what checks it. The organization's checks are listed in
[standards](standards.md#the-organizations-checks); a rule key such as
`docs:spec` is what the check prints.

## Keeping docs current

- **Same change as the code.** A change that alters behaviour, an interface,
  a command, a configuration, a status or a limit updates the docs that
  describe it in the same commit.
- **One source of truth per fact.** Link to it; don't copy it. Keep one
  detailed explanation in `docs/` and link to it from the entry points.
- **Register every doc.** A new README, guide or spec gets a row in the
  repository's context routing table (in its `AGENTS.md`) or a link from a
  document that has one.
- **State what is built, not what is planned, as fact.** Mark proposals as
  proposed and date status lines (`Status (2026-12-05): …`). Keep current
  behaviour, planned work and historical results apart.
- **Links across repositories use GitHub URLs**
  (`https://github.com/locusipse/<repo>/blob/<branch>/<path>`). Relative links
  between clones break on GitHub.
- **Check before finishing.** Check every changed link, command, diagram and
  claim against the files it describes.

*Check:* the organization's `check-docs`
fails on a top-level document missing from the routing table (`docs:routing`)
and on a relative link or anchor that does not resolve (`docs:links`). The
rest is checked by review.

## Writing

- Write for someone new to the area. Lead with the purpose, define unfamiliar
  terms, and use concrete examples.
- Use Mermaid diagrams to explain structure and flow wherever they help: a
  workflow, a state machine, an ownership boundary. See [Diagrams](#diagrams).
- For claims about results (evals, benchmarks), name the evidence and the
  scope it supports.

*Check:* review.

### Tone

**Decided** by the owner on 2026-12-09.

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

*Check:* review. The organization's `check-docs`
reports, never fails, the marketing words and exclamation marks it finds in
`README.md` and `docs/` (`docs:tone`).

## Layers

**Decided** by the owner on 2026-12-09 (change P-53),
replacing the layout decided on 2026-12-06. Every
product's authoritative documents live in the organization's private
product repository ([Public and private
repositories](#public-and-private-repositories)), under the owning product.
A repository is an implementation unit, not a product boundary: it can split
or merge as a project grows, and one product can be built from several
repositories. Documents kept in the product repository do not move when a
repository's boundary does, and one change updates them in one place.

A **utility** is a component with no product vision of its own: no one
would want it except to build or use one of the products, as with a shared
command-line library or an installer. It owns itself, and wherever these
standards say *product*, a utility is one too: it has a folder in the product
repository at `utilities/<utility>/` with the same documents, including a PRD, and
where a path reads `<product>/` a utility's reads `utilities/<utility>/`. Its consumers' needs set
its requirements, and its PRD names those consumers and states the
requirements and non-goals a rewrite from the spec alone would lose. It has
no positioning or roadmap of its own; its order follows its consumers'. The
product repository's product map marks each owner's kind.

Each document type answers one question, so the same content is not written
in two of them:

| Document | Captures | Changes when | Where |
|---|---|---|---|
| PRD | Why the product exists, for whom, and which features it offers. No technical implementation | The product's goals or features change | The product repository, `<product>/prd.md` |
| Spec | How the product behaves and is built now: the living, authoritative description ([The spec](#the-spec)) | A proposal merges | The product repository, `<product>/specs/` |
| Architecture document | The structure of the system in depth: its components, their boundaries and how they interact, as built | An architectural proposal merges | The product repository, `<product>/architecture/` |
| Verification strategy | How this product is tested and verified: which surfaces get which checks, and its acceptance checks. One per product, with a section for any component that needs its own approach | A proposal changes how the product is verified | The product repository, `<product>/verification/` |
| ADR | One decision: the choice, the alternatives rejected and the reason | Never; a later ADR supersedes it | The product repository, `<product>/adrs/`, in the folder of the product it decides for |
| Proposal spec | One intended change: what will be different. It lists the products it affects, and covers architectural changes too (the organization's tooling guide holds the change process) | While it is in flight; once merged it is a closed record | The product repository, `proposals/` |
| Developer documentation | How to use what was built | It is regenerated | The component repository ([Developer documentation](#developer-documentation)) |

The owner chose the folder names `specs/`, `architecture/`, `verification/`
and `adrs/` on 2026-12-09, with `<product>/prd.md` staying a file, and every
product in the product repository gets them.

Three rules keep the types apart:

- **The spec states what is true now.** It carries no history and no
  rationale, and links to ADRs for the why.
- **The ADR holds the decision and its reasoning.** It does not restate the
  design; it links to the spec and to the proposal that prompted it.
- **The proposal describes the change, not the end state.** Once merged it
  is a closed record and is not maintained.

Not every proposal produces an ADR. An ADR is written only when a change
makes a lasting decision; a small fix usually makes none.

Methodology splits by scope. What would hold for any product is a standard
here, such as [verification](verification.md). What names one product's
components is that product's verification strategy, in the product
repository. How the work itself moves (the change pipeline, the inbox, the
work ledger) is the organization's methodology, kept with its tooling,
linking the standards it follows.

```mermaid
flowchart TD
    proposal["Proposal spec, proposals/<br/>one intended change"] -->|merges into| spec
    prd["PRD, &lt;product&gt;/prd.md<br/>why, for whom, which features"] --> spec["Spec<br/>how it behaves and is built now"]
    spec --> arch["Architecture<br/>structure in depth"]
    spec --> verif["Verification strategy<br/>how it is checked"]
    adr["ADRs<br/>why a choice was made"] -.-> spec
    adr -.-> arch
    spec -->|generated from, with the code| dev["Developer documentation<br/>in the component repository"]
```

*Check:* review, until the organization's `check-docs` reads the product
repository. Today it checks the earlier layout (`docs:spec`,
`docs:architecture`, `docs:adr`, `docs:adr-index`) in each component
repository whose product has not moved, and reads the product repository for
one that has; [adoption.md](adoption.md#specs-in-the-product-repository) says what holds until each
product has moved.

### Moving to the product repository

- Work already in flight when a product moves finishes under the earlier
  layout. Its documents move with the rest afterward.
- Until a product's documents have moved, its component repositories'
  `docs/spec.md`, architecture document and `docs/adr/` stay authoritative
  under the rules of 2026-12-06 and 2026-12-07.
- Moved files are copied fresh: the first commit in the product repository names the
  source repository and commit, where the earlier history stays.
- ADRs keep their numbers and gain a prefix naming their source repository,
  so existing references stay valid. The form of the prefix is
  **proposed**: `<repository>-NNNN-<title>.md`.

*Check:* review.

## Required documents

A component repository, one that holds a product's code, keeps:

| Document | Where |
|---|---|
| `README.md` | Repository root ([The README](#the-readme)) |
| `AGENTS.md`, with `CLAUDE.md` linking to it, built from the [component template](../templates/AGENTS.md) | Repository root ([agent guides](agent-guides.md)). It names the owning product; the organization's tooling guide routes to that product's spec folder ([Public and private repositories](#public-and-private-repositories)) |
| Developer documentation, generated from the product's specs and the code | Served as the repository's GitHub Pages site once the repository is public ([Developer documentation](#developer-documentation), [Publishing](#publishing)) |
| Tests and evals | Beside the code they exercise. A page on how the repository is tested is generated from the product's verification strategy |

It keeps no spec, architecture document or ADR of its own. Each product
folder in the product repository holds the rest:

| Document | Where |
|---|---|
| The PRD | `<product>/prd.md` |
| The spec, its anchor and the documents it links | `<product>/specs/` ([The spec](#the-spec)) |
| The architecture document | `<product>/architecture/` |
| The verification strategy | `<product>/verification/` |
| ADRs and their index | `<product>/adrs/NNNN-<title>.md`, indexed in `<product>/adrs/README.md` |

The repositories of the organization's tooling, its infrastructure and its
site, and project-standards, are not product components. Their changes still start with a proposal, but
change no spec: their standards and methodology documents describe them.

Which repositories hold code, which are public and which are consumed is
kept in one manifest of the organization's tooling.

### The spec

**Decided** by the owner on 2026-12-07; its place moved to the product
repository on 2026-12-09.

- Each product's specs have one anchor document, `<product>/specs/spec.md`:
  the main spec, which states what the product does in its own words.
- The anchor references the specialized spec documents that hold the detail
  of one area, such as the engine's protocol or data model. A specialized
  document keeps its name and stays in use; the anchor links it and does not
  copy it.
- A product built from several repositories has one anchor, with a section,
  or a linked document, for each component that needs one.
- A document that is the spec under another name, and not a specialized
  part of it, is folded into the anchor completely, and the links to it are
  updated.
- The spec describes the product as it is. Why it exists, for whom and which
  features it offers belong to the PRD; the structure in depth belongs to
  the architecture document.

*Check:* review. The organization's `docs:spec` checks the earlier
`docs/spec.md` until it is changed to read the product repository.

*Check:* the organization's `check-docs`
(`docs:readme`, `docs:agents`). The organization's `check-guides`
checks the agent guide itself.

## Developer documentation

**Decided** by the owner on 2026-12-09: a component repository's developer
documentation is generated from its product's specs in the product
repository and from the code, not maintained by hand, and served as the repository's GitHub Pages
site. GitHub Pages is generated only for a public repository, so a private
one publishes nothing until it is public ([Publishing](#publishing)). The specs stay the single source of truth, so nothing is written
twice. How it is generated and published, and what it may publish from the
product repository, is a separate proposal, still open
([generator and hosting](#generator-and-hosting)). Until that is decided, a
repository that others consume exposes the documents below as they are
written today:

| Document | Written how | Where |
|---|---|---|
| A quickstart | By hand | `docs/quickstart.md` (**proposed** location) |
| Guides | By hand | `docs/guides/` (**proposed** location) |
| An API reference | Generated from comments in the source, in the form the language guide requires | Where the generator writes it; the generator is not chosen yet ([generator and hosting](#generator-and-hosting)) |
| Examples | Real code ([Examples](#examples)) | `examples/` (**proposed** location) |

Treat every public repository, and every one about to become public, as
consumed.

*Check:* the organization's `check-docs`
(`docs:quickstart`, `docs:guides`, `docs:examples`). Until a generator is
chosen, a missing API reference is reported, never failed
(`docs:api-reference`).

## Examples

- Examples are real code in an examples directory, not snippets kept only
  in prose.
- They build and run under the repository's verify command, the one its
  `AGENTS.md` names.
- The documentation takes its snippets from them, so a snippet that stops
  working fails the build.

*Check:* the organization's `check-docs`
checks that the directory exists (`docs:examples`). That the verify command
builds and runs them, and that snippets come from them, is checked by review.

## Publishing

- Developer documentation is published to a hosted site.
- Only a public repository publishes.

*Check:* review. Nothing publishes developer documentation yet
([generator and hosting](#generator-and-hosting)).

## Public and private repositories

Some of the organization's repositories are public and some are private.
These standards describe the private ones they depend on by role, never by
name:

- **The product repository**: the organization's private product
  repository. It holds each product's PRD, specs, architecture documents,
  verification strategy, ADRs and inbox, and the proposals
  ([Layers](#layers)). A path such as `<product>/specs/`, `<product>/inbox/`
  or `proposals/NNNN-<slug>.md` in these standards is a path in it.
- **The organization's tooling**: the private repository that holds the
  checks against these standards (the organization's checks,
  [standards](standards.md#the-organizations-checks)), the scripts for work
  across repositories, and the guide for that work, the *tooling guide*.
- **The end-to-end scenario repository**: the private repository that holds
  scenarios and evals across products
  ([verification](verification.md#levels-of-testing)).

The rules:

- A public repository carries nothing about strategy, revenue, funding,
  competitors or the owner's employer.
- **A public repository never links to or names a private repository**, in
  any file: routing tables, examples, sources and history included.
  **Decided** by the owner on 2026-12-10.
- Routing into private documents, such as an owning product's specs,
  architecture or inbox, is kept in the organization's tooling guide, not in
  the repositories it routes from.

*Check:* a check of the organization's tooling fails on a link to a private
repository in a public repository. That a public repository names no private
one, and carries none of the content above, is review.

## Diagrams

- Use Mermaid diagrams to explain structure and flow wherever they help.
- Keep diagrams in step with the code they describe.

*Check:* the organization's `check-docs`
parses every Mermaid block where a Mermaid parser is installed, and says so
where none is (`docs:mermaid`). Where a diagram would help is review.

## Repository files

**Decided** by the owner on 2026-12-09. Every repository uses the same files
in the same places, so a reader who knows one knows them all.

### The root

The root holds these documents and no others:

| File | Holds | Required in |
|---|---|---|
| `README.md` | The front page ([The README](#the-readme)) | Every repository |
| `AGENTS.md`, with `CLAUDE.md` linking to it | Rules and routing for agents and people working in it ([agent guides](agent-guides.md)) | Every repository |
| `LICENSE` | The licence; GitHub detects it only at the root | Every public repository |
| `CHANGELOG.md` | What changed in each release, newest first, with an `## Unreleased` section | Every repository that tags releases |
| `CONTRIBUTING.md` | How someone outside contributes ([CONTRIBUTING](#contributing)) | Every public repository that holds code |

`CODE_OF_CONDUCT.md` and `SECURITY.md` are kept once for the organization
([Community files](#community-files)). Every other document goes in `docs/`.

*Check:* the organization's `check-docs`
fails on a missing required file (`docs:license`, `docs:changelog`,
`docs:contributing`) and on any other Markdown file at the root
(`docs:root-files`).

### The README

The README is the front page, not the manual. It says what the repository
is, what state it is in, how to start, and where everything else is. It has
these parts, in this order:

1. `# <name>`, then one paragraph: what it is and what it is for, in plain
   terms ([Tone](#tone)).
2. `## Status`: what works today, what does not, and the date. Not in a
   repository without code.
3. `## Getting started`: how to install or build it and one first use,
   taken from `examples/` where there is one. Not in a repository without
   code.
4. `## Documentation`: a table linking the documents in `docs/` a reader
   needs, a link to the owning product's specs first. This table is the index of `docs/`; there is no
   `docs/README.md`.
5. `## License`: one line naming the licence and linking `LICENSE`. Only
   where there is a `LICENSE`.

Other sections may come between 3 and 4 when a reader needs them before the
documentation (requirements, a short layout table). The README stays under
300 lines. Feature tours, full command or API references, architecture,
roadmaps and history go in `docs/` and are linked.

A template is in [templates/repository-README.md](../templates/repository-README.md).

*Check:* the organization's `check-docs`
fails when a required section is missing or out of order
(`docs:readme-sections`) and when the README is over 300 lines
(`docs:readme-length`). Whether each part holds only its own content is
review.

### CONTRIBUTING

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

*Check:* review.

### Community files

`CODE_OF_CONDUCT.md` and `SECURITY.md` live once, in the organization's
public [`.github`](https://github.com/locusipse/.github) repository. GitHub
shows them in every repository that has no file of its own, so they are the
same everywhere by construction.

A repository keeps its own `SECURITY.md` only to add what is specific to it,
such as the scope of its attack surface, and its own `CODE_OF_CONDUCT.md`
never.

*Check:* the organization's `check-docs`
fails when `.github` lacks either file (`docs:community`) and reports a
repository's own copy (`docs:community`); whether a copy adds anything is
review.

### docs/

Everything a reader needs beyond the README is in `docs/`:

| Kind | Location |
|---|---|
| What the product does, how it is built, why a choice was made | Not here: in the owning product's folder in the product repository ([Layers](#layers)). Until the product has moved, `docs/spec.md`, `docs/architecture.md` and `docs/adr/` stay here ([Moving to the product repository](#moving-to-the-product-repository)) |
| Developer documentation, in a consumed repository | `docs/quickstart.md`, `docs/guides/`, the generated API reference ([Developer documentation](#developer-documentation)) |
| One topic in depth for a developer: CLI usage, dependencies, toolchain, release | `docs/<topic>.md`. A topic that states behaviour, such as a data model or a protocol, is part of the spec and moves to the product repository |
| API contracts | In the code, in the form the language guide requires (Doxygen `///` for C++) |

*Check:* the layer and developer documentation checks above;
`docs:routing` for registration.

### Dated working material

Assessments, reviews of a pull request, handoffs, session notes, plans and
eval results describe a moment, not the component. They do not go in a
component repository:

- Eval and test-run results, and assessments of a run, go in the
  end-to-end scenario repository
  ([Public and private repositories](#public-and-private-repositories)).
- A dated document that ADRs or a spec still cite as evidence (an
  assessment, an old build brief) goes in the end-to-end scenario
  repository's `records/<repository>/`, keeping its name and anchors, and
  the citations link there.
- Handoffs, plans and open items go in the owning product's inbox in the
  product repository (the inbox pattern, in the organization's tooling guide), or in the work ledger.
- What stays true after the moment passes becomes an ADR, a spec section or
  a guide.

*Check:* the organization's `check-docs`
fails on a tracked directory or file under `docs/` named for dated material
(`assessments`, `reviews`, `handoff`, `notes`, `plans`, `sessions`)
(`docs:dated`).

## Proposed

Nothing in this section is decided. A check reports these rules and never
fails on them.

### Order of authority

**Proposed.** When documents disagree, the one higher in this list is right,
and the lower one is fixed:

1. An accepted ADR.
2. The spec.
3. The architecture document.
4. The README and the developer documentation.

This order ranks one product's documents. Each type answers its own
questions ([Layers](#layers)): the PRD is right about why, for whom and
which features; the ADRs, spec and architecture are right about what the
product does and how it is built. Between the spec and the code, the
evaluation step of the change process decides (the organization's tooling guide). Until
2026-12-07 one component repository's direction document held both and was
ranked above the product documents; the owner split it by layer on that
date, and it is now a pointer.
A disagreement found between any two documents is reported to the owner.

*Check:* review.

### Diagram minimums

**Proposed.** An architecture document has at least one diagram of the
system's parts, and one sequence or state diagram for each main flow.

*Check:* the organization's `check-docs`
reports, never fails (`docs:diagrams`). Which flows are main is review.

### Acceptance scenarios in a PRD

**Proposed.** Each feature in a PRD has acceptance scenarios in
Given/When/Then form, tied to the requirement's ID, only where a test or an
acceptance check can be mapped to it.

*Check:* review.

### Documents by shape

**Proposed.** The required documents scale with the project's
[shape](../shapes/README.md). Every cell below is proposed, including the
cells that only restate a decided rule for that shape.

| Shape | `README.md`, `AGENTS.md` | Spec, architecture, ADRs (in the owning product's folder in the product repository) | Quickstart, guides, examples (if consumed) | API reference (if consumed) |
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

*Check:* the organization's `check-docs`
reports, never fails (`docs:shape`), reading each repository's shapes from
the manifest of the organization's tooling.

### Generator and hosting

**Open: the owner chooses**, in a separate proposal (0002). Which generator
builds the developer documentation and the API reference for each language,
the shared theme, when the sites regenerate and go live, and what they may
publish from the product repository. The owner decided on
2026-12-09 that each public component repository's developer documentation
is served as its own GitHub Pages site, which settles hosting option (b) below;
the rest is not chosen here. These are the options that fit the tools
already in use:

| For | Already in use | Options |
|---|---|---|
| C++ API reference | Doxygen: every C++ repository runs `doxygen Doxyfile.lint` as a gate, and the [profile](../cpp/Doxyfile.lint) already writes HTML to the ignored `doxygen-lint-output/` ([cpp comments](../cpp/docs/comments.md#documentation-lint)) | (a) Doxygen HTML from a second, publishing profile. (b) Doxygen's output placed inside the site below. |
| Lua API reference | None. Lua files take plain `--` comments ([lua style](../lua/docs/style.md#comments)) | (a) A hand-written reference, as the workflow engine's host surfaces are written today. (b) A generator not yet in use: ask before adding one. |
| Python API reference | None. The contract lives in docstrings, unchecked ([python comments](../python/docs/comments.md)) | (a) `pydoc`, which ships with the CPython the [Python guide](../python/README.md) already requires. (b) A generator not yet in use: ask before adding one. |
| Zig API reference | None yet. Zig's autodoc (`-femit-docs`, `getEmittedDocs()` in `build.zig`) ships with the pinned compiler; the contract lives in `///` and `//!` comments, unchecked ([zig comments](../zig/docs/comments.md#api-reference)) | (a) A `zig build docs` step per library (proposed there). (b) A generator not yet in use: ask before adding one. |
| Agent plugins | None. The Markdown is the product ([plugins](../plugins/README.md)) | The skills, agents and references rendered as pages by the site below. |
| Swift | No guide yet | Ask when the Swift guide is written. |
| The site | Hugo builds [locusipse.com](https://github.com/locusipse/locusipse.com), with no theme dependency | (a) A section of locusipse.com, built by its Hugo. (b) A Hugo site in each public repository. (c) Doxygen's HTML on its own, for a C++ repository. |
| Hosting | GitHub Pages serves locusipse.com, deployed by a GitHub Actions workflow on every push to `main` | (a) locusipse.com, under its own domain. (b) Each public repository's own GitHub Pages site. |

Only a public repository publishes ([Publishing](#publishing)): GitHub Pages
is generated only for public repositories (owner, 2026-12-09), so a consumed
private repository publishes nothing until it is public.

*Check:* none until a choice is made. The organization's `check-docs`
reports a missing API reference, never fails (`docs:api-reference`).

## Sources

The sections [Keeping docs current](#keeping-docs-current),
[Writing](#writing) and the [docs/](#docs) table come from the
organization's tooling guide and the guides of planar and of a private
component repository, as of December 2026. The rules in [Layers](#layers), [Required
documents](#required-documents), [Developer
documentation](#developer-documentation), [Examples](#examples),
[Publishing](#publishing), the first rule under [Public and private
repositories](#public-and-private-repositories) and [Diagrams](#diagrams)
are the owner's decision of 2026-12-06; the default
locations of the spec, the architecture document, the quickstart, the guides
and the examples are **proposed**, because the owner named no path for them.
[Tone](#tone) and [Repository files](#repository-files) are the owner's
decision of 2026-12-09: the README is a front page under about 300 lines,
the code of conduct and security policy live once in `.github`,
`CONTRIBUTING.md` links the guide's commands, dated material leaves the
component repositories, and the tone is direct and never a sales pitch.
Everything under [Proposed](#proposed) is **proposed**, and the generator and
hosting are open. The options for them were read from the tools in use on
2026-12-06: `cpp/Doxyfile.lint`, locusipse.com's `hugo.toml` and
`.github/workflows/pages.yml`, and the Lua and Python guides.

On 2026-12-09 the owner decided, in change P-53 (the first proposal in the
product repository's `proposals/`), that specs, architecture documents,
verification strategies and ADRs move from the component repositories into
the product repository under the owning product, that proposal specs live at
its top level, that a
component repository keeps its README, its `AGENTS.md` and developer
documentation generated from the specs and the code and served on GitHub
Pages, and the three rules that keep the document types apart. The folder
names under each product, the anchor's file name and the form of a moved
ADR's prefix were left to settle; the owner chose the folder names and the
anchor's file name later the same day, and added the utility: a component
that owns itself and keeps a PRD, without positioning or a roadmap. The form of a moved ADR's prefix is
**proposed**.

On 2026-12-10 the owner decided that a public repository never links to or
names a private one, and that the organization's tooling guide carries all
routing into private repositories ([Public and private
repositories](#public-and-private-repositories)). The role names that
section defines replace the private repositories' names in these standards.
