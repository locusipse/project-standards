# Manifests, namespaces and installation

A plugin repository has one marketplace catalog at its root and one or two
manifests in each plugin. The manifests say what the plugin is called and
which version it is; they declare no skills or agents, which the hosts find by
directory (`skills/`, `agents/`).

## Marketplace catalog

`.claude-plugin/marketplace.json` at the repository root lists every plugin in
the repository. The example is planar's catalog at tag `planar-plugin-v0.1.0`,
when it held the spec plugin and the conductor; planar now lists one plugin,
`planar` (`./plugins/planar`), the work ledger's skills:

```json
{
  "name": "planar",
  "owner": { "name": "rdrsss" },
  "description": "The Planar plugin for Claude Code.",
  "plugins": [
    {
      "name": "planar",
      "source": "./plugins/planar",
      "description": "Spec-driven development for long-running agent work: skills, agents and Markdown specs, with no engine."
    },
    { "name": "conductor", "source": "./plugins/conductor", "description": "..." }
  ]
}
```

- The marketplace `name` is the repository name. Plugins install as
  `<plugin>@<marketplace>` (`planar@planar`; at that tag also
  `conductor@planar`).
- Each entry's `source` is `./plugins/<plugin>`, and its `name` equals that
  plugin's manifest `name`.
- Every directory under `plugins/` has an entry, and every entry has a
  directory. *Check:* review; lint **proposed**.
- Codex uses the same catalog: Codex CLI 0.169.0 accepted the repository
  marketplace with no separate Codex marketplace descriptor. Do not add one
  until a Codex version needs it.

## Plugin manifests

`plugins/<plugin>/.claude-plugin/plugin.json` is the Claude Code manifest:

```json
{
  "name": "planar",
  "version": "0.1.0",
  "description": "Spec-driven development for long-running agent work: skills, agents and Markdown specs, with no engine.",
  "author": { "name": "rdrsss" },
  "repository": "https://github.com/rdrsss/planar",
  "license": "MIT"
}
```

A plugin that supports Codex also has a portable root manifest,
`plugins/<plugin>/plugin.json`, with the same fields and a schema:

```json
{ "$schema": "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json", "name": "planar", ... }
```

- Use exactly these fields: `name`, `version`, `description`, `author.name`,
  `repository`, `license` (and `$schema` in the root manifest).
- The two manifests carry the same `name`, `version` and `description` and are
  changed in the same commit. *Check:* review; lint **proposed** (compare the
  two files with `$schema` removed).
- `name` is the namespace: it equals the directory under `plugins/`, and skills
  and agents are addressed as `<name>:<skill>` and `<name>:<agent>`. Never
  rename it; planar kept the `planar` namespace through its move into
  `plugins/planar/`. One exception (owner, 2026-12-10): a plugin built under
  an interim name, because another plugin still held its final name, may
  take that name once, when the name is free. planar's `ledger` plugin did
  so: it became `planar` when the spec plugin left planar's default branch.
- A Claude-only plugin has only the Claude manifest and says "Claude Code
  plugin" in its README (conductor).
- The root manifest packages the files; it does not prove that roles dispatch
  on Codex. That proof is an eval (see [testing](testing.md)).

## Versions

- Versions are semver strings. At `3beb9a9` both plugins were `0.1.0` and had
  not changed since the manifests were added, through 182 commits
  (**observed**).
- An eval pins exact plugin bytes in its case's `candidate.json` (a sha256
  inventory of every file under the plugin root), not a version. When to bump
  `version` is open: see [DECISIONS](../DECISIONS.md).

## Installation targets

The repository Makefile installs from the local checkout, for one host at a
time:

| Target | Runs |
|---|---|
| `make install HOST=claude` / `install-claude` | `claude plugin marketplace add "$PLANAR_REPO_ROOT"` then `claude plugin install planar@planar` |
| `make uninstall HOST=claude` / `uninstall-claude` | `claude plugin uninstall planar@planar --keep-data` |
| `make install HOST=codex` / `install-codex` | `codex plugin marketplace add ...` then `codex plugin add planar@planar` |
| `make uninstall HOST=codex` / `uninstall-codex` | `codex plugin remove planar@planar` |

- The generic `install` and `uninstall` targets require `HOST=codex` or
  `HOST=claude` and exit 2 otherwise. `make` with no target prints `help`.
- Uninstall keeps user data and leaves the marketplace registered.
- These targets change the user's host configuration. Do not run them to test
  a change; run them only on the owner's authorization for that scope.
- For development, load the working copy without installing:
  `claude --plugin-dir ./plugins/<plugin>`. Disable the installed copy of the
  same name first; which copy wins is not sourced.
- At tag `planar-plugin-v0.1.0` the Makefile installed only `planar`; the
  conductor was installed through the host (`/plugin install
  conductor@planar`) (**observed**; see [DECISIONS](../DECISIONS.md)).

## Licence and README

- The repository root has `LICENSE` (MIT) and `README.md`.
- At `3beb9a9`, `planar` also had `plugins/planar/LICENSE`; `conductor` had
  none (**observed**; see [DECISIONS](../DECISIONS.md)).
- A plugin whose workings are not described in the repository docs has its
  own `README.md` with what it needs, how to install it, its skills and its
  agents (the conductor at `conductor-v0.1.1`). Planar's spec plugin had
  them in `docs/architecture.md`.
