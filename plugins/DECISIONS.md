# Open decisions for agent plugins

Questions for the owner where planar's practice is inconsistent, or where a
new plugin repository (for example the agent harness's loop-authoring skills) would
need a choice planar does not settle. Evidence is at planar `3beb9a9`, from
its spec plugin `planar` and its `conductor`, which have since left planar's
default branch (last versions at tags
[`planar-plugin-v0.1.0`](https://github.com/locusipse/planar/tree/planar-plugin-v0.1.0) and
[`conductor-v0.1.1`](https://github.com/locusipse/planar/tree/conductor-v0.1.1)).

1. **Agent model binding:** front matter `model:` (conductor: `opus`, `sonnet`) or per-host profiles with no front-matter model (planar)? Or profiles for Codex-capable plugins, front matter for Claude-only ones?
2. **Agents with no `tools`:** allow the planar orchestrator's inherit-all form, or require `tools`/`disallowedTools` on every agent?
3. **Codex support for a new plugin:** required by default (root `plugin.json`, host selection paragraph, `hosts.md`), or Claude-only until needed (conductor)?
4. **Version bumps:** both plugins are `0.1.0` after 182 commits, and evals pin bytes by `candidate.json`. Bump on every release or merge to main, on interface change only, or leave versions frozen and rely on content hashes?
5. **Manifest owner and repository:** manifests and README say `rdrsss` / `github.com/rdrsss/planar`; the remote is `locusipse/planar`. Change `author`, `owner` and `repository` to locusipse, or keep the personal author?
6. **Marketplace descriptions:** must each `plugins[]` description equal the plugin's `plugin.json` description (planar does; conductor does not)? And should the catalog description name every plugin and host (now "The Planar plugin for Claude Code.")?
7. **Licence per plugin:** require `plugins/<plugin>/LICENSE` (planar has one; conductor has none), or rely on the repository root?
8. **Install targets:** should the Makefile install every plugin in the catalog (`PLUGIN=`), or only the main one as now (planar only)?
9. **Where the specs live:** outside the repository under `~/.planar/projects/<project>/` (planar's default, replication off), replicated into `docs/planar/<project>/`, or committed in the plugin repository? This decides whether provenance IDs can be resolved from a clone.
10. **Provenance line wording:** one form for every file (`Implements ...`), or keep `Provenance: this file implements ...` for agents? Is a `LAY-` entry required in every line (missing in `skills/gap`)?
11. **Reference citation form:** always `${CLAUDE_PLUGIN_ROOT}/references/x.md` (planar), or full form once then `references/x.md` (conductor)?
12. **Plugin lint:** adopt the proposed model-free lint (names, descriptions, manifests in sync, marketplace entries, provenance lines, resolvable paths, no home paths)? As a separate `make lint` or inside `make evals-test`? Shell, or Python under `evals/`?
13. **Minimum tests for a plugin:** may a plugin ship with no eval cases (conductor), or must each plugin have at least an install-and-invoke smoke case before release?
14. **Eval test registration:** keep listing test directories one by one in the Makefile (leaves `clean-retained-a-continuation` unrun), or discover every `cases/*/test_*.py` and fail on an unlisted directory?
15. **Size limits:** set a line limit for skills (now up to 499) and references (up to 1584), or leave it to review?
16. **Skill names:** one word only (all 12 today), or allow hyphenated names?
17. **The agent harness's skills:** in the harness's own repository as `plugins/<plugin>/` with its own marketplace, or a repository of their own (not settled in the product repository)? Same marketplace name scheme (`<plugin>@<repo>`)?
