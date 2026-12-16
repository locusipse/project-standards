# Changelog

What changed in each release of the catalog, newest first, by rule ID
([`std:versions`](general/standards.md#the-index-versions-and-profiles)).

## Unreleased

- Added and decided `docs:resolvable-references`: comments, user-visible
  strings, test names and documents cite a decision, section, requirement,
  task or change only where their reader can open it.
- Changed `python:docstring-cites-spec` and `lua:cite-specs` to cite by a
  path or link the reader can open, and `plugins:provenance-lines` to cite
  IDs only where the spec project is readable, under
  `docs:resolvable-references`.
- Settled the plugin guide's [open decision](plugins/DECISIONS.md) on where
  the specs live: wherever the project keeps them. `plugins:provenance-lines`
  now says in words what a file implements when its reader cannot open the
  spec, and its examples show both forms.
- Changed the proposed `std:profile-recorded` to allow centralized profiles.
  The selector input format stays the same.

## 0.1.0

The first versioned release: the catalog as it stood, plus the index.

- Added the generated index, `index/rules.json`, with `make index`,
  `make check` and `make test`.
- Added the optional *Subject:*, *Applies:*, *Since:* and *Changed:* lines to the rule
  entry.
- Added and decided `std:areas`, `std:applies-line` and `std:rule-index`.
- Added TOML component profiles, status selection and release comparisons.
- Added, proposed:
  `std:versions`, `std:since-line`, `std:profile-recorded`.
- Added the `web-app` shape, names for every shape, and the `vertical-slice`
  and `production` scopes.
- Added, proposed: `shapes:service-health`, `shapes:service-api-schema`,
  `shapes:service-stateless-process`, `shapes:service-idempotent-writes`,
  `shapes:service-tenant-explicit`, `shapes:app-views-render-state`,
  `shapes:app-one-state-owner`, `shapes:app-data-behind-store`,
  `shapes:app-permission-at-use`, `shapes:app-flow-tests`,
  `shapes:app-scripted-release`, `shapes:web-app-one-api-client`,
  `shapes:web-app-no-secrets`, `shapes:web-app-url-is-state`,
  `shapes:web-app-accessible`, `shapes:slice-one-command`,
  `shapes:slice-same-boundaries`, `shapes:production-recoverable`,
  `shapes:production-upgrade-path`.
- Added, proposed in swift: `swift:core-package`,
  `swift:doc-comments`,
  `swift:entitlements-minimal`,
  `swift:format`,
  `swift:gate`,
  `swift:gitignore`,
  `swift:layout`,
  `swift:logger`,
  `swift:no-force`,
  `swift:observable-models`,
  `swift:pinned-packages`,
  `swift:scripted-release`,
  `swift:strict-concurrency`,
  `swift:swift-testing`,
  `swift:typed-errors`,
  `swift:ui-flow-tests`.
- Added, proposed in typescript: `typescript:config-module`,
  `typescript:doc-comments`,
  `typescript:flow-tests`,
  `typescript:format-lint`,
  `typescript:gate`,
  `typescript:generated-api-types`,
  `typescript:layout`,
  `typescript:named-exports`,
  `typescript:no-any`,
  `typescript:no-floating-promises`,
  `typescript:parse-at-boundary`,
  `typescript:pinned-toolchain`,
  `typescript:platform-first`,
  `typescript:strict`,
  `typescript:tests-beside`,
  `typescript:throw-errors`.
- Added *Detect:* lines to 46 Python, shell, Lua and Go rules, and
  *Applies:* lines to the command-line, workflow, plugin and shape-specific
  rules. No decided rule asks anything new.
