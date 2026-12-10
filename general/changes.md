# Changes: proposal first

How a change moves from an intention to merged code, in every repository.
**Decided** by the owner on 2026-12-09 (change P-53), except where a rule is
marked **proposed**.

Every change, whatever its size, starts as a proposal spec in the private
[products](https://github.com/locusipse/products) repository, carries one
change ID across all of its pull requests, and is checked against that
proposal before it merges. The documents it changes are described in
[documentation](documentation.md#layers).

```mermaid
flowchart LR
    propose["1. Propose<br/>proposal PR on products<br/>its number is the change ID"] --> build["2. Build<br/>one PR per repository,<br/>pinned to a proposal commit"]
    build --> evaluate["3. Evaluate<br/>what was built against<br/>the pinned proposal"]
    evaluate -->|mismatch: fix the code| build
    evaluate --> code["4. Merge the code PRs"]
    code --> spec["5. Merge the proposal PR<br/>specs and ADRs updated"]
```

## The proposal

- **Every change has a proposal.** It is a pull request on products that
  adds a file under the top-level `proposals/`. A small fix may be a few
  lines; it still gets a proposal and a change ID.
- **Minimum contents.** Every proposal states four things, however short:
  what changes, why, the products it affects and the acceptance checks.
- **It belongs to no product.** A proposal lists the products it affects, or
  none, so one proposal can cover several products.
- **The proposal pull request carries the spec edits.** Besides the proposal
  file, it changes the specs of each product the proposal lists, and adds an
  ADR in a product's folder when the change makes a lasting decision for
  that product ([documentation](documentation.md#layers)).
- **Inbox items.** A proposal names the inbox item it came from, and the
  item is marked with the change ID when the proposal takes it on
  ([inbox](inbox.md#the-status-line)).
- **Repositories that are not product components.** The workspace,
  project-standards, infrastructure and site repositories follow the same
  pipeline. Their changes get a proposal but change no spec: their standards
  and methodology documents describe them.
- **Outside contributors** cannot see the private products repository, so a
  maintainer opens the proposal for their pull request.
- **File names.** **Proposed:** `proposals/NNNN-<slug>.md`, numbered in the
  order the proposals are opened, as the first one is
  (`0001-centralize-specs-in-products.md`).

*Check:* review.

## The change ID

- The change ID is the number GitHub assigns to the proposal's pull request
  on products. Parallel sessions cannot claim the same one. It is one
  sequence for the whole organization, so a change that spans products
  still has one ID; the sequence has gaps where other pull requests took
  numbers.
- It is written `P-<number>`, without padding: `P-53`.
- **Every pull request of the change** carries it at the start of its
  title: `P-53 docs(standards): move specs into products`. The proposal's
  own pull request too, once GitHub has given it its number.
- **Every branch of the change** carries it, except the proposal's own
  branch, which is named before its number exists. **Proposed** form: the
  description starts `p-<number>-` ([git](git.md#branches)), as in
  `docs/p-53-centralize-specs`.
- One search shows everything in flight for a change:
  `gh search prs "P-53" --owner locusipse --state open`.
- An ID is never reused.

*Check:* review.

## The steps

1. **Propose.** Open the proposal as a pull request on products.
2. **Build.** Open a branch and a pull request on each repository the change
   touches, carrying the change ID. Each pull request pins the commit of the
   proposal pull request it was built against. **Proposed:** it names that
   commit in its description, as `Spec: locusipse/products@<sha>`.
3. **Evaluate.** Compare what was built with the pinned proposal
   ([verification](verification.md#evaluation)).
4. **Merge the code.** The repositories' pull requests merge first.
5. **Merge the proposal.** The proposal pull request merges last, folding
   the proposal into the authoritative specs. The change's ADRs merge with
   it, and the developer documentation then regenerates.

The result: products' `main` always describes what is built, and the open
pull requests are what is in flight. Only the owner merges, unless the owner
says otherwise in the session ([git](git.md#pull-requests)).

*Check:* review.

## When proposals meet

- **Two proposals on one spec.** When one merges, the other rebases its
  proposal pull request, its code pull requests pin the new commit, and its
  evaluation runs again in full.
- **Withdrawn or rejected.** The proposal's pull request is closed unmerged.
  The closed pull request is the record, and its ID is never reused.

*Check:* review.

## Tooling

The pipeline is run from the
[workspace](https://github.com/locusipse/workspace)
([standards](standards.md#tooling-lives-in-the-workspace)): its plugin's
`/workspace:propose` opens a proposal, `/workspace:change` builds it in each
repository with the change ID and the pin, `make proposals` lists the
changes in flight by change ID with each pull request's pin, and
`/workspace:evaluate` evaluates them. Every rule here can still be followed
by hand without them.

## Sources

The owner's proposal of 2026-12-09, P-53, the first in products'
`proposals/`, which was itself run through these steps by hand. The `P-`
spelling is the one its pull request's title uses. The file name of a
proposal, the branch form and the pin line are **proposed**: the proposal
names the ID's place in branches and pins, but not their exact form.
