# Changelog

What changed in each release of the catalog, newest first, by rule ID
([`std:versions`](general/standards.md#the-index-versions-and-profiles)).

## Unreleased

## 0.1.0

The first versioned release: the catalog as it stood, plus the index.

- Added the generated index, `index/rules.json`, with `make index`,
  `make check` and `make test`.
- Added the optional *Applies:*, *Since:* and *Changed:* lines to the rule
  entry.
- Added, proposed: `std:areas`, `std:applies-line`, `std:rule-index`,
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
- Added the Swift guide: 16 `swift:` rules, all proposed.
- Added to the TypeScript guide: 16 `typescript:` rules, all proposed.
- Added *Detect:* lines to 46 Python, shell, Lua and Go rules, and
  *Applies:* lines to the command-line, workflow, plugin and shape-specific
  rules. No decided rule asks anything new.
