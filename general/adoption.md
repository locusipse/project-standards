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
| impulsor | C++, Lua; Zig compiler for vendored code | cpp, lua, shell, [Zig toolchain](../zig/README.md#toolchain-and-builds) | `CLAUDE.md` links to `AGENTS.md` | — |
| etcli-zig | Zig | [zig](../zig/README.md) | `CLAUDE.md` links to `AGENTS.md` | — |
| planar | Zig, Python, Markdown plugins | [SQL migrations](sql-migrations.md), [zig](../zig/README.md), [python](../python/README.md), [plugins](../plugins/README.md), shell | `CLAUDE.md` links to `AGENTS.md` | Manifests still name `rdrsss/planar` ([plugins decision 5](../plugins/DECISIONS.md)) |
| products | Markdown | [documentation](documentation.md) | `CLAUDE.md` links to `AGENTS.md` | — |
| workspace | Shell | shell | `CLAUDE.md` links to `AGENTS.md` | — |
| locusipse.com | Hugo templates, CSS, Python (`scripts/engrave.py`) | python, shell | `CLAUDE.md` links to `AGENTS.md` | No Hugo or web guide yet |
| .github, .github-private | Markdown | [documentation](documentation.md) | `CLAUDE.md` links to `AGENTS.md` | — |
| media-vault (`rdrsss`) | Swift | — (Swift guide to write) | `AGENTS.md` | — |

Every repository follows [dependencies](dependencies.md) (decided
2026-12-09). centurion and impulsor already pin their first-party
dependencies as `extern/` submodules. Planar adds etcli-zig at
`extern/etcli-zig` in its move onto etcli
([spec](https://github.com/locusipse/planar/blob/main/specs/cli-on-etcli/v1/prd.md)).
centurion-engine's `.gitignore` still lists the unused `external/` cache, to
remove in its next build change.

Planar adopts the [SQL migration standard](sql-migrations.md) in its native
ledger change. Centurion-engine already embeds its paired migrations and
owns its history table. SQLFluff adoption there still needs verification.

Every repository follows [git](git.md) (sign-off on every commit, red test
before every bug fix), [documentation](documentation.md) and
[agent guides](agent-guides.md).

The [shared PR template](../pr-templates/README.md) includes Verification for
all changes (owner decision, 2026-12-07). Centurion, Centurion Explorer,
centurion-engine and impulsor have installed it in their repository-local templates.

The owner extended verification on 2026-12-08 to require inline GitHub uploads
for PR-only media. The rollout covers the organization default and the local
templates in Centurion, Centurion Engine, Centurion Explorer, Forma, Impulsor
and Product Workbench. Review checks the saved description.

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
| `git:branch-prefix` | 2026-12-09 | [git](git.md#branches): the owner's decision of 2026-12-09. Branches are not history, so the check reports names outside the set and never fails |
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
A known difference for a git rule that lists commit hashes covers only those
commits; any other commit that breaks the rule fails the check. One that
lists none covers the rule for the whole repository.

The rows below were proposed by the first workspace audit on 2026-12-06
(`make check-standards` and the workspace plugin's audit). They record what
differs today; each one is the owner's to keep, change or drop
([standards](standards.md#checks-detect-and-report)).

| Repository | Rule | Difference | Since |
|---|---|---|---|
| workspace | `docs:links` | 9 relative links at AGENTS.md:26-34 point at repos/<name>/, which are untracked symlinks (check FAIL) | 2026-12-06 |
| workspace | `docs:routing` | docs/move-from-locumipsum.md and docs/why-not-submodules.md are not in the AGENTS.md routing table (check FAIL) | 2026-12-06 |
| workspace | `git:conventional-subject` | 8 non-merge commits dated 2026-12-06 use a valid type and no (scope); the rule has no date yet (check ASK) | 2026-12-06 |
| centurion-engine | `shared:.clang-tidy` | differs from cpp/.clang-tidy in 4 lines: it lacks PublicMemberCase and PublicMemberSuffix, so make cpp-lint does not check the trailing underscore on public fields (check FAIL) | 2026-12-06 |
| centurion-engine | `docs:examples` | meets the examples rule (owner, 2026-12-07): 18 examples in src/examples/ build and run under make test-all; only the directory differs from the proposed default examples/ | 2026-12-06 |
| centurion-engine | `docs:guides` | no docs/guides/; topic pages sit directly in docs/ (check FAIL) | 2026-12-06 |
| centurion-engine | `docs:links` | docs/adr/0018-evaluation-leases.md:130 does not resolve, inside an accepted ADR, which is not edited (check FAIL) | 2026-12-06 |
| centurion-engine | `docs:quickstart` | no docs/quickstart.md; README.md has a Quick start section (check FAIL) | 2026-12-06 |
| centurion | `shared:.clang-tidy` | differs from cpp/.clang-tidy in 4 lines: it lacks PublicMemberCase and PublicMemberSuffix (check FAIL) | 2026-12-06 |
| centurion | `docs:shape` | command-line-tool shape: quickstart, guides and examples absent; owner to say whether the engine command reference is the API reference (rule 16 proposed; check REPORT) | 2026-12-06 |
| planar | `zig:module-comment` | none of the 9 files in native/ opens with a `//!` comment (review) | 2026-12-09 |
| planar | `zig:cli-etcli` | native/main.zig parses arguments by hand (`Options.parse`, 21 `eq(u8, arg, …)` branches) and writes its usage text by hand; the refactor onto etcli closes it (review) | 2026-12-09 |
| planar | `zig:cli-handlers` | native/main.zig handles about 20 verbs itself, with no handlers/ directory; the same refactor closes it (review) | 2026-12-09 |
| centurion | `docs:quickstart` | consumed since the owner's answer of 2026-12-07; no docs/quickstart.md and no quickstart section in README.md (check FAIL) | 2026-12-07 |
| centurion | `docs:guides` | consumed since 2026-12-07; no docs/guides/ (check FAIL) | 2026-12-07 |
| centurion | `docs:examples` | consumed since 2026-12-07; no examples directory (check FAIL) | 2026-12-07 |
| centurion | `git:conventional-subject` | all 11 non-merge commits since 2026-12-06 use type docs and no scope; the rule has no date yet | 2026-12-06 |
| impulsor | `shared:.clang-tidy` | differs from cpp/.clang-tidy in 4 lines: it lacks PublicMemberCase and PublicMemberSuffix (check FAIL) | 2026-12-06 |
| planar | `docs:examples` | no examples/; plugins/planar/examples/ holds one sample settings file (check FAIL) | 2026-12-06 |
| planar | `docs:guides` | no docs/guides/ (check FAIL) | 2026-12-06 |
| planar | `docs:quickstart` | no docs/quickstart.md; README.md has an Installation and status section (question 8; check FAIL) | 2026-12-06 |
| planar | `git:conventional-subject` | 3 of 4 non-merge commits since 2026-12-06 have no scope; the rule has no date yet | 2026-12-06 |
| products | `inbox:backlink` | centurion/inbox/2026-12-06-open-questions-settled.md names no document, so there is no back-link (check FAIL) | 2026-12-06 |
| products | `git:no-ai-trailer` | 13 non-merge commits on main carry an AI co-author trailer; the rule has no date yet | 2026-12-06 |
| locusipse.com | `docs:examples` | no examples/ (rule 8, proposed location; check FAIL) | 2026-12-06 |
| locusipse.com | `docs:guides` | no docs/guides/ (rule 8, proposed location; check FAIL) | 2026-12-06 |
| locusipse.com | `docs:quickstart` | no docs/quickstart.md (rule 8, proposed location; check FAIL); applies if a public repository counts as consumed | 2026-12-06 |
| locusipse.com | `git:conventional-subject` | cde1ecd uses type docs with no scope; the rule has no date yet | 2026-12-06 |
| .github | `git:conventional-subject` | both authored commits (53a91dc, 1d89bcf) omit the scope and 0433230 (web edit) is not in the form; the rule has no date yet | 2026-12-06 |
| .github-private | `docs:shape` | documents-only shape expects a root README.md; none is tracked, only profile/README.md; rule 16 is proposed (check REPORT) | 2026-12-06 |
| .github-private | `git:conventional-subject` | a0b94a4 and cdd9bdb use type docs with no scope; the rule has no date yet | 2026-12-06 |
| project-standards | `docs:links` | relative links in templates/ point at files that exist only in a repository made from the template (check FAIL) | 2026-12-06 |
| project-standards | `git:conventional-subject` | 7 of 8 own commits have no scope; 3 imported commits (6826155, a5e4c1d, dd90323) and the 2 GitHub merge subjects are not in the form; the rule has no date yet | 2026-12-06 |
| centurion | `git:sign-off` | 3 non-merge commits on main since 2026-12-06 carry no sign-off: a373e67, 858a849, 83da02c | 2026-12-08 |
| products | `git:sign-off` | 7 commits on main since 2026-12-06 carry no sign-off, 2 of them local merges of main into a branch: 3496b02, 76193d7, 8974f55, 11e58c9, 03d58f1, 8cc93b7, 23927dc | 2026-12-08 |
| centurion-explorer | `git:sign-off` | 18 commits on main since 2026-12-06 carry no sign-off, 2 of them local merges of main into a branch: 9919bf2, e7148c8, f02e710, 7fb1f36, 13e2f31, 15037ee, 9440727, 4b53ede, 4ae9c35, 9a5c5ed, 68cc4b1, 3023442, 0be6604, 4924cc8, 8e0cb65, 553fbfc, 14ddebf, 2928e50 | 2026-12-08 |
| product-workbench | `git:sign-off` | 2 commits on main since 2026-12-06 carry no sign-off: 62d146b, aff3b4f | 2026-12-08 |
| workspace | `docs:readme-sections` | missing ## Status, ## Getting started, ## Documentation (check FAIL; repository files, decided 2026-12-09) | 2026-12-09 |
| .github | `docs:license` | public and no LICENSE at the root (check FAIL; repository files, decided 2026-12-09) | 2026-12-09 |
| .github | `docs:community` | missing the organization's CODE_OF_CONDUCT.md, SECURITY.md (check FAIL; repository files, decided 2026-12-09) | 2026-12-09 |
| locusipse.com | `docs:license` | public and no LICENSE at the root (check FAIL; repository files, decided 2026-12-09) | 2026-12-09 |
| locusipse.com | `docs:contributing` | public, holds code and no CONTRIBUTING.md (check FAIL; repository files, decided 2026-12-09) | 2026-12-09 |
| locusipse.com | `docs:readme-sections` | missing ## Status, ## Getting started, ## Documentation (check FAIL; repository files, decided 2026-12-09) | 2026-12-09 |
| centurion-engine | `docs:readme-sections` | missing ## Getting started, ## Documentation (check FAIL; repository files, decided 2026-12-09) | 2026-12-09 |
| centurion | `docs:changelog` | tags releases and has no CHANGELOG.md (check FAIL; repository files, decided 2026-12-09) | 2026-12-09 |
| centurion | `docs:readme-sections` | missing ## Status, ## Getting started, ## Documentation (check FAIL; repository files, decided 2026-12-09) | 2026-12-09 |
| centurion | `docs:dated` | dated material in the repository: docs/assessments (check FAIL; repository files, decided 2026-12-09) | 2026-12-09 |
| impulsor | `docs:readme-sections` | missing ## Status, ## Getting started, ## Documentation, ## License (check FAIL; repository files, decided 2026-12-09) | 2026-12-09 |
| impulsor | `docs:dated` | dated material in the repository: docs/handoff.md (check FAIL; repository files, decided 2026-12-09) | 2026-12-09 |
| planar | `docs:contributing` | public, holds code and no CONTRIBUTING.md (check FAIL; repository files, decided 2026-12-09) | 2026-12-09 |
| planar | `docs:changelog` | tags releases and has no CHANGELOG.md (check FAIL; repository files, decided 2026-12-09) | 2026-12-09 |
| planar | `docs:readme-sections` | missing ## Status, ## Getting started, ## Documentation, ## License (check FAIL; repository files, decided 2026-12-09) | 2026-12-09 |
| forma | `docs:readme-sections` | missing ## Status, ## Getting started, ## Documentation (check FAIL; repository files, decided 2026-12-09) | 2026-12-09 |
| centurion-explorer | `docs:changelog` | tags releases and has no CHANGELOG.md (check FAIL; repository files, decided 2026-12-09) | 2026-12-09 |
| centurion-explorer | `docs:readme-sections` | missing ## Status, ## Getting started, ## Documentation (check FAIL; repository files, decided 2026-12-09) | 2026-12-09 |
| product-workbench | `docs:readme-sections` | missing ## Status, ## Getting started, ## Documentation (check FAIL; repository files, decided 2026-12-09) | 2026-12-09 |
| infrastructure | `docs:readme-sections` | missing ## Status, ## Getting started, ## Documentation (check FAIL; repository files, decided 2026-12-09) | 2026-12-09 |
| installer | `docs:readme-sections` | missing ## Status, ## Getting started, ## Documentation (check FAIL; repository files, decided 2026-12-09) | 2026-12-09 |
| etcli-zig | `docs:community` | own CODE_OF_CONDUCT.md; the organization's in .github applies (check FAIL; repository files, decided 2026-12-09) | 2026-12-09 |
| etcli-zig | `docs:readme-length` | 544 lines; the limit is 300 (check FAIL; repository files, decided 2026-12-09) | 2026-12-09 |
| etcli-zig | `docs:readme-sections` | missing ## Status, ## Getting started (check FAIL; repository files, decided 2026-12-09) | 2026-12-09 |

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
| centurion-engine | Code; private; consumed (pinned by centurion and impulsor, and meant to be open source: owner, 2026-12-07) | Yes, Centurion, in `AGENTS.md` | `docs/spec.md`, the anchor, linking `cli.md`, `protocol.md`, `data-model.md`, `schema.md` and `use-cases.md` (2026-12-07) | `docs/architecture.md` | `docs/adr/`, indexed in `docs/adr/README.md`; ADR-0033 records the engine boundary |
| centurion | Code; private; consumed (meant to be open source: owner, 2026-12-07) | Yes, Centurion, in `AGENTS.md` | `docs/spec.md` (2026-12-07). `docs/direction.md` is a pointer: its product content is in products, its build decisions in ADR-0062 to ADR-0070. `docs/legacy/` is history | `docs/architecture.md` (2026-12-07); `docs/substrate-roadmap.md` is the construction plan, its order and status are in products | `docs/adr/`, indexed in `docs/adr/README.md` |
| impulsor | Code; private | Yes, Impulsor, its own product in products since 2026-12-07, in `AGENTS.md` | `docs/spec.md`, with `docs/requirements.md` folded in, linking `cli.md` and `scenario-api.md` (2026-12-07) | `docs/architecture.md`, with `docs/design.md` folded in (2026-12-07) | `docs/adr/`, indexed in `docs/adr/README.md` (2026-12-07) |
| planar | Code; public; consumed | Yes, Planar, in `AGENTS.md` | Moved to products' `planar/specs/` on 2026-12-10 (`spec.md`, linking `methodology.md` and the plugin references) | Moved to products' `planar/architecture/` on 2026-12-10 | Moved to products' `planar/adrs/` on 2026-12-10, as `planar-NNNN-*.md`, indexed in its `README.md` |
| locusipse.com | Code (Hugo templates, `scripts/engrave.py`); public; consumed | Yes, company, in `AGENTS.md` (owner, 2026-12-07) | `docs/spec.md` (2026-12-07) | `docs/architecture.md` (2026-12-07) | `docs/adr/`, indexed in `docs/adr/README.md` (2026-12-07) |
| workspace | Scripts; private. Whether it holds code in this sense is a question | Not a component | None | None | No `docs/adr/` |
| products | Documents; private. Holds the PRDs, `centurion/prd.md`, `planar/prd.md` and `impulsor/prd.md` | Not a component | Not required | Not required | Not required |
| project-standards, .github | Documents; public | Not components | Not required | Not required | Not required |
| .github-private | Documents; private. Has no root `README.md`, only `profile/README.md` | Not a component | Not required | Not required | Not required |

### Developer documentation, examples, publishing, public content, diagrams

| Repository | Developer documentation (if consumed) | Examples | Publishes | Public content | Mermaid |
|---|---|---|---|---|---|
| centurion-engine | Quickstart: sections of `README.md` ("Quick start", "Using it from your project"); no `docs/quickstart.md`. Guides: no `docs/guides/`. API reference: Doxygen `///` contracts, linted by `make doc-lint`, none generated | `src/examples/`, built and tested by `make test-all`; meets the examples rule (owner, 2026-12-07); only the name differs from the proposed `examples/` | No: private | Not public | `docs/data-model.md`; `docs/architecture.md`, six diagrams with four sequence diagrams (2026-12-07) |
| centurion | Consumed (owner, 2026-12-07). Quickstart: none. Guides: none. API reference: none generated | No examples directory | No: private | Not public | Only in `docs/legacy/` |
| impulsor | Not consumed | No examples directory; `scenarios/` holds scenario files | No: private | Not public | None |
| planar | Quickstart: the "Installation and status" section of `README.md`; no `docs/quickstart.md`. Guides: no `docs/guides/`. API reference: none generated | No examples directory of code; `plugins/planar/examples/` holds a sample user configuration | No site | A search on 2026-12-06 for the words revenue, funding, competitor, investor and employer found none. Not otherwise reviewed | `docs/architecture.md`, `docs/methodology.md`, `docs/evals/`, `docs/formal/README.md` |
| locusipse.com | None of the four | No examples directory | It is the organization's site, on GitHub Pages; it publishes no developer documentation | Its guide forbids describing private repositories' plans, funding or people. Not otherwise reviewed | None |
| project-standards | Not code | — | No | The same search found none. Not otherwise reviewed | `general/standards.md`, `general/documentation.md` |
| .github | Not code | — | No | Its guide forbids private content, plans, funding and people. Not otherwise reviewed | None |
| workspace, products, .github-private | Not consumed | — | No: private | Not public | workspace's `docs/methodology.md` |

### Specs in products

How each repository stands against the layout the owner decided on
2026-12-09 (P-53): specs, architecture documents, verification strategies
and ADRs in products under the owning product, proposals at products' top
level, and generated developer documentation in each component repository
([layers](documentation.md#layers),
[required documents](documentation.md#required-documents)). Planar has
moved (2026-12-10); the other products have not.

- **Every component repository but planar differs**: each keeps its spec,
  architecture document and ADRs in its own `docs/`, as the table
  [above](#layers-and-required-documents) shows, and none generates its
  developer documentation. Until its product has moved, those documents stay
  authoritative ([moving to products](documentation.md#moving-to-products)).
- **planar** keeps no spec, architecture document or ADR of its own: they
  moved to products' `planar/` folder on 2026-12-10, its ADRs with the
  prefix `planar-`, and its `AGENTS.md` routes there.
- **Order of the move.** Centurion was to move first, then Planar. Because
  Centurion's work in flight had not finished, the owner moved Planar first
  on 2026-12-10. Centurion follows: the specs, architecture documents and
  ADRs of `centurion` and `centurion-engine`, leaving a pointer in each
  `AGENTS.md`. Each product's verification strategy is written after its
  move. Work in flight finishes under the earlier layout first.
- **products** gains `proposals/` (from P-53) and, in a P-53 pull request,
  the `specs/`, `architecture/`, `verification/` and `adrs/` folders in
  every product, each holding only a README until its product moves.
- **Component `AGENTS.md`.** None follows the updated
  [template](../templates/AGENTS.md) yet; each is changed in its own pull
  request, carrying the change ID.
- **Changes and verification.** [changes](changes.md) and
  [verification](verification.md) apply to changes proposed from
  2026-12-09. Changes already in flight that day finish without a proposal.
- **The workspace checks.** `make check-docs` checks the earlier layout
  (`docs:spec`, `docs:architecture`, `docs:adr`, `docs:adr-index`) in each
  component repository that has not moved; for one that has, it reads the
  product's folder in products and fails if the repository still keeps its
  own copies. Nothing checks the change ID yet. Both
  change in the workspace in their own pull request; a check that compares
  every repository with the new layout confirms when the move is complete.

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

Raised in pull request descriptions before 2026-12-07 and written here on
that date, so they are not lost:

14. **Merge commits and sign-off (resolved 2026-12-08).** GitHub's "Merge
    pull request" commits are exempt from [sign-off](git.md): they add no
    code of their own. The workspace check skips them, and the
    `git:sign-off` known differences they caused are removed.
15. **PR template coverage (resolved 2026-12-08).** The organization
    [default template](https://github.com/locusipse/.github/blob/main/.github/pull_request_template.md)
    covers repositories without an override. The workspace inventory checks
    local paths. Review verifies embedded evidence on individual PRs.
16. **A scope in every commit subject?** [git](git.md) shows `type(scope):`;
    most recent commits leave the scope out.
17. **Whose sign-off?** Must `Signed-off-by` match the commit's author? The
    check accepts any sign-off.
18. **The day a rule takes effect.** An inbox item dated on that day counts
    as after it. Is that right?
19. **Where inbox back-links go.** A source column on each PRD requirement, a
    separate line under it, or another place?
20. **Committing digests.** The workspace's digests are ignored by git. Should
    they be committed, and where?
21. **Pruning worktrees of other tools.** `make prune APPLY=1` removes a merged
    branch's worktree first, including worktrees made by other tools. Should
    it skip those?
22. **Two timeouts chosen without a source.** 10 seconds for the SSH probe in
    `make setup`, 60 seconds for the Mermaid parser in `make check-docs`.
23. **The workspace plugin's choices.** The docs and drift auditors run inside
    `audit`; `change` uses general-purpose workers; `change` prunes only the
    branches it has just merged. Confirm or change each.
24. **More shared files.** Should `scripts/shared-files.txt` in the workspace
    also list `.clangd`, the three `cmake/*.cmake` files, the PR template and
    `Doxyfile.lint` (which differs everywhere today)?

Raised by the documentation round of 2026-12-07:

25. **An engine word in the engine's store.** centurion-engine ADR-0033 says
    the engine never learns the words model, prompt, token or tool, but
    `src/store` carries a `token_limit` key in budget provenance. Rename the
    key, or qualify the rule?
26. **Is planar's `docs/methodology.md` the spec under another name?** It
    covers most of Planar's behaviour. Today `docs/spec.md` links it as a
    specialized document; [The spec](documentation.md#the-spec) would fold it
    in if it is the spec itself.
27. **Public pages for private repositories.** Should locusipse.com keep a
    project page for repositories that are still private?
28. **centurion's `docs/documentation-guide.md`** (question 5) now
    contradicts [The spec](documentation.md#the-spec): it names legacy
    documents as the spec and says status changes in the component's
    roadmap.

29. **Answered 2026-12-09.** Publishing from private repositories: GitHub
    Pages is generated only for public repositories, so
    [Publishing](documentation.md#publishing) stands and a private
    component repository publishes nothing until it is public. Proposal
    0002 settles what the public sites may publish.
30. **Names in products.** Partly answered 2026-12-09: the folders are
    `specs/`, `architecture/`, `verification/` and `adrs/` in every product,
    `prd.md` stays a file, and the anchor is `specs/spec.md`. Still
    proposed: a moved ADR's prefix (`<repository>-NNNN-<title>.md`), a
    proposal's file name, the branch form `p-<number>-` and the pin line
    `Spec: locusipse/products@<sha>`.
31. **Answered 2026-12-09.** Repositories without a product folder:
    etcli-zig, etcli-cpp and installer are utilities
    ([documentation](documentation.md#layers)). Each owns itself and gets
    a folder in products at `utilities/<utility>/`, with a PRD.

## History

- 2026-12-09: specs, architecture documents, verification strategies and
  ADRs move to products under the owning product, and every change starts
  with a proposal there and carries its change ID (P-53):
  [documentation](documentation.md#layers) is changed, and
  [changes](changes.md) and [verification](verification.md) are new; git,
  inbox and agent guides gain the change ID and the component guide part,
  and the `AGENTS.md` template links products. A utility, a component with
  no product vision of its own, owns itself and keeps a PRD. Every component repository
  differs until its product moves ([specs in products](#specs-in-products)).

- 2026-12-09: documentation gains [Tone](documentation.md#tone) and
  [Repository files](documentation.md#repository-files): a fixed set of root
  files, the README as a front page under 300 lines with fixed sections,
  CONTRIBUTING per public repository, the code of conduct and security
  policy once in `.github`, and dated material out of component
  repositories. The workspace's `make check-docs` checks them from today;
  every repository's differences are recorded under Known differences.
- 2026-12-09: etcli-zig, the Zig CLI library, joins the table above; it
  follows the Zig standards. The `zig:cli-handlers` *Detect:* line now also
  lists a `main.zig` that doesn't use etcli yet, which the refactor scan of
  Planar missed.
- 2026-12-09: the CI rules (`ci:manual-only`) leave these standards. How
  workflows are triggered is an organization setting, kept with the
  organization's other settings, and is no longer a standard here. planar's
  known difference for it is removed.
- 2026-12-09: etcli-zig documents every `pub` declaration
  (locusipse/etcli-zig#10) and runs its CI workflow by hand only
  (locusipse/etcli-zig#12), so its `zig:pub-doc-comment` and
  `ci:manual-only` known differences are removed.
- 2026-12-09: Zig gains a CLI layout ([zig cli](../zig/docs/cli.md)): parse
  arguments with etcli; `main.zig` holds the configuration, builds the tree
  and runs it; up to three verbs stay in `main.zig`, and from the fourth
  each verb lives in `handlers/<domain>/`. Planar's `native/` CLI differs
  until its refactor onto etcli; both differences are recorded under Known
  differences.
- 2026-12-09: Zig gains a comment guide ([zig comments](../zig/docs/comments.md)).
  Every Zig file opens with a `//!` comment, and every `pub` declaration of
  a library module has a `///` comment. Review checks both. Planar's
  `native/` lacks the file comments, and etcli-zig lacks part of its
  declaration comments; both are recorded under Known differences until
  they are fixed.
- 2026-12-09: branch prefixes are `feat/`, `fix/`, `ref/`, `docs/`,
  `test/`, `build/` and `spike/` ([git](git.md#branches)); `chore/` and the
  `chore` commit type are gone, and `build` is a commit type. Existing
  branches keep their names. The workspace check reports branch names
  outside the set and does not fail on them.
- 2026-12-08: a known difference for a git rule that lists commits covers
  only those commits.
- 2026-12-08: the owner keeps the unsigned non-merge commits on centurion,
  products, centurion-explorer and product-workbench as known differences
  rather than rewriting their default branches.
- 2026-12-08: question 14 is answered: GitHub's pull-request merge commits
  are exempt from sign-off ([git](git.md)). The ten `git:sign-off` known
  differences that merge commits caused are removed.
- 2026-12-07: questions 14 to 28 are written down: twelve raised only in
  pull request descriptions, and four from the documentation round.
- 2026-12-07: centurion-engine, centurion, impulsor, planar and locusipse.com
  each gained `docs/spec.md`, an architecture document and an indexed
  `docs/adr/` where they lacked them, and their product content moved to
  products, each in its own pull request. Their Known differences for
  `docs:spec`, `docs:architecture`, `docs:adr`, `docs:adr-index`,
  `docs:routing` and `docs:diagrams` are removed.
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
