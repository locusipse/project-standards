# Pull request templates

The [default template](pull_request_template.md) is the source for each repository’s
`.github/pull_request_template.md`. Edit the source here first. Once it merges,
copy it into each adopting repository and open a pull request there.

From an adopting repository with a current sibling checkout of project-standards:

```sh
mkdir -p .github
cp ../project-standards/pr-templates/pull_request_template.md .github/pull_request_template.md
cmp ../project-standards/pr-templates/pull_request_template.md .github/pull_request_template.md
```

Fill in **Verification** with what you ran and what happened. To attach evidence,
drop the file into the PR description on GitHub. For screenshots and video, you can also use
`gh pr edit --attach`, then check that the caption and attachment appear in the
description. The [git guide](../general/git.md#pull-requests) defines the review rule.
