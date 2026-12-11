# SQL migrations

How a product-owned database schema is versioned, applied, distributed and
tested.

## Migrations

### sql:migration-pairs — Each schema change is one versioned up and down pair in `migrations/`

Keep each product-owned database schema in a repository-level `migrations/`
directory. Give each change one version, description and SQLx-compatible
script pair. Apply versions in order and revert in reverse order.

Why: one numbered pair per change gives every database a known version and
a way back.

Good:

```text
migrations/
  0001_work_ledger.up.sql
  0001_work_ledger.down.sql
  0002_add_item_status.up.sql
  0002_add_item_status.down.sql
```

Bad:

```text
src/db/schema.sql          # edited in place
src/db/upgrade_v2.sql      # no version order, no down script
```

*Status:* decided
*Check:* review.

### sql:immutable-migrations — A shipped migration is never edited

Keep shipped scripts immutable. To change a shipped schema, add the next
pair.

Why: a database that already applied a script never sees an edit to it, so
the schemas diverge.

Good:

```sql
-- 0003_widen_title.up.sql (new pair)
ALTER TABLE item ADD COLUMN title_long TEXT;
```

Bad:

```sql
-- 0001_work_ledger.up.sql, edited after release
CREATE TABLE item (id INTEGER PRIMARY KEY, title TEXT, status TEXT);
```

*Status:* decided
*Check:* review.

### sql:verify-applied — The migrator verifies applied versions and digests before changing the schema

The migrator verifies the applied versions and the SHA-384 digest of each
applied up script before changing the schema. Use the SQLx metadata format
for interoperation with its CLI.

Why: a modified or missing applied script means the database and the
catalog disagree; migrating on top of that corrupts it further.

Good:

```python
for row in applied:
    script = catalog[row.version]
    if sha384(script.up) != row.checksum:
        raise MigrationModified(row.version)
apply_pending()
```

Bad:

```python
apply_pending()   # never compares applied versions or checksums
```

*Status:* decided
*Check:* review.

### sql:atomic-history — Commit a schema change and its history row in one transaction

Commit the schema change and its history row in the same transaction.
Components that independently own schemas in one database can use separate
history tables.

Why: a crash between the two leaves a schema whose recorded version is
wrong.

Good:

```sql
BEGIN;
ALTER TABLE item ADD COLUMN status TEXT;
INSERT INTO _sqlx_migrations (version, description, checksum, success)
VALUES (2, 'add item status', X'…', TRUE);
COMMIT;
```

Bad:

```sql
ALTER TABLE item ADD COLUMN status TEXT;
-- history row written later, outside the transaction
INSERT INTO _sqlx_migrations (version, description) VALUES (2, 'add item status');
```

*Status:* decided
*Check:* review.

## Distribution and verification

### sql:embed-migrations — A standalone executable embeds its migration catalog

A standalone executable embeds both directions of its migration catalog.
Build it from the tracked SQL, including additions and removals. An
installed binary must migrate a database outside the source checkout.

Why: a binary that reads migrations from the source tree fails once
installed.

Good:

```zig
const migrations = @import("migrations_generated.zig").all; // up and down, built from migrations/
```

Bad:

```zig
const dir = try std.fs.cwd().openDir("migrations", .{}); // needs the checkout
```

*Status:* decided
*Check:* review.

### sql:sqlfluff — Lint every migration with SQLFluff in the project's dialect

Run SQLFluff on every migration with the project's database dialect.
Register the lint command and the migration tests in the repository guide.

Why: a lint in the right dialect catches syntax the database would reject
only at migration time.

Good:

```sh
sqlfluff lint --dialect sqlite migrations/
```

Bad:

```sh
sqlfluff lint --dialect ansi migrations/0003_widen_title.up.sql   # wrong dialect, one file
```

*Status:* decided
*Check:* review.

### sql:migration-tests — Test fresh, upgrade, revert and reapply, and a modified migration

Test fresh initialization, upgrade of populated data from the previous
schema, revert and reapply, and rejection of a modified applied migration.
Check retained data and history as well as the schema version. Exercise
destructive reversals on disposable databases.

Why: a migration that works on an empty database can still lose the data of
a populated one.

Good:

```python
def test_upgrade_keeps_items(tmp_path):
    db = seed_v1(tmp_path / "t.db", items=3)
    migrate(db, to=2)
    assert count(db, "item") == 3
    assert versions(db) == [1, 2]
```

Bad:

```python
def test_migrate():
    db = fresh(":memory:")
    migrate(db)
    assert version(db) == 2
```

*Status:* decided
*Check:* review.

### sql:sqlx-cli-compat — Test a claim of SQLx CLI compatibility against the real CLI

When a product claims SQLx CLI compatibility, alternate between its own
migrator and the real SQLx CLI on the same test database.

Why: only the real CLI shows that both read and write the same history.

Good:

```sh
tool migrate --to 1 test.db
sqlx migrate run --database-url sqlite://test.db
tool migrate --revert 1 test.db
```

Bad:

```sh
tool migrate test.db    # compatibility claimed, never run against sqlx
```

*Status:* decided
*Check:* review.
