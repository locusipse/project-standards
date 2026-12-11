# Verification

What counts as verified, the levels of testing, and how a change is checked
against its proposal. This is the method for any product; how one product
applies it, naming its components and surfaces, is that product's
verification strategy ([documentation](documentation.md#layers)). How each
language writes its tests is in its guide, such as
[cpp testing](../cpp/docs/testing.md) or
[python testing](../python/docs/testing.md).

## What counts as verified

### verify:verified — A change is verified only when every condition holds

A change is verified when all of these hold. Each rule is kept where it is
linked; this entry only gathers them.

- The repository's "verify before done" command passes
  ([agent guides](agent-guides.md)).
- The pull request's Verification section says what was run and what was
  observed, with the evidence attached ([git](git.md),
  [PR template](../pr-templates/README.md)).
- A bug fix starts with a red test ([git](git.md)).
- Examples build and run under the verify command
  ([docs:examples](documentation.md#examples)).
- The proposal's acceptance checks pass (`verify:acceptance-checks`, below).

Why: "it works on my machine" is not evidence; each condition is one a
reviewer can check.

Good:

```markdown
## Verification
- `make verify`: passed (log attached).
- New test `test_lease_expiry` failed before the fix, passes after.
- `examples/retry` builds and runs.
```

Bad:

```markdown
## Verification
Tested locally, looks good.
```

*Status:* decided
*Check:* review.

### verify:acceptance-checks — The proposal's acceptance checks pass and no mismatch is left open

The proposal's acceptance checks pass, and its evaluation against the
proposal found no mismatch left open (the change process, in the tooling
guide).

Why: a change can pass every test and still not be the change that was
proposed.

Good:

```markdown
Acceptance checks of proposal 0017: 1 pass, 2 pass, 3 pass.
Evaluation against the proposal: no open mismatch.
```

Bad:

```markdown
Tests pass. Acceptance check 3 not run; the evaluation found the renewal
interval differs from the proposal, left for later.
```

*Status:* decided
*Check:* review.

## Levels of testing

### verify:levels — Tests stay where their code is, at the levels the verification strategy names

Tests and evals stay in the repository whose code they exercise. A product's
verification strategy says which of these levels each of its surfaces gets:

| Level | Checks | Where |
|---|---|---|
| Unit | One module or function, without its collaborators | The component repository, per its language guide |
| Integration | Components of one repository together, with real storage, processes or protocols | The component repository |
| End to end | A scenario across repositories or products, as a user runs it | The scenario repository ([documentation](documentation.md#public-and-private-repositories)) |
| Eval | The behaviour of an agent or a model-driven step, graded over saved runs | The component repository, or the scenario repository across products |
| Acceptance | The acceptance checks a proposal states | Wherever the proposal places them; run when the change is evaluated against its proposal |

Why: a test kept with its code changes with it; a named level per surface
makes gaps visible.

Good:

```markdown
| Surface | Levels |
|---|---|
| Lease store | Unit, integration (real SQLite) |
| Submit-and-run flow | End to end |
```

Bad:

```markdown
The scheduler is tested.   <!-- no levels named; tests for its store kept
                                in another component's repository -->
```

*Status:* proposed
*Check:* review.
