# The rule index

`rules.json` is generated from the rule entries in the guides
([`std:rule-index`](../general/standards.md#the-index-versions-and-profiles)).
Do not edit it: run `make index`. `make check` fails when it is stale.

## Fields

| Field | Holds |
|---|---|
| `version` | The catalog's version, from `VERSION` |
| `summary.areas.<area>` | Counts for one area: `rules`, `decided`, `proposed`, `automated`, `review`, `detect` |
| `summary.total` | The same counts for the whole catalog |
| `rules[].id` | The rule's ID, `<area>:<name>`; the list is sorted by it |
| `rules[].area` | The part of the ID before the colon |
| `rules[].title` | The rule in one line, from its heading |
| `rules[].file`, `rules[].anchor` | Where the entry is: `<file>#<anchor>` links to it |
| `rules[].status` | `decided` or `proposed` |
| `rules[].check.kind` | `review` when the *Check:* line starts with review, otherwise `automated` |
| `rules[].check.text` | The *Check:* line |
| `rules[].detect` | `null`, or `kind` (`lint`, `search` or `judgement`) and `text`, from the *Detect:* line |
| `rules[].applies.shapes`, `rules[].applies.scopes` | From the *Applies:* line; an empty list means every shape or every scope |
| `rules[].since`, `rules[].changed` | From the *Since:* and *Changed:* lines, or `null` |
| `rules[].digest` | SHA-256 of the entry's text, heading included |

## Uses

- The rules one repository follows:
  `tools/rule_index.py --profile python,sql:cli:production`.
- The rules that changed between two releases: compare `id` and `digest`
  across the two versions of this file.
- The rules a search can find breaks of: those whose `detect.kind` is `lint`
  or `search`.
