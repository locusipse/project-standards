# <repository>

<One paragraph: what this repository is, its role in the organization, its
language and build, and what it must never become.>

Follow [project-standards](https://github.com/locusipse/project-standards)
for <language> and the <shape> shape. This guide adds only what is specific to
this repository.

## Context routing table

Find the area you're touching and read that source of truth first.

| If the work is about… | Read first |
|---|---|
| What the product does: the spec, in products | [<product>/specs/](https://github.com/locusipse/products/tree/main/<product>/specs) |
| Components, boundaries, where code goes | [<product>/architecture/](https://github.com/locusipse/products/tree/main/<product>/architecture) |
| Recorded decisions | [<product>/adrs/](https://github.com/locusipse/products/tree/main/<product>/adrs) |
| How the product is tested and verified | [<product>/verification/](https://github.com/locusipse/products/tree/main/<product>/verification) |
| Style, naming, comments, build, tests | [project-standards/<language>](https://github.com/locusipse/project-standards/tree/main/<language>) |

Register every new README or guide in this table or from a linked document.
The developer documentation is generated from the product's specs and this
code; change the spec in products, not the generated pages.

## Rules

- <Module or package prefix and namespace.>
- <How targets or packages are created, and where dependencies are declared.>
- <Boundaries: what may not depend on what.>
- <Changes that need an ADR first.>
- <Exceptions to project-standards, each with its reason.>

## Safety

<Delete if nothing here has side effects. Otherwise: what needs the owner's
go-ahead in the session, and what must never be read or changed.>

## Workflow

Follow [git.md](https://github.com/locusipse/project-standards/blob/main/general/git.md).
Every change starts with a proposal in products and carries its change ID
([changes](https://github.com/locusipse/project-standards/blob/main/general/changes.md)).
Run the tests with `<command>`.
<Add this repository's own requirements, such as `git commit -s`.>

Before reporting work done, run `<command>`. Use `<command>` to format.
