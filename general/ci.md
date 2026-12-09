# Continuous integration

How GitHub Actions workflows run in locusipse repositories. The short
version: CI never runs by itself. The gates run locally, and a hosted run
happens only when someone starts it.

## Workflows run only by hand

- A workflow's `on:` lists `workflow_dispatch` and nothing else. No `push`,
  `pull_request`, `pull_request_target`, `merge_group` or `schedule`
  triggers, in any repository, whether it is public or private.
- Going public does not change this. A repository's documents must not
  promise to "enable CI when public" or treat automatic CI as a readiness
  step.
- A kept workflow says at its top that it runs only by hand, and why, so
  nobody "fixes" it by adding triggers.

Why: CI is part of the feedback loop of the agents and people working on a
branch. Automatic runs on every push and pull request flood that loop with
notifications. The gates are cheaper and faster to run locally, before the
change is reported done.

*Check:* review (`ci:manual-only`).
*Detect:* search: `^\s*(push|pull_request|pull_request_target|merge_group|schedule):`
in `.github/workflows/*.yml` and `.github/workflows/*.yaml`. Examples: bad
`etcli-zig:.github/workflows/ci.yml:4`, good
`etcli-cpp:.github/workflows/ci.yml`.

## Gates run locally

- Every repository's guide names its "verify before reporting done"
  commands ([agent guides](agent-guides.md)). Those commands, run locally,
  are the gate. A pull request's description gives their result as
  verification evidence ([pull request template](../pr-templates/README.md)).
- A workflow, when there is one, runs the same commands as the guide, so a
  hosted run and a local run agree. It does not add gates of its own that
  nobody runs locally.

*Check:* review.

## Deployments (proposed)

**Proposed.** A workflow that publishes rather than checks, such as
locusipse.com's GitHub Pages deploy, may run on `push` to the default
branch. It must not run on pull requests or on other branches.

*Check:* review.

## Sources

The owner decided on 2026-12-09, after saying it many times before, that CI
never runs automatically: automatic runs spam the feedback loop. That sets
the rules in [Workflows run only by hand](#workflows-run-only-by-hand) and
[Gates run locally](#gates-run-locally). The deployment exception is
proposed and waits for the owner.

Repositories that differ on 2026-12-09 are recorded in
[adoption.md](adoption.md#known-differences): etcli-zig (push, pull request
and tag triggers) and planar (pull request and schedule triggers).
