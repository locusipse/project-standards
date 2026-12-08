# SQL migrations

Keep each product-owned database schema in a repository-level `migrations/`
directory. Give each change one version, description and SQLx-compatible
script pair, for example `0001_work_ledger.up.sql` and
`0001_work_ledger.down.sql`. Apply versions in order and revert in reverse
order. Keep shipped scripts immutable. To change a shipped schema, add the
next pair.

The migrator verifies the applied versions and the SHA-384 digest of each
applied up script before changing the schema. Commit the schema change and
its history row in the same transaction. Use the SQLx metadata format for
interoperation with its CLI. Components that independently own schemas in
one database can use separate history tables, as centurion-engine does.

## Distribution and verification

- A standalone executable embeds both directions of its migration catalog.
  Build it from the tracked SQL, including additions and removals. An
  installed binary must migrate a database outside the source checkout.
- Run SQLFluff on every migration with the project's database dialect.
  Register the lint command and the migration tests in the repository guide.
- Test fresh initialization, upgrade of populated data from the previous
  schema, revert and reapply, and rejection of a modified applied migration.
  Check retained data and history as well as the schema version. Exercise
  destructive reversals on disposable databases.
- When a product claims SQLx CLI compatibility, alternate between its own
  migrator and the real SQLx CLI on the same test database.

## Sources

The owner adopted paired migrations, binary embedding and SQLFluff on
December 8, 2026. The engine supplies the existing examples of paired
scripts, build-time embedding and independently owned history.
[Engine migrations](https://github.com/locusipse/centurion-engine/tree/master/migrations)
· [Embedding generator](https://github.com/locusipse/centurion-engine/blob/master/cmake/embed-migrations.cmake)
· [Schema ownership decision](https://github.com/locusipse/centurion-engine/blob/master/docs/adr/0005-engine-schema-ownership-and-sqlite-layer.md)
