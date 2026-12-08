# Pull request templates

The [default template](pull_request_template.md) is the source for each repository’s
`.github/pull_request_template.md`. Edit the source here first. Once it merges,
copy it into each adopting repository and open a pull request there.

The [organization default](https://github.com/locusipse/.github/blob/main/.github/pull_request_template.md) supplies this template when a repository has no local override.

From an adopting repository with a current sibling checkout of project-standards:

```sh
mkdir -p .github
cp ../project-standards/pr-templates/pull_request_template.md .github/pull_request_template.md
cmp ../project-standards/pr-templates/pull_request_template.md .github/pull_request_template.md
```

In **Verification**, describe what you ran and caption the behavior each attachment shows.
Capture PR-only screenshots and recordings in a temporary directory outside the checkout.
Drop the files into the description editor on GitHub or upload them with the CLI:

```sh
gh pr edit 123 --attach '/tmp/demo.mp4'
```

Place the uploaded video URL on its own line below its caption in **Verification**.
Use image Markdown with meaningful alt text for uploaded screenshots. Save and inspect
the rendered description before marking the PR ready. The reviewer must be able to
play the video and see the image there. A repository, release, download or external
watch link alone does not meet this check. A README may link to the PR for the demo.
Track media in Git only when it has a separate product, documentation or test-fixture
purpose. The [git guide](../general/git.md#pull-requests) records the owner decision.
