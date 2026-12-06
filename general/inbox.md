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
product, at `products/<product>/inbox/`:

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
   the status. Then come who raised it, what is needed, and why. The format
   and the status values are defined in each inbox's `README.md`.
3. **Any session may add an item**: a session in a component repository, a
   cloud or phone session, or the owner. The `From:` line says which.
4. **A session starting work on a product reads that product's inbox first**
   and deals with every item whose status is `new`: it accepts it into the
   PRD, moves it to `open-questions.md`, parks it, or declines it with a
   reason. It updates the status line in place and never deletes an item. An
   accepted item's requirement is added to the PRD in the same change.
5. **An item is a request, not a requirement**, until the owning product's PRD
   takes it on. Nothing is built to an inbox item.
6. **An item keeps the status its author gave each idea.** What the author
   marked proposed stays proposed when the item is carried into a PRD or an
   open question.
7. **Items go in by a branch and a draft pull request**, like any other change
   ([git](git.md)). The owner merges.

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
sessions and set rules 1, 3, 4, 6 and 7.
