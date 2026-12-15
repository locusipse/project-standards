# The rule index

Run the commands from a Git checkout with Python 3.11 or newer. The
[entry format](../general/standards.md#the-rule-entry) defines the source.
Run `make index` after editing entries, then `make check test`. Commit
`rules.json` with the source so readers can query a release without Python.
The generator includes new, unignored Markdown. Stage those guides too.

## Profiles

The [TOML example](../templates/standards.toml) describes the selector input
for one repository. A workspace may keep one shared pin and supply the
components of each member from its own configuration. It can pass a
temporary manifest to the CLI without changing or cloning that member.
Paths are relative to the logical repository root regardless of where the
manifest lives. For a single component, keep the first table and use
`.` as the path. A standalone user can pass any local manifest path.

Use a checkout of the pinned release. A different catalog version fails
validation. Profile queries read the checkout, including local edits.

```sh
tools/rule_index.py --manifest templates/standards.toml
tools/rule_index.py --manifest templates/standards.toml --path web/src/page.ts --json
tools/rule_index.py --profile python,sql:cli:production --status decided
tools/rule_index.py --profile typescript:service:vertical-slice --capability multi-tenant --status proposed
```

| Field | Meaning |
|---|---|
| `schema_version` | Integer 1 for this manifest format |
| `version` | Exact catalog version, shared by all components |
| `[[component]]` | One or more tables. Unknown keys and duplicate paths fail |
| `path` | Unique repository-relative directory with forward slashes. Use `.` for the root. No traversal, drive prefix, trailing slash or redundant segments |
| `areas` | Array of [opt-in areas](../general/standards.md#the-index-versions-and-profiles). An empty array selects general areas only |
| `shape`, `scope` | One [shape and scope](../shapes/README.md) per component |
| `capabilities` | Optional array of [applicability selectors](../general/standards.md#stdapplies-line--an-applies-line-narrows-a-rule-to-shapes-and-scopes). Defaults to none |

Path selection compares whole segments, case sensitively, without reading
the consumer filesystem. The deepest enclosing table wins. Nested tables
declare their complete settings. An uncovered path fails. Omit `--path` to
list all components. Use a separate table for shared code or tooling.
The short profile form previews one component. Repeat `--capability` as needed.

Output has tab-separated owner, status and ID columns. The owner is
`repository` for shared rules or the component path. The default includes
both statuses. Only decided rules are binding. Proposed rules are advisory.
JSON groups full records under `repository` and `component[].rules` and
includes component settings, catalog version and index schema version.
The query selects candidates. A reviewer still checks conditions in the
rule text, declared capabilities and documented exceptions.

## Index schema

| Field | Meaning |
|---|---|
| `schema_version`, `version` | Integer index format version and catalog release string |
| `summary.areas.<area>`, `summary.total` | Counts of rules, decided, proposed, declared, review and detect |
| `rules[].id`, `area`, `title` | Stable rule ID, prefix and heading text. Records sort by ID |
| `file`, `anchor` | Relative link target as `file#anchor` |
| `subject` | Consumer queries select repository and component rules. Catalog and organization rules remain in the full index |
| `status` | `decided` or `proposed` |
| `check.kind`, `check.text` | `review` when the line begins with review, otherwise `declared`, plus the original instruction |
| `detect` | Null or a hint with kind (lint, search, judgement) and text |
| `applies` | Arrays of shapes, scopes and capabilities. Empty dimensions are unrestricted |
| `since`, `changed` | Version strings or null |
| `digest` | SHA-256 of the entry including its heading, normalized to LF with one trailing newline |

A declared check may still need implementation. Reviewers interpret search
hints and verify tool availability. Never execute arbitrary hint text. A
consumer records which checks actually ran and which it enforces.

## Release review

```sh
git show v0.1.0:index/rules.json > "${TMPDIR:-/tmp}/previous-rules.json"
tools/rule_index.py --compare "${TMPDIR:-/tmp}/previous-rules.json"
make check BASE=origin/main
```

Comparison reports added and removed IDs and changed fields, including
status, subject, applicability, checks and detection. A text change may
affect wording, examples or requirements. Review the diff, record the
classification and IDs in the changelog, and apply the
[version policy](../general/standards.md#the-index-versions-and-profiles).
Comparison rejects incompatible index formats.

Generation and checking compare against HEAD by default. Use the branch
point as BASE to catch deletions already committed. For a deliberate
retirement, add one line of the form ``- Removed: `area:name`.`` to the
changelog. Never reuse an ID. The manual CI workflow checks the branch
point and runs the tests.
