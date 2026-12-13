# Pull request templates

The [default template](pull_request_template.md) is the source for each repository’s
`.github/pull_request_template.md`. Edit the source here first. Once it merges,
copy it into each adopting repository and open a pull request there.

Everything above the line `<!-- Repository checklist: a repository may change only what follows this line. -->` is identical in every copy. A repository adds its own checks only in the **Repository checklist** part below that line, or leaves it empty. A copy must match the source above the marker, byte for byte:

```sh
marker='<!-- Repository checklist: a repository may change only what follows this line. -->'
diff <(sed "/^${marker}\$/q" ../project-standards/pr-templates/pull_request_template.md) \
     <(sed "/^${marker}\$/q" .github/pull_request_template.md)
```

A pull request opened with a body file (`gh pr create --body-file`) still fills each section of the template, since the file replaces the template. In a section that does not apply, write "None".

The sibling [proposal](../templates/proposal.md) and [ADR](../templates/adr.md) templates cover the other documents a change brings.

A copy in the organization's default community-health repository supplies this template when a repository has no local override.

From an adopting repository with a current sibling checkout of project-standards:

```sh
mkdir -p .github
cp ../project-standards/pr-templates/pull_request_template.md .github/pull_request_template.md
```

Copies may differ below the marker line, so compare the part up to and including it:

```sh
diff <(sed -n '1,/^<!-- Repository checklist:/p' ../project-standards/pr-templates/pull_request_template.md) \
     <(sed -n '1,/^<!-- Repository checklist:/p' .github/pull_request_template.md)
```

A fresh copy, before its Repository checklist is filled in, may still be compared whole with `cmp`.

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
purpose. The [git guide](../general/git.md#pull-requests) holds the rule (`git:pr-verification`).
