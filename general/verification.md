# Verification

What counts as verified, the levels of testing, and how a change is checked
against its proposal. This is the method for any product. How one product
applies it, naming its components and surfaces, is that product's
verification strategy in the product repository
([documentation](documentation.md#layers)). How each language writes its
tests is in its guide, such as [cpp testing](../cpp/docs/testing.md) or
[python testing](../python/docs/testing.md).

## What counts as verified

A change is verified when all of these hold. Each rule is kept where it is
linked; this list only gathers them.

- The repository's "verify before done" command passes
  ([agent guides](agent-guides.md#what-goes-in-it)).
- The pull request's Verification section says what was run and what was
  observed, with the evidence attached ([git](git.md#pull-requests),
  [PR template](../pr-templates/README.md)).
- A bug fix starts with a red test ([git](git.md#commits)).
- Examples build and run under the verify command
  ([documentation](documentation.md#examples)).
- The proposal's acceptance checks pass, and its evaluation found no
  mismatch left open ([Evaluation](#evaluation)). **Decided** on
  2026-12-09.

*Check:* review.

## Levels of testing

**Proposed.** Tests and evals stay in the repository whose code they
exercise. A product's verification strategy says which of these levels each
of its surfaces gets:

| Level | Checks | Where |
|---|---|---|
| Unit | One module or function, without its collaborators | The component repository, per its language guide |
| Integration | Components of one repository together, with real storage, processes or protocols | The component repository |
| End to end | A scenario across repositories or products, as a user runs it | The end-to-end scenario repository ([documentation](documentation.md#public-and-private-repositories)) |
| Eval | The behaviour of an agent or a model-driven step, graded over saved runs | The component repository, or the end-to-end scenario repository across products |
| Acceptance | The acceptance checks a proposal states | Wherever the proposal places them; run at [Evaluation](#evaluation) |

*Check:* review.

## Evaluation

**Decided** by the owner on 2026-12-09 (change P-53;
[changes](changes.md#the-steps)).

- Before the code merges, what was built is compared with the proposal
  commit each pull request pins.
- On a mismatch the proposal wins by default, and the code is fixed.
- Amending the proposal instead needs the owner's approval. Each code pull
  request then pins the amended commit, and the evaluation runs again.
- The result is recorded on the proposal's pull request, which links each
  code pull request.

*Check:* review, helped by the workspace's `/workspace:evaluate`
([changes](changes.md#tooling)).

## Sources

The list under [What counts as verified](#what-counts-as-verified) gathers
rules decided elsewhere, each with its own source. The acceptance-check
condition and [Evaluation](#evaluation) are the owner's decision of
2026-12-09 in P-53, which also placed the shared testing and verification
method here. The [levels](#levels-of-testing) are **proposed**, read from the
tests and evals the repositories and the end-to-end scenario repository hold as of December
2026.
