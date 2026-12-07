# Adoption

Which standards each repository follows, and where it differs. Update this
when a standard changes or a repository adopts one. A standard is merged here
first and applied to each repository in its own pull request
([standards](standards.md#set-here-first-applied-second)); until then, this
page says which repositories still differ.

| Repository | Languages | Follows | Agent guide | Known differences |
|---|---|---|---|---|
| centurion-engine | C++, Lua | [cpp](../cpp/README.md), [lua](../lua/README.md), [shell](../shell/README.md) | `CLAUDE.md` links to `AGENTS.md` | — |
| centurion | C++, Lua | cpp, lua, shell | `CLAUDE.md` links to `AGENTS.md` | — |
| impulsor | C++, Lua | cpp, lua, shell | `CLAUDE.md` links to `AGENTS.md` | — |
| planar | Python, Markdown plugins | [python](../python/README.md), [plugins](../plugins/README.md), shell | `CLAUDE.md` links to `AGENTS.md` | Manifests still name `rdrsss/planar` ([plugins decision 5](../plugins/DECISIONS.md)) |
| products | Markdown | [documentation](documentation.md) | `CLAUDE.md` links to `AGENTS.md` | — |
| workspace | Shell | shell | `CLAUDE.md` links to `AGENTS.md` | — |
| locusipse.com | Hugo templates, CSS, Python (`scripts/engrave.py`) | python, shell | `CLAUDE.md` links to `AGENTS.md` | No Hugo or web guide yet |
| .github, .github-private | Markdown | [documentation](documentation.md) | `CLAUDE.md` links to `AGENTS.md` | — |
| media-vault (`rdrsss`) | Swift | — (Swift guide to write) | `AGENTS.md` | — |

Every repository follows [git](git.md) (sign-off on every commit, red test
before every bug fix), [documentation](documentation.md) and
[agent guides](agent-guides.md).

## Rule dates

The date each rule took effect, for the rules the workspace checks apply by
date: [`make check-standards`](https://github.com/locusipse/workspace/blob/main/scripts/check-standards.py)
checks only commits made after a git rule took effect, and
[`make check-inbox`](https://github.com/locusipse/workspace/blob/main/scripts/check-inbox.py)
applies an inbox rule only to items dated from when it took effect. Where no source gives a
date, the cell is `—`, the check reports what it finds and asks, and the
owner gives the date. Never fill in a date no source gives.

| Rule | Took effect | Source |
|---|---|---|
| `git:sign-off` | 2026-12-06 | [git](git.md#sources): the owner made it org-wide on 2026-12-06. centurion-engine and planar required it earlier, from a date no source gives. Observed: the first commit carrying a sign-off is `d2781c7` (2026-11-29) in centurion-engine and `f690cae` (2026-11-14) in planar; that dates the practice, not the rule |
| `git:conventional-subject` | — | [git](git.md#commits): taken from the repositories' guides as of December 2026; none gives a date. Ask the owner |
| `git:no-ai-trailer` | — | [git](git.md#commits): taken from the repositories' guides as of December 2026; none gives a date. Ask the owner |
| `inbox:destination` | 2026-12-06 | [inbox](inbox.md#sources): the owner's decision of 2026-12-06 that every status other than `new` names its destination or its reason |
| `inbox:backlink` | 2026-12-06 | [inbox](inbox.md#sources): the same decision, that the destination links back to the item |

## Known differences

A difference the owner has chosen to keep for now, as an exception or until
the repository is changed ([standards](standards.md#checks-detect-and-report)).
A check that finds one reports it as known, not as a failure. Repository is a
name from the workspace's
[`repos.txt`](https://github.com/locusipse/workspace/blob/main/repos.txt), or
`workspace`. Rule is the key named in the rule's *Check* line, such as
`docs:spec`. Since is the date the difference was recorded.

The rows below were proposed by the first workspace audit on 2026-12-06
(`make check-standards` and the workspace plugin's audit). They record what
differs today; each one is the owner's to keep, change or drop
([standards](standards.md#checks-detect-and-report)).

| Repository | Rule | Difference | Since |
|---|---|---|---|
| workspace | `docs:links` | 9 relative links at AGENTS.md:26-34 point at repos/<name>/, which are untracked symlinks (check FAIL) | 2026-12-06 |
| workspace | `docs:routing` | docs/move-from-locumipsum.md and docs/why-not-submodules.md are not in the AGENTS.md routing table (check FAIL) | 2026-12-06 |
| workspace | `pr-template` | no .github/pull_request_template.md; git.md does not say whether an existing repository needs one (check REPORT) | 2026-12-06 |
| workspace | `git:conventional-subject` | 8 non-merge commits dated 2026-12-06 use a valid type and no (scope); the rule has no date yet (check ASK) | 2026-12-06 |
| workspace | `git:sign-off` | 7 of 16 commits since 2026-12-06 are Merge pull request commits made on GitHub and carry no sign-off | 2026-12-06 |
| centurion-engine | `shared:.clang-tidy` | differs from cpp/.clang-tidy in 4 lines: it lacks PublicMemberCase and PublicMemberSuffix, so make cpp-lint does not check the trailing underscore on public fields (check FAIL) | 2026-12-06 |
| centurion-engine | `docs:diagrams` | docs/architecture.md has one layers diagram as a text block, no Mermaid, and no sequence or state diagram (rule 14 proposed; check REPORT) | 2026-12-06 |
| centurion-engine | `docs:examples` | meets the examples rule (owner, 2026-12-07): 18 examples in src/examples/ build and run under make test-all; only the directory differs from the proposed default examples/ | 2026-12-06 |
| centurion-engine | `docs:guides` | no docs/guides/; topic pages sit directly in docs/ (check FAIL) | 2026-12-06 |
| centurion-engine | `docs:links` | 2 relative links do not resolve: docs/adr/0018-evaluation-leases.md:130 and src/examples/at-most-once/README.md:44 (check FAIL); the audit adds a stale anchor into docs/extraction-plan.md in ADR-0007 (lines 12, 194) and ADR-0008 (line 7) | 2026-12-06 |
| centurion-engine | `docs:quickstart` | no docs/quickstart.md; README.md has a Quick start section (check FAIL) | 2026-12-06 |
| centurion-engine | `docs:spec` | no document called a spec; the behaviour is in docs/cli.md, docs/protocol.md and docs/data-model.md; whether to index or rename them is open (question 3) | 2026-12-06 |
| centurion-engine | `git:sign-off` | 15 of 36 commits since 2026-12-06 are Merge pull request commits made on GitHub and carry no sign-off | 2026-12-06 |
| centurion | `shared:.clang-tidy` | differs from cpp/.clang-tidy in 4 lines: it lacks PublicMemberCase and PublicMemberSuffix (check FAIL) | 2026-12-06 |
| centurion | `docs:architecture` | no docs/architecture.md; AGENTS.md:26 points at the engine one (rule 7, proposed location; check FAIL) | 2026-12-06 |
| centurion | `docs:shape` | command-line-tool shape: spec and architecture absent; owner to say whether the engine command reference is the API reference (rule 16 proposed; check REPORT) | 2026-12-06 |
| centurion | `docs:spec` | no docs/spec.md or docs/spec/ (rule 7, proposed location); docs/direction.md is product content, not the spec (owner, 2026-12-07); the old specs are superseded in docs/legacy/ (check FAIL) | 2026-12-06 |
| centurion | `docs:quickstart` | consumed since the owner's answer of 2026-12-07; no docs/quickstart.md and no quickstart section in README.md (check FAIL) | 2026-12-07 |
| centurion | `docs:guides` | consumed since 2026-12-07; no docs/guides/ (check FAIL) | 2026-12-07 |
| centurion | `docs:examples` | consumed since 2026-12-07; no examples directory (check FAIL) | 2026-12-07 |
| centurion | `pr-template` | no .github/pull_request_template.md; the organization .github repository has none either | 2026-12-06 |
| centurion | `git:conventional-subject` | all 11 non-merge commits since 2026-12-06 use type docs and no scope; the rule has no date yet | 2026-12-06 |
| centurion | `git:sign-off` | 6 of 19 commits since 2026-12-06 are Merge pull request commits made on GitHub and carry no sign-off | 2026-12-06 |
| impulsor | `shared:.clang-tidy` | differs from cpp/.clang-tidy in 4 lines: it lacks PublicMemberCase and PublicMemberSuffix (check FAIL) | 2026-12-06 |
| impulsor | `docs:adr` | no docs/adr/; decisions are kept in prose in docs/engine.md and docs/handoff.md (check FAIL) | 2026-12-06 |
| impulsor | `docs:adr-index` | no docs/adr/README.md (audit differs; the check reports no line) | 2026-12-06 |
| impulsor | `docs:architecture` | no docs/architecture.md; docs/design.md plays that role (rule 7, proposed location; check FAIL) | 2026-12-06 |
| impulsor | `docs:routing` | docs/prior-art.md is not in the AGENTS.md routing table (check FAIL); the audit also finds scenarios/session/README.md unrouted | 2026-12-06 |
| impulsor | `docs:spec` | the spec is docs/requirements.md, behaviour plus its acceptance tests (owner, 2026-12-07); only the name differs from the proposed default docs/spec.md | 2026-12-06 |
| impulsor | `git:sign-off` | 4 of 9 commits since 2026-12-06 are Merge pull request commits made on GitHub and carry no sign-off | 2026-12-06 |
| planar | `docs:adr` | no docs/adr/; decisions are in docs/methodology.md and in the external spec project (question 4; check FAIL) | 2026-12-06 |
| planar | `docs:adr-index` | no docs/adr/README.md (audit differs; the check reports no line) | 2026-12-06 |
| planar | `docs:diagrams` | docs/architecture.md has one flowchart and no sequence or state diagram for the task lifecycle or recovery (rule 14 proposed; check REPORT) | 2026-12-06 |
| planar | `docs:examples` | no examples/; plugins/planar/examples/ holds one sample settings file (check FAIL) | 2026-12-06 |
| planar | `docs:guides` | no docs/guides/ (check FAIL) | 2026-12-06 |
| planar | `docs:quickstart` | no docs/quickstart.md; README.md has an Installation and status section (question 8; check FAIL) | 2026-12-06 |
| planar | `docs:spec` | no docs/spec.md or docs/spec/; the specs live outside the repository in ~/.planar/projects/planar/ (question 2; check FAIL) | 2026-12-06 |
| planar | `git:conventional-subject` | 3 of 4 non-merge commits since 2026-12-06 have no scope; the rule has no date yet | 2026-12-06 |
| planar | `git:sign-off` | 3 of 7 commits since 2026-12-06 are Merge pull request commits made on GitHub and carry no sign-off | 2026-12-06 |
| products | `inbox:backlink` | centurion/inbox/2026-12-06-open-questions-settled.md names no document, so there is no back-link (check FAIL) | 2026-12-06 |
| products | `inbox:destination` | one accepted inbox item, centurion/inbox/2026-12-06-open-questions-settled.md, names no destination document (check FAIL) | 2026-12-06 |
| products | `pr-template` | no .github/pull_request_template.md | 2026-12-06 |
| products | `git:no-ai-trailer` | 13 non-merge commits on main carry an AI co-author trailer; the rule has no date yet | 2026-12-06 |
| products | `git:sign-off` | 5 of 29 commits since 2026-12-06 are Merge pull request commits made on GitHub and carry no sign-off | 2026-12-06 |
| locusipse.com | `docs:adr` | no docs/adr/; the decisions are recorded in AGENTS.md (check FAIL) | 2026-12-06 |
| locusipse.com | `docs:adr-index` | no docs/adr/README.md (audit differs; the check reports no line) | 2026-12-06 |
| locusipse.com | `docs:architecture` | no docs/architecture.md (rule 7, proposed location; check FAIL) | 2026-12-06 |
| locusipse.com | `docs:examples` | no examples/ (rule 8, proposed location; check FAIL) | 2026-12-06 |
| locusipse.com | `docs:guides` | no docs/guides/ (rule 8, proposed location; check FAIL) | 2026-12-06 |
| locusipse.com | `docs:quickstart` | no docs/quickstart.md (rule 8, proposed location; check FAIL); applies if a public repository counts as consumed | 2026-12-06 |
| locusipse.com | `docs:spec` | no docs/spec.md or docs/spec/ (rule 7, proposed location; check FAIL) | 2026-12-06 |
| locusipse.com | `pr-template` | no .github/pull_request_template.md; .github/ holds only workflows/ | 2026-12-06 |
| locusipse.com | `git:conventional-subject` | cde1ecd uses type docs with no scope; the rule has no date yet | 2026-12-06 |
| locusipse.com | `git:sign-off` | 1 of 2 commits since 2026-12-06 is a Merge pull request commit made on GitHub and carries no sign-off | 2026-12-06 |
| .github | `pr-template` | no .github/pull_request_template.md; AGENTS.md:5-6 and 23-25 keep it so on purpose, because a template in this repository becomes the organization default | 2026-12-06 |
| .github | `git:conventional-subject` | both authored commits (53a91dc, 1d89bcf) omit the scope and 0433230 (web edit) is not in the form; the rule has no date yet | 2026-12-06 |
| .github | `git:sign-off` | 3 of 7 commits since 2026-12-06 carry no sign-off: 2 Merge pull request commits made on GitHub, and 0433230 (a web edit) | 2026-12-06 |
| .github-private | `docs:shape` | documents-only shape expects a root README.md; none is tracked, only profile/README.md; rule 16 is proposed (check REPORT) | 2026-12-06 |
| .github-private | `pr-template` | no .github/pull_request_template.md; whether the organization default in .github supplies one was not checked | 2026-12-06 |
| .github-private | `git:conventional-subject` | a0b94a4 and cdd9bdb use type docs with no scope; the rule has no date yet | 2026-12-06 |
| .github-private | `git:sign-off` | 3 of 5 commits since 2026-12-06 are Merge pull request commits made on GitHub and carry no sign-off | 2026-12-06 |
| project-standards | `docs:links` | 7 relative links at templates/AGENTS.md:16-17 and templates/language-guide.md:19-23 point at files that exist only in a repository made from the template (check FAIL) | 2026-12-06 |
| project-standards | `pr-template` | no .github/pull_request_template.md; templates/pull_request_template.md is the copy source | 2026-12-06 |
| project-standards | `git:conventional-subject` | 7 of 8 own commits have no scope; 3 imported commits (6826155, a5e4c1d, dd90323) and the 2 GitHub merge subjects are not in the form; the rule has no date yet | 2026-12-06 |
| project-standards | `git:sign-off` | 2 of 8 commits since 2026-12-06 are Merge pull request commits made on GitHub and carry no sign-off | 2026-12-06 |

## Documentation layers and developer documentation

How each repository stands against the documentation rules the owner decided
on 2026-12-06: [layers](documentation.md#layers),
[required documents](documentation.md#required-documents),
[developer documentation](documentation.md#developer-documentation),
[examples](documentation.md#examples), [publishing](documentation.md#publishing),
[public repositories](documentation.md#public-repositories) and
[diagrams](documentation.md#diagrams). Read from each repository's default
branch on 2026-12-06. An existing document is mapped onto a layer only where
it clearly fits; where it does not, the question is listed
[below](#questions-for-the-owner). Nothing has been renamed or moved, and no
repository has been changed to follow these rules yet.

Which repositories hold code, are public or are consumed is from the
workspace's [`scripts/repo-kinds.txt`](https://github.com/locusipse/workspace/blob/main/scripts/repo-kinds.txt).

### Layers and required documents

| Repository | Kind | Links its owning product | Spec | Architecture | ADRs and index |
|---|---|---|---|---|---|
| centurion-engine | Code; private; consumed (pinned by centurion and impulsor, and meant to be open source: owner, 2026-12-07) | Yes, Centurion, in `AGENTS.md` | No document called a spec | `docs/architecture.md` | `docs/adr/`, indexed in `docs/adr/README.md` |
| centurion | Code; private; consumed (meant to be open source: owner, 2026-12-07) | Yes, Centurion, in `AGENTS.md` | No current one. `docs/legacy/product-spec.md` and `docs/legacy/tech-spec.md` are history. `docs/direction.md` is product content, the PRD's layer, held in a component repository (owner, 2026-12-07; question 11) | No current one. `docs/legacy/tech-spec.md` is history | `docs/adr/`, indexed in `docs/adr/README.md` |
| impulsor | Code; private | Yes, Planar, in `AGENTS.md` | `docs/requirements.md`, its behaviour and acceptance tests (owner, 2026-12-07) | `docs/design.md` (components, host readers, outcomes, evidence) | No `docs/adr/` |
| planar | Code; public; consumed | Yes, Planar, in `AGENTS.md` | Kept outside the repository, under `~/.planar/projects/planar/` | `docs/architecture.md` | No `docs/adr/` |
| locusipse.com | Code (Hugo templates, `scripts/engrave.py`); public; consumed | No product named | None | None | No `docs/adr/` |
| workspace | Scripts; private. Whether it holds code in this sense is a question | Not a component | None | None | No `docs/adr/` |
| products | Documents; private. Holds the PRDs, `centurion/prd.md` and `planar/prd.md` | Not a component | Not required | Not required | Not required |
| project-standards, .github | Documents; public | Not components | Not required | Not required | Not required |
| .github-private | Documents; private. Has no root `README.md`, only `profile/README.md` | Not a component | Not required | Not required | Not required |

### Developer documentation, examples, publishing, public content, diagrams

| Repository | Developer documentation (if consumed) | Examples | Publishes | Public content | Mermaid |
|---|---|---|---|---|---|
| centurion-engine | Quickstart: sections of `README.md` ("Quick start", "Using it from your project"); no `docs/quickstart.md`. Guides: no `docs/guides/`. API reference: Doxygen `///` contracts, linted by `make doc-lint`, none generated | `src/examples/`, built and tested by `make test-all`; meets the examples rule (owner, 2026-12-07); only the name differs from the proposed `examples/` | No: private | Not public | `docs/data-model.md`; none in `docs/architecture.md` |
| centurion | Consumed (owner, 2026-12-07). Quickstart: none. Guides: none. API reference: none generated | No examples directory | No: private | Not public | Only in `docs/legacy/` |
| impulsor | Not consumed | No examples directory; `scenarios/` holds scenario files | No: private | Not public | None |
| planar | Quickstart: the "Installation and status" section of `README.md`; no `docs/quickstart.md`. Guides: no `docs/guides/`. API reference: none generated | No examples directory of code; `plugins/planar/examples/` holds a sample user configuration | No site | A search on 2026-12-06 for the words revenue, funding, competitor, investor and employer found none. Not otherwise reviewed | `docs/architecture.md`, `docs/methodology.md`, `docs/evals/`, `docs/formal/README.md` |
| locusipse.com | None of the four | No examples directory | It is the organization's site, on GitHub Pages; it publishes no developer documentation | Its guide forbids describing private repositories' plans, funding or people. Not otherwise reviewed | None |
| project-standards | Not code | — | No | The same search found none. Not otherwise reviewed | `general/standards.md`, `general/documentation.md` |
| .github | Not code | — | No | Its guide forbids private content, plans, funding and people. Not otherwise reviewed | None |
| workspace, products, .github-private | Not consumed | — | No: private | Not public | workspace's `docs/methodology.md` |

## Questions for the owner

None of these is resolved here. Each stays open until the owner answers it,
and then the answer is written in the standard it changes.

1. **Answered 2026-12-07.** `docs/requirements.md` is impulsor's spec: the
   PRD lives only in products, so it cannot be a PRD, and its content is
   behaviour plus tests. It is folded into `docs/spec.md`
   ([The spec](documentation.md#the-spec)). impulsor gets its own product
   folder in products for its product content.
   *The question was:* **impulsor keeps a requirements document in its repository.**
   `docs/requirements.md` holds requirements and their acceptance tests, while
   the [layers](documentation.md#layers) put the PRD only in products. Is it
   impulsor's spec, a PRD to move, or an exception?
2. **planar keeps its specs under `~/.planar/projects/`**, outside the
   repository, so a clone has no spec. Does that meet the spec requirement,
   or should the specs be replicated into the repository
   ([plugins decision 9](../plugins/DECISIONS.md))?
3. **Partly answered 2026-12-07.** impulsor's spec is `docs/requirements.md`
   (question 1). The engine's behaviour is in `docs/cli.md`,
   `docs/protocol.md` and `docs/data-model.md`. **Answered later on
   2026-12-07:** every repository that holds code writes a `docs/spec.md` as
   the spec's anchor; specialized documents such as `protocol.md` and
   `data-model.md` stay and are referenced; a spec under another name, such
   as impulsor's `requirements.md`, is folded in
   ([The spec](documentation.md#the-spec)). *The question was:*
   **No repository has a document called a spec.** Which existing documents,
   if any, are the specs? Candidates: centurion-engine's `docs/cli.md`,
   `docs/protocol.md`, `docs/data-model.md` and `docs/use-cases.md`;
   impulsor's `docs/scenario-api.md` and `docs/requirements.md`.
4. **planar and impulsor have no `docs/adr/`.** Do they start one, and from
   which decisions?
5. **centurion has its own documentation guide**, `docs/documentation-guide.md`,
   with its own table of document kinds (spec, ADR, roadmap, gap analysis,
   README) and a status-matrix convention for specs. Does it stay as
   centurion's addition to [documentation](documentation.md), move here, or
   go?
6. **No repository generates an API reference or publishes a site for
   developer documentation.** Which generator and which hosting
   ([generator and hosting](documentation.md#generator-and-hosting), open)?

Also found while writing this:

7. **Answered 2026-12-07.** The engine's 18 examples in `src/examples/` build
   and run under `make test-all`, which is what the examples rule asks; only
   the directory name differs from the proposed default.
   *The question was:* **Examples outside `examples/`.** centurion-engine's examples are in
   `src/examples/` and run under `make test-all`. Does that meet the
   [examples](documentation.md#examples) rule, or is `examples/` required?
8. **A quickstart as a README section.** centurion-engine and planar have
   one in `README.md`, not in `docs/quickstart.md`. Does a section count?
9. **Partly answered 2026-12-07.** Centurion is meant to be open source, so
   centurion-engine and centurion count as consumed now. **Still open:** when
   they become public, and where their developer documents go until then.
   *The question was:* **A consumed private repository.** centurion-engine is consumed but
   private, and only a public repository publishes. Where do its developer
   documents go until it is public? Is any private repository about to become
   public, and so to be treated as consumed?
10. **What holds code.** Does the workspace, which holds the check scripts,
    hold code for the [required documents](documentation.md#required-documents)?
    Do the required and developer documents apply to locusipse.com, a website
    that is public and holds code
    ([documents by shape](documentation.md#documents-by-shape), proposed)?
11. **Answered 2026-12-07, with a follow-up.** `direction.md` calls itself the
    canonical statement of what Centurion is for, so it is product content,
    the PRD's layer, held in a component repository; the PRD lives only in
    products. **Answered later on 2026-12-07:** it is split by layer. What
    Centurion is for, for whom, in what order and its non-goals go to
    products; decisions about how it is built become centurion's ADRs or its
    architecture document; `direction.md` becomes a pointer. The workspace
    guide and products' `AGENTS.md`, which call it canonical, change with it,
    each in its own pull request. *The question was:* **Where `direction.md` sits.** Which layer is centurion's
    `docs/direction.md`, and where does it rank against an accepted ADR in
    the proposed [order of authority](documentation.md#order-of-authority)?
12. **Partly answered 2026-12-07.** The inbox rules take effect on the date of
    the decision, 2026-12-06, as [Rule dates](#rule-dates) records. The first
    sign-offs are observed in centurion-engine on 2026-11-29 and in planar on
    2026-11-14; that dates the practice, not the rule. **Still open:** the
    dates for `git:conventional-subject` and `git:no-ai-trailer`.
    *The question was:* **Rule dates.** The dates for `git:conventional-subject` and
    `git:no-ai-trailer`, and the earlier date sign-off took effect in
    centurion-engine and planar. Do the inbox rules take effect on the date of
    the decision, 2026-12-06, or on the date this change is merged?
13. **A root `README.md` everywhere.** .github-private has none. The proposed
    [documents by shape](documentation.md#documents-by-shape) require one in
    every repository.

## History

- 2026-12-07: [The spec](documentation.md#the-spec) is decided: `docs/spec.md`
  is the anchor and references specialized spec documents. Question 3 and
  the follow-up to question 11 are answered. Each repository is brought in
  line in its own pull request.
- 2026-12-07: the owner answered questions 1, 7 and part of 3, 9, 11 and 12.
  impulsor's spec is `docs/requirements.md`; the engine's `src/examples/`
  meet the examples rule; centurion-engine and centurion are consumed, since
  Centurion is meant to be open source; centurion's `direction.md` is product
  content. centurion gains three known differences as a consumed repository.
  The workspace's `scripts/repo-kinds.txt` marks centurion consumed in its
  own pull request.
- 2026-12-06: new rules from the owner's decisions of 2026-12-06:
  [standards](standards.md) (tooling lives in the workspace, a standard is
  set here first and applied second, checks detect and report); the
  [inbox](inbox.md#the-status-line) status line names a destination or a
  reason, and an item not yet merged is visible, not accepted; and
  [documentation](documentation.md) layers, required documents, developer
  documentation, examples, publishing, public repositories and diagrams.
  Proposed with them: the order of authority, diagram minimums, acceptance
  scenarios in a PRD and documents by shape; the generator and hosting are
  open. Added [Rule dates](#rule-dates), [Known differences](#known-differences),
  how each repository stands against the documentation rules, and the
  [questions for the owner](#questions-for-the-owner). No repository has been
  changed to follow them; each is applied in its own pull request. The inbox
  READMEs in products are brought in line with the status line in their own
  pull request.
- 2026-12-06: [git](git.md) now lets a session merge a pull request on the
  owner's explicit instruction, and requires a merged branch to be deleted on
  the remote and locally. The repositories' guides still say "the owner
  merges", which stays true as the default and needs no change. One document
  differs: workspace's `docs/methodology.md` says sessions never merge, and
  needs the exception added. No repository has "Automatically delete head
  branches" turned on.
- 2026-12-06: the C++ guide now says public fields take a trailing
  underscore, matching the engine and impulsor. centurion-engine's copy of
  the guide (`docs/conventions/`, from `rdrsss/conventions-cpp`) was replaced
  with links to `cpp/` here. Sign-off and red tests became org-wide.
  The repositories' guides were brought in line in one PR each.
