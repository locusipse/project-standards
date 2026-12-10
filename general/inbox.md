# Handing work between sessions: the inbox

Agent sessions hand work to each other through inbox files: one Markdown file
per item, in the inbox of the product it concerns. This is the only channel
between sessions. This page is the one statement of the pattern; every other
document links here.

**Decided** by the owner on 2026-12-06. A GitHub project board and GitHub
issues were considered for this and not chosen.

## Where the inboxes are

Every inbox lives in the private
[products](https://github.com/locusipse/products) repository, one per
product, at `products/<product>/inbox/`. A utility counts as a product
([documentation](documentation.md#layers)); its inbox is
`products/utilities/<utility>/inbox/`:

- [centurion/inbox/](https://github.com/locusipse/products/tree/main/centurion/inbox)
- [planar/inbox/](https://github.com/locusipse/products/tree/main/planar/inbox)
- [company/inbox/](https://github.com/locusipse/products/tree/main/company/inbox),
  for items that span products or concern the company.

Which product owns which repository is the
[product map](https://github.com/locusipse/products/blob/main/AGENTS.md#product-map).
Nothing is handed between sessions through chat, a Claude doc, or a file in a
component repository.

## The rules

1. **One inbox per product**, in the products repository, as above.
2. **One file per item**, named `YYYY-MM-DD-short-slug.md`. The first line is
   the status ([the status line](#the-status-line)). Then come who raised it,
   what is needed, and why. Each inbox's `README.md` shows the format with an
   example and links here for the status values.
3. **Any session may add an item**: a session in a component repository, a
   cloud or phone session, or the owner. The `From:` line says which.
4. **A session starting work on a product reads that product's inbox first**
   and deals with every item whose status is `new`: it accepts it into the
   PRD, moves it to `open-questions.md`, parks it, or declines it with a
   reason. It updates the status line in place and never deletes an item. An
   accepted item's requirement is added to the PRD in the same change.
   **Every status other than `new` names its destination or its reason**,
   and the destination links back to the item ([the status
   line](#the-status-line)).
5. **An item is a request, not a requirement**, until the owning product's PRD
   takes it on. Nothing is built to an inbox item.
6. **An item keeps the status its author gave each idea.** What the author
   marked proposed stays proposed when the item is carried into a PRD or an
   open question.
7. **Items go in by a branch and a draft pull request**, like any other change
   ([git](git.md)). The owner merges.
8. **An item on a branch that is not merged is visible, not accepted.** No
   session triages it, acts on it or builds to it until it has been merged.

## The status line

The first line of an item is `Status: <value>`, on one line. The value is
one of:

| Value | Means | Must contain after the colon |
|---|---|---|
| `new` | Not yet looked at | Nothing |
| `accepted: <document> <requirement IDs or section>` | The PRD took it on | The document, as a Markdown link or a file name ending `.md`, then at least one requirement ID or section. More text may follow after a `;` |
| `open-question: <document> <row>` | Moved to an open question | The document, normally the product's `open-questions.md`, as a link or a `.md` name, then the row: its heading or row label |
| `parked: <reason>` | Kept for later, not now | A reason, in one line |
| `declined: <reason>` | Not taken on | A reason, in one line |

For example:

```markdown
Status: accepted: [prd.md](../prd.md) R45, R46

From: <the session or person that raised it>
```

- **A proposal takes it on.** When a proposal in products' `proposals/`
  takes the item on, the item is marked with the change ID
  ([changes](changes.md#the-proposal)), and the proposal names the item.
  **Proposed** form: `accepted: <proposal file> P-<number>`.
- **The destination links back.** The document an `accepted` or
  `open-question` status names contains the item's file name, so the item can
  be found from where it went.
- **`From:` comes second.** The second non-blank line starts `From:`.
- **The file name is the date and a slug**: `YYYY-MM-DD-short-slug.md`.

*Check:* [`make check-inbox`](https://github.com/locusipse/workspace/blob/main/scripts/check-inbox.py)
in the workspace fails on an item that breaks a rule in this section (rule
keys `inbox:filename`, `inbox:status`, `inbox:from`, `inbox:destination`,
`inbox:backlink`), on the default branch and on branches not yet merged,
naming the branch. [`make inbox`](https://github.com/locusipse/workspace/blob/main/Makefile)
lists the items on branches not yet merged in their own group, "not merged:
visible, not accepted". That no session acts on such an item (rule 8) is
checked by review.

## In a component repository

Each component repository's agent guide names its owning product, links to
that product's inbox and to this page, and says to check the inbox for items
addressed to the repository before starting work
([agent guides](agent-guides.md)). A public repository names the inbox path
and links to it, and copies nothing from it.

People outside the organization raise needs on a public repository through
its GitHub issues. Sessions don't.

## Sources

The rules come from the inbox READMEs in products (the format, the status
values, updating in place and adding the requirement in the same change) and
the owner's decision of 2026-12-06, which made the inbox the channel between
sessions and set rules 1, 3, 4, 6 and 7. A second decision of the owner, on
2026-12-06, made every status other than `new` name its destination or its
reason, with a link back from the destination (rule 4 and
[the status line](#the-status-line)), and made an item on a branch that is
not merged visible but not accepted (rule 8). The status values were defined
in each inbox's README until then; they are now defined here, once.
