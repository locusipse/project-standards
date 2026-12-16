# <repository>

<One paragraph: what this repository is, its role in the organization, its
language and build, and what it must never become.>

Follow [project-standards](https://github.com/<organization>/project-standards)
for <language> and the <shape> shape. This guide adds only what is specific to
this repository. Record exceptions below.

## Context routing table

Find the area you're touching and read that source of truth first.

| If the work is about… | Read first |
|---|---|
| Style, naming, comments, build, tests | [project-standards/<language>](https://github.com/<organization>/project-standards/tree/main/<language>) |

Register every new README or guide in this table or from a linked document.

## Rules

- <Module or package prefix and namespace.>
- <How targets or packages are created, and where dependencies are declared.>
- <Boundaries: what may not depend on what.>
- <Changes that need an ADR first.>
- <Exceptions to project-standards, each with its reason.>
- Comments, user-visible strings, test names and docs cite a decision, spec
  section, requirement, task or change only by a link the reader can open;
  otherwise they state the reason in words
  ([docs:resolvable-references](https://github.com/<organization>/project-standards/blob/main/general/documentation.md#docsresolvable-references--comments-user-visible-strings-test-names-and-docs-cite-only-what-their-reader-can-open)).

## Safety

<Delete if nothing here has side effects. Otherwise: what needs the owner's
go-ahead in the session, and what must never be read or changed.>

## Workflow

Follow [git.md](https://github.com/<organization>/project-standards/blob/main/general/git.md).
Run the tests with `<command>`.
<Add this repository's own requirements, such as `git commit -s`.>

Before reporting work done, run `<command>`. Use `<command>` to format.
