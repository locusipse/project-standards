# Manifests, namespaces and installation

A plugin repository has one marketplace catalog at its root and one or two
manifests in each plugin. The manifests say what the plugin is called and
which version it is; they declare no skills or agents, which the hosts find by
directory (`skills/`, `agents/`).

## Marketplace catalog

### plugins:marketplace-catalog — the root catalog lists every plugin, named by the repository

`.claude-plugin/marketplace.json` at the repository root lists every plugin in
the repository.

- The marketplace `name` is the repository name. Plugins install as
  `<plugin>@<marketplace>`.
- Each entry's `source` is `./plugins/<plugin>`, and its `name` equals that
  plugin's manifest `name`.

Why: one catalog per repository gives every plugin a stable install name,
and matching names mean the catalog and the plugin cannot drift apart.

Good:

```json
{
  "name": "notebook",
  "owner": { "name": "Example Maintainers" },
  "description": "The notes and tasks plugins for Claude Code and Codex.",
  "plugins": [
    { "name": "notes", "source": "./plugins/notes", "description": "Capture and search project notes." },
    { "name": "tasks", "source": "./plugins/tasks", "description": "Plan and run a project's tasks." }
  ]
}
```

Bad:

```json
{
  "name": "my-plugins",
  "plugins": [
    { "name": "note-taker", "source": "./notes" }
  ]
}
```

*Status:* decided
*Check:* review
*Applies:* plugin

### plugins:marketplace-matches-dirs — every plugin directory has a catalog entry, and every entry a directory

Every directory under `plugins/` has an entry in the catalog, and every entry
has a directory.

Why: a plugin without an entry cannot be installed, and an entry without a
directory fails at install.

Good:

```text
plugins/notes/   plugins/tasks/
marketplace.json: notes, tasks
```

Bad:

```text
plugins/notes/   plugins/tasks/   plugins/drafts/
marketplace.json: notes, tasks, archive
```

*Status:* decided
*Check:* review; lint proposed (`plugins:lint` in [testing](testing.md))
*Applies:* plugin

### plugins:no-codex-marketplace — Codex uses the same catalog; add no Codex descriptor

Codex uses the same catalog: Codex CLI 0.169.0 accepted the repository
marketplace with no separate Codex marketplace descriptor. Do not add one
until a Codex version needs it.

Why: a second catalog would be a second definition of the same list.

Good:

```text
.claude-plugin/marketplace.json
```

Bad:

```text
.claude-plugin/marketplace.json
.codex-plugin/marketplace.json     # same plugins, listed again
```

*Status:* decided
*Check:* review
*Applies:* plugin

## Plugin manifests

`plugins/<plugin>/.claude-plugin/plugin.json` is the Claude Code manifest. A
plugin that supports Codex also has a portable root manifest,
`plugins/<plugin>/plugin.json`, with the same fields and a `$schema`.

### plugins:manifest-fields — a manifest has exactly `name`, `version`, `description`, `author.name`, `repository`, `license`

Use exactly these fields: `name`, `version`, `description`, `author.name`,
`repository`, `license`, and `$schema` in the root manifest.

Why: hosts find skills and agents by directory; any other field is either
ignored or host-specific.

Good:

```json
{
  "name": "notes",
  "version": "0.1.0",
  "description": "Capture and search project notes.",
  "author": { "name": "Example Maintainers" },
  "repository": "https://example.com/notebook",
  "license": "MIT"
}
```

Bad:

```json
{
  "name": "notes",
  "version": "0.1.0",
  "skills": ["./skills/capture", "./skills/search"],
  "keywords": ["notes", "productivity"]
}
```

*Status:* decided
*Check:* review
*Applies:* plugin

### plugins:manifests-in-sync — both manifests carry the same name, version and description, changed together

The Claude and root manifests carry the same `name`, `version` and
`description`, and are changed in the same commit.

Why: the two hosts must install the same plugin under the same identity.

Good:

```json
// .claude-plugin/plugin.json
{ "name": "notes", "version": "0.2.0", "description": "Capture and search project notes.", ... }
// plugin.json
{ "$schema": "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json", "name": "notes", "version": "0.2.0", "description": "Capture and search project notes.", ... }
```

Bad:

```json
// .claude-plugin/plugin.json
{ "name": "notes", "version": "0.2.0", ... }
// plugin.json
{ "name": "notes", "version": "0.1.0", ... }
```

*Status:* decided
*Check:* review; lint proposed (compare the two files with `$schema` removed;
`plugins:lint` in [testing](testing.md))
*Applies:* plugin

### plugins:name-is-namespace — the manifest `name` is the namespace and never changes

`name` is the namespace: it equals the directory under `plugins/`, and skills
and agents are addressed as `<name>:<skill>` and `<name>:<agent>`. Never
rename it, including when the plugin moves within the repository. One
exception (owner, 2026-12-10): a plugin built under an interim name, because
another plugin still held its final name, may take that name once, when the
name is free.

Why: operators, other skills and recorded evidence address the plugin by
its namespace; a rename breaks every one of them.

Good:

```text
plugins/notes/.claude-plugin/plugin.json   "name": "notes"   -> /notes:capture
```

Bad:

```text
plugins/notes/.claude-plugin/plugin.json   "name": "notebook-notes"   -> /notebook-notes:capture
```

*Status:* decided
*Check:* review
*Applies:* plugin

