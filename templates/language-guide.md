# <Language> conventions

<One paragraph: which projects this covers and the toolchain baseline.>

## Doctrine

<Five to eight principles, each one line. They should be the reasons behind
the rules below.>

## Layout

<The directory tree for each shape this language is used for (see
[shapes](../shapes/README.md)), and a "where code belongs" table.>

## Reference

| Document | Covers |
|---|---|
| [Style](docs/style.md) | Naming, formatting, modules or packages, ownership, errors |
| [Comments](docs/comments.md) | API contracts and how they are checked |
| [Build and tooling](docs/tooling.md) | Toolchain, build system, dependencies, formatter and linter configs |
| [Testing](docs/testing.md) | Where tests live, what makes a gate meaningful |

## Rule entries

Every rule in the guide and its documents is an entry in the form
[the rule entry](../general/standards.md#the-rule-entry) defines, with
snippets written for the rule and no project named:

````markdown
### <area>:<name> — <the rule in one line>

<The rule: what must hold.>

Why: <the reason, one or two sentences.>

Good:

```<lang>
<a short snippet written for this rule>
```

Bad:

```<lang>
<the same, breaking it>
```

*Status:* decided | proposed
*Check:* review | <check name> (`<area>:<name>`)
*Detect:* lint | search | judgement: …
*Subject:* component
*Applies:* <shapes>; scope: <scopes>; capability: <alternatives>
*Since:* <version>
*Changed:* <version>
````

Add the guide's area to the table in
[`std:areas`](../general/standards.md#the-index-versions-and-profiles), and
run `make index`.

## Configurations

<The formatter and linter configs in this directory, and what each one
checks. Rules that no tool checks are left to review.>
