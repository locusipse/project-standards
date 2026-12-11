# Adoption

Which standards each repository follows, and where it differs. Update this
when a standard changes or a repository adopts one. A standard is merged here
first and applied to each repository in its own pull request
([standards](standards.md#set-here-first-applied-second)); until then, this
page says which repositories still differ.

| Repository | Languages | Follows | Agent guide | Known differences |
|---|---|---|---|---|
| etcli-zig | Zig | [zig](../zig/README.md) | `CLAUDE.md` links to `AGENTS.md` | — |
| etcli-cpp | C++ | [cpp](../cpp/README.md) | `CLAUDE.md` links to `AGENTS.md` | — |
| planar | Zig, Python, Markdown plugin | [SQL migrations](sql-migrations.md), [zig](../zig/README.md), [python](../python/README.md), [plugins](../plugins/README.md), shell | `CLAUDE.md` links to `AGENTS.md` | Manifests still name `rdrsss/planar` ([plugins decision 5](../plugins/DECISIONS.md)) |
| locusipse.com | Hugo templates, CSS, Python (`scripts/engrave.py`) | python, shell | `CLAUDE.md` links to `AGENTS.md` | No Hugo or web guide yet |
| .github | Markdown | [documentation](documentation.md) | `CLAUDE.md` links to `AGENTS.md` | — |
| media-vault (`rdrsss`) | Swift | — (Swift guide to write) | `AGENTS.md` | — |

This page lists only public repositories. Which standards each private
repository follows, its known differences and how it stands against the
documentation rules are kept in the organization's tooling, since a public
repository never names a private one
([public and private repositories](documentation.md#public-and-private-repositories)).

Every repository follows [dependencies](dependencies.md) (decided
2026-12-09). Planar adds etcli-zig at `extern/etcli-zig` in its move onto
etcli
([spec](https://github.com/locusipse/planar/blob/main/specs/cli-on-etcli/v1/prd.md)).

Planar adopts the [SQL migration standard](sql-migrations.md) in its native
ledger change.

Every repository follows [git](git.md) (sign-off on every commit, red test
before every bug fix), [documentation](documentation.md) and
[agent guides](agent-guides.md).

The [shared PR template](../pr-templates/README.md) includes Verification for
all changes (owner decision, 2026-12-07).

The owner extended verification on 2026-12-08 to require inline GitHub uploads
for PR-only media. The rollout covers the organization default and the
repositories' local templates. Review checks the saved description.

## Rule dates

The date each rule took effect, for the rules the organization's checks
apply by date: `check-standards` checks only commits made after a git rule
took effect, and `check-inbox` applies an inbox rule only to items dated from when it took effect. Where no source gives a
date, the cell is `—`, the check reports what it finds and asks, and the
owner gives the date. Never fill in a date no source gives.

| Rule | Took effect | Source |
|---|---|---|
| `git:sign-off` | 2026-12-06 | [git](git.md#sources): the owner made it org-wide on 2026-12-06. planar and a private component repository required it earlier, from a date no source gives. Observed: the first commit carrying a sign-off in planar is `f690cae` (2026-11-14); that dates the practice, not the rule |
| `git:conventional-subject` | — | [git](git.md#commits): taken from the repositories' guides as of December 2026; none gives a date. Ask the owner |
| `git:branch-prefix` | 2026-12-09 | [git](git.md#branches): the owner's decision of 2026-12-09. Branches are not history, so the check reports names outside the set and never fails |
| `git:no-ai-trailer` | — | [git](git.md#commits): taken from the repositories' guides as of December 2026; none gives a date. Ask the owner |
| `inbox:destination` | 2026-12-06 | the owner's decision of 2026-12-06 that every status other than `new` names its destination or its reason |
| `inbox:backlink` | 2026-12-06 | the same decision, that the destination links back to the item |

## Known differences

A difference the owner has chosen to keep for now, as an exception or until
the repository is changed ([standards](standards.md#checks-detect-and-report)).
A check that finds one reports it as known, not as a failure. Repository is
the name of a public repository; the known differences of private
repositories are kept in the organization's tooling. Rule is the key named in the rule's *Check* line, such as
`docs:spec`. Since is the date the difference was recorded.
A known difference for a git rule that lists commit hashes covers only those
commits; any other commit that breaks the rule fails the check. One that
lists none covers the rule for the whole repository.

The rows below were proposed by the first audit with the organization's
checks on 2026-12-06. They record what
differs today; each one is the owner's to keep, change or drop
([standards](standards.md#checks-detect-and-report)).

| Repository | Rule | Difference | Since |
|---|---|---|---|
| planar | `zig:module-comment` | none of the 9 files in native/ opens with a `//!` comment (review) | 2026-12-09 |
| planar | `zig:cli-etcli` | native/main.zig parses arguments by hand (`Options.parse`, 21 `eq(u8, arg, …)` branches) and writes its usage text by hand; the refactor onto etcli closes it (review) | 2026-12-09 |
| planar | `zig:cli-handlers` | native/main.zig handles about 20 verbs itself, with no handlers/ directory; the same refactor closes it (review) | 2026-12-09 |
| planar | `docs:examples` | no examples/ (check FAIL); the sample settings file in plugins/planar/examples/ left with the spec plugin (tag planar-plugin-v0.1.0) | 2026-12-06 |
| planar | `docs:guides` | no docs/guides/ (check FAIL) | 2026-12-06 |
| planar | `docs:quickstart` | no docs/quickstart.md; README.md has an Installation and status section (question 8; check FAIL) | 2026-12-06 |
| planar | `git:conventional-subject` | 3 of 4 non-merge commits since 2026-12-06 have no scope; the rule has no date yet | 2026-12-06 |
| locusipse.com | `docs:examples` | no examples/ (rule 8, proposed location; check FAIL) | 2026-12-06 |
| locusipse.com | `docs:guides` | no docs/guides/ (rule 8, proposed location; check FAIL) | 2026-12-06 |
| locusipse.com | `docs:quickstart` | no docs/quickstart.md (rule 8, proposed location; check FAIL); applies if a public repository counts as consumed | 2026-12-06 |
| locusipse.com | `git:conventional-subject` | cde1ecd uses type docs with no scope; the rule has no date yet | 2026-12-06 |
| .github | `git:conventional-subject` | both authored commits (53a91dc, 1d89bcf) omit the scope and 0433230 (web edit) is not in the form; the rule has no date yet | 2026-12-06 |
| project-standards | `docs:links` | relative links in templates/ point at files that exist only in a repository made from the template (check FAIL) | 2026-12-06 |
| project-standards | `git:conventional-subject` | 7 of 8 own commits have no scope; 3 imported commits (6826155, a5e4c1d, dd90323) and the 2 GitHub merge subjects are not in the form; the rule has no date yet | 2026-12-06 |
| .github | `docs:license` | public and no LICENSE at the root (check FAIL; repository files, decided 2026-12-09) | 2026-12-09 |
| .github | `docs:community` | missing the organization's CODE_OF_CONDUCT.md, SECURITY.md (check FAIL; repository files, decided 2026-12-09) | 2026-12-09 |
| locusipse.com | `docs:license` | public and no LICENSE at the root (check FAIL; repository files, decided 2026-12-09) | 2026-12-09 |
| locusipse.com | `docs:contributing` | public, holds code and no CONTRIBUTING.md (check FAIL; repository files, decided 2026-12-09) | 2026-12-09 |
| locusipse.com | `docs:readme-sections` | missing ## Status, ## Getting started, ## Documentation (check FAIL; repository files, decided 2026-12-09) | 2026-12-09 |
| planar | `docs:contributing` | public, holds code and no CONTRIBUTING.md (check FAIL; repository files, decided 2026-12-09) | 2026-12-09 |
| planar | `docs:changelog` | tags releases and has no CHANGELOG.md (check FAIL; repository files, decided 2026-12-09) | 2026-12-09 |
| planar | `docs:readme-sections` | missing ## Status, ## Getting started, ## Documentation, ## License (check FAIL; repository files, decided 2026-12-09) | 2026-12-09 |
| etcli-zig | `docs:community` | own CODE_OF_CONDUCT.md; the organization's in .github applies (check FAIL; repository files, decided 2026-12-09) | 2026-12-09 |
| etcli-zig | `docs:readme-length` | 544 lines; the limit is 300 (check FAIL; repository files, decided 2026-12-09) | 2026-12-09 |
| etcli-zig | `docs:readme-sections` | missing ## Status, ## Getting started (check FAIL; repository files, decided 2026-12-09) | 2026-12-09 |
| etcli-cpp | `docs:community` | own CODE_OF_CONDUCT.md; the organization's in .github applies (check FAIL; repository files, decided 2026-12-09) | 2026-12-10 |

## Documentation layers and developer documentation

How each repository stands against the documentation rules the owner decided
on 2026-12-06: [layers](documentation.md#layers),
[required documents](documentation.md#required-documents),
[developer documentation](documentation.md#developer-documentation),
[examples](documentation.md#examples), [publishing](documentation.md#publishing),
[public repositories](documentation.md#public-and-private-repositories) and
[diagrams](documentation.md#diagrams). Read from each repository's default
branch on 2026-12-06. An existing document is mapped onto a layer only where
it clearly fits; where it does not, the question is listed
[below](#questions-for-the-owner). Nothing has been renamed or moved, and no
repository has been changed to follow these rules yet.

Which repositories hold code, are public or are consumed is from the
manifest of the organization's tooling.

### Layers and required documents

| Repository | Kind | Links its owning product | Spec | Architecture | ADRs and index |
|---|---|---|---|---|---|
| planar | Code; public; consumed | Yes, Planar, in `AGENTS.md` | Moved to `planar/specs/` in the product repository on 2026-12-10 (`spec.md`, linking `methodology.md` and the plugin references) | Moved to `planar/architecture/` in the product repository on 2026-12-10 | Moved to `planar/adrs/` in the product repository on 2026-12-10, as `planar-NNNN-*.md`, indexed in its `README.md` |
| locusipse.com | Code (Hugo templates, `scripts/engrave.py`); public; consumed | Yes, company, in `AGENTS.md` (owner, 2026-12-07) | `docs/spec.md` (2026-12-07) | `docs/architecture.md` (2026-12-07) | `docs/adr/`, indexed in `docs/adr/README.md` (2026-12-07) |
| project-standards, .github | Documents; public | Not components | Not required | Not required | Not required |

### Developer documentation, examples, publishing, public content, diagrams

| Repository | Developer documentation (if consumed) | Examples | Publishes | Public content | Mermaid |
|---|---|---|---|---|---|
| planar | Quickstart: the "Installation and status" section of `README.md`; no `docs/quickstart.md`. Guides: no `docs/guides/`. API reference: none generated | No examples directory of code; the sample user configuration in `plugins/planar/examples/` left with the spec plugin (tag `planar-plugin-v0.1.0`) | No site | A search on 2026-12-06 for the words revenue, funding, competitor, investor and employer found none. Not otherwise reviewed | None since `docs/evals/` and `docs/formal/` left with the spec plugin (tag `planar-plugin-v0.1.0`) |
| locusipse.com | None of the four | No examples directory | It is the organization's site, on GitHub Pages; it publishes no developer documentation | Its guide forbids describing private repositories' plans, funding or people. Not otherwise reviewed | None |
| project-standards | Not code | — | No | The same search found none. Not otherwise reviewed | `general/standards.md`, `general/documentation.md` |
| .github | Not code | — | No | Its guide forbids private content, plans, funding and people. Not otherwise reviewed | None |

### Specs in the product repository

How each repository stands against the layout the owner decided on
2026-12-09 (P-53): specs, architecture documents, verification strategies
and ADRs in the product repository under the owning product, proposals at
its top level, and generated developer documentation in each component repository
([layers](documentation.md#layers),
[required documents](documentation.md#required-documents)). Planar has
moved (2026-12-10); the other products have not.

- **Every component repository but planar differs**: each keeps its spec,
  architecture document and ADRs in its own `docs/`, as locusipse.com does
  in the table [above](#layers-and-required-documents), and none generates
  its developer documentation. Until its product has moved, those documents
  stay authoritative
  ([moving to the product repository](documentation.md#moving-to-the-product-repository)).
  The private component repositories' standing is kept in the
  organization's tooling.
- **planar** keeps no spec, architecture document or ADR of its own: they
  moved to the `planar/` folder of the product repository on 2026-12-10,
  its ADRs with the prefix `planar-`. Routing to them is kept in the
  organization's tooling guide.
- **Order of the move.** Another product was to move first, then Planar.
  Because that product's work in flight had not finished, the owner moved
  Planar first on 2026-12-10. The other products follow, leaving a pointer in
  each component repository's `AGENTS.md`. Each product's verification
  strategy is written after its move. Work in flight finishes under the
  earlier layout first.
- **The product repository** gains `proposals/` (from P-53) and, in a P-53 pull request,
  the `specs/`, `architecture/`, `verification/` and `adrs/` folders in
  every product, each holding only a README until its product moves.
- **Component `AGENTS.md`.** None follows the updated
  [template](../templates/AGENTS.md) yet; each is changed in its own pull
  request, carrying the change ID.
- **Changes and verification.** changes (now in the organization's tooling guide) and
  [verification](verification.md) apply to changes proposed from
  2026-12-09. Changes already in flight that day finish without a proposal.
- **The organization's checks.** `check-docs` checks the earlier layout
  (`docs:spec`, `docs:architecture`, `docs:adr`, `docs:adr-index`) in each
  component repository that has not moved; for one that has, it reads the
  product's folder in the product repository and fails if the repository
  still keeps its own copies. Nothing checks the change ID yet. Both
  change in the organization's tooling in their own pull request; a check that compares
  every repository with the new layout confirms when the move is complete.

## Questions for the owner

None of these is resolved here. Each stays open until the owner answers it,
and then the answer is written in the standard it changes. A question that
concerns only a private repository keeps its number here, and its text is
kept in the organization's tooling
([public and private repositories](documentation.md#public-and-private-repositories)).

1. **Answered 2026-12-07; concerns a private component repository.** A
   requirements document holding behaviour and its tests is that
   repository's spec, folded into `docs/spec.md`
   ([The spec](documentation.md#the-spec)); its product content goes to its
   own product folder in the product repository.
2. **planar's spec plugin kept its specs under `~/.planar/projects/`**,
   outside the repository, so a clone had no spec; the plugin has since left
   planar (tag `planar-plugin-v0.1.0`). Does a spec kept outside the
   repository meet the spec requirement, or should specs be replicated into
   the repository ([plugins decision 9](../plugins/DECISIONS.md))?
3. **Answered 2026-12-07.** Every repository that holds code writes a
   `docs/spec.md` as the spec's anchor; specialized documents such as
   `protocol.md` and `data-model.md` stay and are referenced; a spec under
   another name, such as a requirements document, is folded in
   ([The spec](documentation.md#the-spec)). *The question was:* **No
   repository has a document called a spec.** Which existing documents, if
   any, are the specs?
4. **planar and a private component repository have no `docs/adr/`.** Do
   they start one, and from which decisions?
5. **Concerns a private component repository**: its own documentation guide
   and whether it stays, moves here or goes.
6. **No repository generates an API reference or publishes a site for
   developer documentation.** Which generator and which hosting
   ([generator and hosting](documentation.md#generator-and-hosting), open)?

Also found while writing this:

7. **Answered 2026-12-07.** Examples in `src/examples/` that build and run
   under the repository's verify command meet the examples rule; only the
   directory name differs from the proposed default.
   *The question was:* **Examples outside `examples/`.** Does a directory
   other than `examples/`, run under the verify command, meet the
   [examples](documentation.md#examples) rule, or is `examples/` required?
8. **A quickstart as a README section.** planar and a private component
   repository have one in `README.md`, not in `docs/quickstart.md`. Does a
   section count?
9. **Partly answered 2026-12-07.** Two private component repositories are
   meant to be open source, so they count as consumed now. **Still open:**
   when they become public, and where their developer documents go until
   then. *The question was:* **A consumed private repository.** A consumed
   repository is private, and only a public repository publishes. Where do
   its developer documents go until it is public? Is any private repository
   about to become public, and so to be treated as consumed?
10. **What holds code.** Does the organization's tooling, which holds the
    check scripts, hold code for the
    [required documents](documentation.md#required-documents)? Do the
    required and developer documents apply to locusipse.com, a website that
    is public and holds code
    ([documents by shape](documentation.md#documents-by-shape), proposed)?
11. **Answered 2026-12-07; concerns a private component repository.** A
    direction document in a component repository that held product content
    was split by layer: product content to the product repository, build
    decisions to ADRs or the architecture document, and the document became
    a pointer.
12. **Partly answered 2026-12-07.** The inbox rules take effect on the date of
    the decision, 2026-12-06, as [Rule dates](#rule-dates) records. The first
    sign-off in planar is observed on 2026-11-14; that dates the practice,
    not the rule. **Still open:** the dates for `git:conventional-subject`
    and `git:no-ai-trailer`.
    *The question was:* **Rule dates.** The dates for `git:conventional-subject` and
    `git:no-ai-trailer`, and the earlier date sign-off took effect in the
    repositories that required it first. Do the inbox rules take effect on
    the date of the decision, 2026-12-06, or on the date this change is
    merged?
13. **A root `README.md` everywhere.** A private documents-only repository
    has none. The proposed
    [documents by shape](documentation.md#documents-by-shape) require one in
    every repository.

Raised in pull request descriptions before 2026-12-07 and written here on
that date, so they are not lost:

14. **Merge commits and sign-off (resolved 2026-12-08).** GitHub's "Merge
    pull request" commits are exempt from [sign-off](git.md): they add no
    code of their own. The organization's check skips them, and the
    `git:sign-off` known differences they caused are removed.
15. **PR template coverage (resolved 2026-12-08).** The organization
    [default template](https://github.com/locusipse/.github/blob/main/.github/pull_request_template.md)
    covers repositories without an override. The organization's inventory
    checks local paths. Review verifies embedded evidence on individual PRs.
16. **A scope in every commit subject?** [git](git.md) shows `type(scope):`;
    most recent commits leave the scope out.
17. **Whose sign-off?** Must `Signed-off-by` match the commit's author? The
    check accepts any sign-off.
18. **The day a rule takes effect.** An inbox item dated on that day counts
    as after it. Is that right?
19. **Where inbox back-links go.** A source column on each PRD requirement, a
    separate line under it, or another place?
20. **Committing digests.** The digests the organization's tooling writes
    are ignored by git. Should they be committed, and where?
21. **Pruning worktrees of other tools.** The organization's `prune` command
    with `APPLY=1` removes a merged branch's worktree first, including
    worktrees made by other tools. Should it skip those?
22. **Two timeouts chosen without a source.** 10 seconds for the SSH probe in
    the organization's setup command, 60 seconds for the Mermaid parser in
    `check-docs`.
23. **The tooling plugin's choices.** The docs and drift auditors run inside
    `audit`; `change` uses general-purpose workers; `change` prunes only the
    branches it has just merged. Confirm or change each.
24. **More shared files.** Should the organization's list of shared files
    also list `.clangd`, the three `cmake/*.cmake` files, the PR template and
    `Doxyfile.lint` (which differs everywhere today)?

Raised by the documentation round of 2026-12-07:

25. **Concerns a private component repository**: a rule of its own about
    which words it never uses, and a key in its store that uses one.
26. **Is planar's `docs/methodology.md` the spec under another name?** It
    covers most of Planar's behaviour. Today `docs/spec.md` links it as a
    specialized document; [The spec](documentation.md#the-spec) would fold it
    in if it is the spec itself.
27. **Public pages for private repositories.** Should locusipse.com keep a
    project page for repositories that are still private?
28. **Concerns a private component repository**: its documentation guide
    (question 5) contradicts [The spec](documentation.md#the-spec).

29. **Answered 2026-12-09.** Publishing from private repositories: GitHub
    Pages is generated only for public repositories, so
    [Publishing](documentation.md#publishing) stands and a private
    component repository publishes nothing until it is public. Proposal
    0002 settles what the public sites may publish.
30. **Names in the product repository.** Partly answered 2026-12-09: the
    folders are `specs/`, `architecture/`, `verification/` and `adrs/` in
    every product, `prd.md` stays a file, and the anchor is `specs/spec.md`.
    Still proposed: a moved ADR's prefix (`<repository>-NNNN-<title>.md`), a
    proposal's file name, the branch form `p-<number>-` and the form of the
    line that pins a proposal commit (changes (now in the organization's tooling guide)).
31. **Answered 2026-12-09.** Repositories without a product folder:
    etcli-zig and two private repositories are utilities
    ([documentation](documentation.md#layers)). Each owns itself and gets
    a folder in the product repository at `utilities/<utility>/`, with a PRD.

## History

- 2026-12-10: etcli-cpp, the C++26 CLI library, joins the table above as it
  goes public; it follows the C++ standards. Like etcli-zig, it keeps its own
  code of conduct until the organization's is in `.github`.
- 2026-12-10: a public repository never links to or names a private one,
  and the organization's tooling guide carries all routing into private
  repositories ([public and private repositories](documentation.md#public-and-private-repositories),
  owner's decision). These standards now describe the private repositories
  by role: the product repository, the organization's tooling and its
  checks, and the end-to-end scenario repository. This page lists public
  repositories only; the private repositories' rows, known differences and
  questions are kept in the organization's tooling. The `AGENTS.md` template
  no longer links the owning product's folders. Every public repository
  that links to or names a private one differs until it is changed in its
  own pull request.
- 2026-12-09: specs, architecture documents, verification strategies and
  ADRs move to the product repository under the owning product, and every
  change starts with a proposal there and carries its change ID (P-53):
  [documentation](documentation.md#layers) is changed, and
  changes (now in the organization's tooling guide) and [verification](verification.md) are new; git,
  inbox and agent guides gain the change ID and the component guide part,
  and the `AGENTS.md` template links the owning product's folders. A
  utility, a component with no product vision of its own, owns itself and
  keeps a PRD. Every component repository differs until its product moves
  ([specs in the product repository](#specs-in-the-product-repository)).

- 2026-12-09: documentation gains [Tone](documentation.md#tone) and
  [Repository files](documentation.md#repository-files): a fixed set of root
  files, the README as a front page under 300 lines with fixed sections,
  CONTRIBUTING per public repository, the code of conduct and security
  policy once in `.github`, and dated material out of component
  repositories. The organization's `check-docs` checks them from today;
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
  branches keep their names. The organization's check reports branch names
  outside the set and does not fail on them.
- 2026-12-08: a known difference for a git rule that lists commits covers
  only those commits.
- 2026-12-08: the owner keeps the unsigned non-merge commits on four
  private repositories as known differences
  rather than rewriting their default branches.
- 2026-12-08: question 14 is answered: GitHub's pull-request merge commits
  are exempt from sign-off ([git](git.md)). The ten `git:sign-off` known
  differences that merge commits caused are removed.
- 2026-12-07: questions 14 to 28 are written down: twelve raised only in
  pull request descriptions, and four from the documentation round.
- 2026-12-07: planar, locusipse.com and three private component
  repositories each gained `docs/spec.md`, an architecture document and an indexed
  `docs/adr/` where they lacked them, and their product content moved to
  the product repository, each in its own pull request. Their Known differences for
  `docs:spec`, `docs:architecture`, `docs:adr`, `docs:adr-index`,
  `docs:routing` and `docs:diagrams` are removed.
- 2026-12-07: [The spec](documentation.md#the-spec) is decided: `docs/spec.md`
  is the anchor and references specialized spec documents. Question 3 and
  the follow-up to question 11 are answered. Each repository is brought in
  line in its own pull request.
- 2026-12-07: the owner answered questions 1, 7 and part of 3, 9, 11 and 12.
  A requirements document can be a repository's spec; examples in
  `src/examples/` meet the examples rule; two private component
  repositories are consumed, since they are meant to be open source; and a
  direction document in a component repository is product content. One of
  those repositories gains three known differences as a consumed
  repository, and the manifest of the organization's tooling marks it
  consumed in its own pull request.
- 2026-12-06: new rules from the owner's decisions of 2026-12-06:
  [standards](standards.md) (tooling lives in the organization's tooling, a standard is
  set here first and applied second, checks detect and report); the
  inbox status line names a destination or a
  reason, and an item not yet merged is visible, not accepted; and
  [documentation](documentation.md) layers, required documents, developer
  documentation, examples, publishing, public repositories and diagrams.
  Proposed with them: the order of authority, diagram minimums, acceptance
  scenarios in a PRD and documents by shape; the generator and hosting are
  open. Added [Rule dates](#rule-dates), [Known differences](#known-differences),
  how each repository stands against the documentation rules, and the
  [questions for the owner](#questions-for-the-owner). No repository has been
  changed to follow them; each is applied in its own pull request. The inbox
  READMEs in the product repository are brought in line with the status line in their own
  pull request.
- 2026-12-06: [git](git.md) now lets a session merge a pull request on the
  owner's explicit instruction, and requires a merged branch to be deleted on
  the remote and locally. The repositories' guides still say "the owner
  merges", which stays true as the default and needs no change. One document
  differs: the organization's methodology document says sessions never merge, and
  needs the exception added. No repository has "Automatically delete head
  branches" turned on.
- 2026-12-06: the C++ guide now says public fields take a trailing
  underscore, matching the two largest C++ repositories. One repository's
  copy of the guide (`docs/conventions/`, from `rdrsss/conventions-cpp`) was
  replaced with links to `cpp/` here. Sign-off and red tests became org-wide.
  The repositories' guides were brought in line in one PR each.