### plugins:claude-only-plugin — a Claude-only plugin has only the Claude manifest and says so

A Claude-only plugin has only the Claude manifest and says "Claude Code
plugin" in its README.

Why: a root manifest would let Codex install a plugin that does not work
there.

Good:

```text
plugins/drafts/.claude-plugin/plugin.json
plugins/drafts/README.md        # "A Claude Code plugin that ..."
```

Bad:

```text
plugins/drafts/.claude-plugin/plugin.json
plugins/drafts/plugin.json      # but no host contract, never run on Codex
```

*Status:* decided
*Check:* review
*Applies:* plugin

### plugins:packaging-is-not-dispatch — the root manifest packages; an eval proves Codex dispatch

The root manifest packages the files; it does not prove that roles dispatch
on Codex. That proof is an eval (see [testing](testing.md)).

Why: Codex installing a plugin says nothing about whether its roles run as
specified.

Good: The README says Codex support is verified by the `cross-host-handoff`
case on Codex CLI 0.169.0.

Bad: The README says the plugin supports Codex because it has a root
`plugin.json`.

*Status:* decided
*Check:* review
*Applies:* plugin

## Versions

### plugins:semver-version — versions are semver strings; evals pin bytes, not versions

Versions are semver strings. An eval pins exact plugin bytes in its case's
`candidate.json` (a sha256 inventory of every file under the plugin root),
not a version. When to bump `version` is open: see
[DECISIONS](../DECISIONS.md).

Why: a version is a label people set; only the bytes say what was tested.

Good:

```json
{ "name": "notes", "version": "1.2.0" }
```

Bad:

```json
{ "name": "notes", "version": "v1.2-beta" }
```

*Status:* decided
*Check:* review
*Applies:* plugin

## Installation targets

The repository Makefile installs from the local checkout, for one host at a
time:

| Target | Runs |
|---|---|
| `make install HOST=claude` / `install-claude` | `claude plugin marketplace add "$REPO_ROOT"` then `claude plugin install <plugin>@<marketplace>` |
| `make uninstall HOST=claude` / `uninstall-claude` | `claude plugin uninstall <plugin>@<marketplace> --keep-data` |
| `make install HOST=codex` / `install-codex` | `codex plugin marketplace add ...` then `codex plugin add <plugin>@<marketplace>` |
| `make uninstall HOST=codex` / `uninstall-codex` | `codex plugin remove <plugin>@<marketplace>` |

Which plugins the targets install is open: see [DECISIONS](../DECISIONS.md).

### plugins:install-targets — install and uninstall need `HOST=`; uninstall keeps data

- The generic `install` and `uninstall` targets require `HOST=codex` or
  `HOST=claude` and exit 2 otherwise. `make` with no target prints `help`.
- Uninstall keeps user data and leaves the marketplace registered.

Why: installing into the wrong host by default is a change to the user's
configuration they did not ask for, and uninstalling must not lose their
data.

Good:

```make
install:
	@case "$(HOST)" in claude) $(MAKE) install-claude ;; codex) $(MAKE) install-codex ;; \
	  *) echo "HOST=claude or HOST=codex" >&2; exit 2 ;; esac
```

Bad:

```make
install: install-claude
uninstall:
	claude plugin uninstall notes@notebook
	claude plugin marketplace remove notebook
```

*Status:* decided
*Check:* review
*Applies:* plugin

### plugins:no-install-to-test — never run install targets to test a change

The install and uninstall targets change the user's host configuration. Do
not run them to test a change; run them only on the owner's authorization
for that scope.

Why: a test must not change the configuration the user works in.

Good: An agent checks a skill change with `make evals-test` and the
development load below, and leaves the installed plugin alone.

Bad: An agent runs `make install HOST=claude` to see whether its change
works.

*Status:* decided
*Check:* review
*Applies:* plugin

### plugins:plugin-dir-for-development — load the working copy with `--plugin-dir` during development

For development, load the working copy without installing:
`claude --plugin-dir ./plugins/<plugin>`. Disable the installed copy of the
same name first; which copy wins is not established.

Why: it runs the change without touching the installed plugin.

Good:

```sh
claude plugin disable notes@notebook
claude --plugin-dir ./plugins/notes
```

Bad:

```sh
make install HOST=claude   # to try one edit
```

*Status:* decided
*Check:* review
*Applies:* plugin

## Licence and README

### plugins:root-license-readme — the repository root has `LICENSE` and `README.md`

The repository root has `LICENSE` (MIT) and `README.md`. Whether each plugin
also needs its own `LICENSE` is open: see [DECISIONS](../DECISIONS.md).

Why: the licence and the install instructions are what a user looks for
first.

Good:

```text
LICENSE
README.md
plugins/notes/
```

Bad:

```text
plugins/notes/LICENSE
plugins/notes/README.md     # nothing at the root
```

*Status:* decided
*Check:* review
*Applies:* plugin

### plugins:plugin-readme — a plugin not described in the repository docs has its own README

A plugin whose workings are not described in the repository docs has its
own `README.md` with what it needs, how to install it, its skills and its
agents.

Why: every plugin is described somewhere a user can find it.

Good:

```markdown
# drafts

A Claude Code plugin that keeps drafts beside a project.

## Install
## Skills
## Agents
```

Bad: `plugins/drafts/` has no README and `docs/architecture.md` does not
mention it.

*Status:* decided
*Check:* review
*Applies:* plugin
