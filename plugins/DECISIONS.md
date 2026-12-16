# Open decisions for agent plugins

Questions about the agent plugin rules that are not settled. Each one is a
choice the rules in this guide leave open.

1. **Agent model binding:** front matter `model:` or per-host profiles with no front-matter model? Or profiles for Codex-capable plugins, front matter for Claude-only ones?
2. **Agents with no `tools`:** allow the inherit-all form, or require `tools`/`disallowedTools` on every agent?
3. **Codex support for a new plugin:** required by default (root `plugin.json`, host selection paragraph, `hosts.md`), or Claude-only until needed?
4. **Version bumps:** evals pin bytes by `candidate.json`, not by version. Bump on every release or merge to the default branch, on interface change only, or leave versions frozen and rely on content hashes?
5. **Marketplace descriptions:** must each `plugins[]` description equal the plugin's `plugin.json` description? And should the catalog description name every plugin and host?
6. **Licence per plugin:** require `plugins/<plugin>/LICENSE`, or rely on the repository root?
7. **Install targets:** should the Makefile install every plugin in the catalog (`PLUGIN=`), or only the main one?
8. **Where the specs live:** outside the repository in a local spec directory, replicated into the repository's `docs/`, or committed in the plugin repository? This decides whether provenance IDs can be resolved from a clone, which [`docs:resolvable-references`](../general/documentation.md#docsresolvable-references--comments-user-visible-strings-test-names-and-docs-cite-only-what-their-reader-can-open) requires of every citation.
9. **Provenance line wording:** one form for every file (`Implements ...`), or keep `Provenance: this file implements ...` for agents? Is a `LAY-` entry required in every line?
10. **Reference citation form:** always `${CLAUDE_PLUGIN_ROOT}/references/x.md`, or the full form once then `references/x.md`?
11. **Plugin lint:** adopt the proposed model-free lint (`plugins:lint` in [testing](docs/testing.md))? As a separate `make lint` or inside `make evals-test`? Shell, or Python under `evals/`?
12. *Settled: every skill has eval cases ([plugins:eval-per-skill](docs/testing.md#pluginseval-per-skill--every-skill-has-eval-cases)).*
13. **Eval test registration:** keep listing test directories one by one in the Makefile, or discover every `cases/*/test_*.py` and fail on an unlisted directory?
14. **Size limits:** set a line limit for skills and references, or leave it to review?
15. **Skill names:** one word only, or allow hyphenated names?
