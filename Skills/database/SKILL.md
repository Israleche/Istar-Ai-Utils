---
name: database
description: "Database design and migrations for application data: schema modeling, indexes, migrations, connection pooling, and row-level security for PostgreSQL, plus embedded SQLite for local-first apps. Use when modeling tables/relations, writing or reviewing a migration, choosing between Postgres and SQLite, or fixing schema-level data problems. Not for runtime query-speed tuning (use performance) nor penetration testing (use security)."
---

# Database

Design the data layer before writing queries against it: pick the engine deliberately, model integrity into the schema, and ship migrations that can be undone. `performance` tunes a running system; this skill decides what to build and how to change it safely. Repo-wide conventions live in `AGENTS.md`; sibling guidance is in `Skills/performance/SKILL.md` and `Skills/security/SKILL.md`.

## 1. Inspect first

Before proposing anything, read what exists: current schema DDL, migration history (in order), ORM models, and seed/fixtures. Note the live engine and version (§10). Never propose a schema from imagination when the repo already encodes decisions — extend them or say explicitly why they must change.

## 2. Postgres vs SQLite

| Criterion | PostgreSQL | SQLite |
|---|---|---|
| Deployment | Server; separate process/host | Embedded library; one file |
| Writers | Concurrent multi-writer, MVCC | One writer at a time (WAL lets readers proceed) |
| Locking | Row-level; strong under load | Database-level write lock |
| Security | Roles, RLS policies, column grants | None built in — enforce in app code |
| Typing / constraints | Rich static types, enums, domains, deferrable constraints | Dynamic affinity; `STRICT` tables (3.37+) for real enforcement; FK/CHECK/UNIQUE supported |
| Migration DDL | Transactional DDL; full `ALTER TABLE` | Limited `ALTER` (rename, add/drop column); table rebuild for the rest |
| Features | JSONB, arrays, extensions, full-text, GIS, declarative partitioning | JSON1, FTS5, virtual tables, generated columns; no procedural types |
| Ops | Backup, replication, PITR, pooling (PgBouncer), auth, monitoring | Trivial backup (copy / `VACUUM INTO`), zero config |
| Fits | Multi-user services, shared state, integrity-critical data | Local-first/desktop/CLI apps, tests, edge, single-user tools |

Rules of thumb: choose SQLite when the app ships to one machine/user and the file moves with the app; choose Postgres as soon as two processes write concurrently, authorization must live in the data layer, or data must outlive one machine. "We might need multiple writers later" is a migration cost, not a reason to start on a server you cannot operate — but state the exit path if you pick SQLite.

## 3. Schema rules

- **Types carry meaning**: `timestamptz` not `timestamp`, `numeric` for money (never float), `uuid`/`bigint` identity chosen once and used consistently, `text` over `varchar(n)` unless a limit is a real domain rule. Prefer time-ordered keys (`bigint` identity, `uuidv7()` on PG 18+): random UUIDv4 scatters B-tree inserts.
- **Constraints are integrity, not documentation**: `NOT NULL`, `UNIQUE`, `CHECK`, and FKs enforce invariants even when app code is bypassed. Add them in the schema, not only in validators.
- **FK `ON DELETE` is deliberate**: `CASCADE` only for true ownership (children meaningless without parent), `RESTRICT`/`NO ACTION` for referenced data, `SET NULL` only when the column is nullable by meaning. Write the reason in a comment or the migration message.
- **Normalize to 3NF by default**; denormalize only with a measured reason and a maintenance plan (trigger, generated column, or rebuild job).
- **JSON is a column, not a schema**: use `jsonb` by default (indexable with GIN, deduplicated keys, faster to process); `json` only when the exact input text must round-trip. Do not store data you filter, join or constrain on inside JSON.
- **Derived values**: generated columns for cheap deterministic expressions (stored vs virtual; virtual is the default on PG 18+); triggers or views for side effects or cross-row logic.
- **Partition only for size**: declarative `PARTITION BY RANGE`/`LIST` (usually time-based retention) or `HASH` when one table outgrows maintenance. Unique/PK constraints must include the partition key; too many partitions hurt planning.
- **SQLite tables**: declare `STRICT` (allowed types `INT`, `INTEGER`, `REAL`, `TEXT`, `BLOB`, `ANY`) so bad types fail at write time instead of being silently coerced.
- Naming: `snake_case`, and match the existing convention (plural vs singular table names) instead of inventing a second one. Postgres folds unquoted identifiers to lower case.

## 4. Indexes

Indexes follow access paths, not habit. Index the columns used in `WHERE`/`JOIN`/`ORDER BY` by real queries, plus FK columns that are joined or filtered; a unique constraint already implies an index.

| Index | Serves | Watch |
|---|---|---|
| btree (default) | `=`, `<`, `>`, `BETWEEN`, `IN`, `ORDER BY` | column order matters for composites |
| gin | jsonb/array containment, full-text, trigram | slow writes; `jsonb_path_ops` is smaller for `@>` |
| brin | huge append-only tables (time-series) | tiny, but only useful when values correlate with physical order |
| gist | geometry, ranges, nearest-neighbor | needs the right operator class |
| hash | equality only | rarely beats btree |

- **Composite order**: equality columns first, then range/sort. An index on `(a, b)` serves filters on `a` (leftmost prefix), not on `b` alone.
- **Covering indexes**: `INCLUDE (cols)` enables index-only scans; confirm with `EXPLAIN` and keep the visibility map current (`VACUUM`).
- **Partial indexes** for skewed hot subsets (`WHERE status = 'pending'`) are smaller and faster than indexing everything.
- **When an index hurts**: every index is write amplification and bloat; redundant prefixes, low-selectivity or unused indexes (`pg_stat_user_indexes.idx_scan`), and indexes on tiny tables cost more than they save.
- **Confirm, don't assume**: `EXPLAIN (ANALYZE, BUFFERS)` before and after on production-shaped data (SQLite: `EXPLAIN QUERY PLAN`). Add an index for a measured access path, then measure again.
- **Build online**: `CREATE INDEX CONCURRENTLY` in production. It cannot run inside a transaction block, and a failure leaves an INVALID index behind (drop and retry, or `REINDEX INDEX CONCURRENTLY`). On partitioned tables, build each partition concurrently and attach afterwards.

## 5. Migration safety

Follow **expand → migrate → contract**:

1. **Expand** (backward-compatible): add new columns/tables/indexes (`CONCURRENTLY`), keep old ones working with existing code.
2. **Migrate** (backfill + switch reads/writes): backfill in batches, dual-write or read-from-both during transition, verify counts.
3. **Contract** (only in a later release): drop/rename old structures once no running code references them.

- **Lock discipline**: `SET lock_timeout = '5s'; SET statement_timeout = '60s';` in the migration session and retry instead of waiting. A queued `ALTER TABLE` blocks every query behind it, and a long transaction makes the queue grow.
- **Constraints without a full-table lock**: add `CHECK`/FK with `NOT VALID`, backfill, then `VALIDATE CONSTRAINT` (weaker lock, no read/write blocking). Add `NOT NULL` only after the backfill; a validated `CHECK (col IS NOT NULL)` lets `SET NOT NULL` skip the scan. Most type changes rewrite and lock the table.
- **Batch backfills**: keyset batches in separate transactions (never one `UPDATE` over millions of rows), throttled, with count checks; watch bloat and replication lag.
- **Reversible or explicit**: every step reversible, or marked irreversible with a rollback plan and a snapshot (`pg_dump`, file copy for SQLite) taken before destructive changes. Destructive changes (`DROP`, narrowing, `SET NOT NULL` on unbackfilled data) never share a step with the code that depends on them.
- **Test realistically**: on production-shaped data, from the previous deployed schema, on the live version. One logical change per migration. A migration that only ran on an empty dev DB is untested.
- **Review autogenerated diffs**: ORM autogenerators invent destructive changes. Never edit a migration that has already been applied.
- **SQLite rebuild**: create new table, copy, swap, re-create indexes/FKs, with `PRAGMA foreign_keys=OFF` during the swap and `foreign_key_check` after.

| Tool | Model | Key habit |
|---|---|---|
| Alembic | Python revision chain | autogenerate, then review; configure `compare_type`; test `upgrade` from the last release |
| Atlas | Declarative HCL/SQL diff | `atlas migrate lint` to catch destructive changes before CI |
| Flyway | Versioned SQL (`V__desc.sql`) | checksums: applied files are immutable; use `repair` only for metadata |
| sqflite | Dart `version` + `onCreate`/`onUpgrade` | one `if (oldVersion < N)` block per release; callbacks already run in a transaction; test every upgrade path |

## 6. Pooling and connections

- A server process holds a bounded pool (start near `max(10, 2 × cores + 1)` per instance, then size by measured latency/throughput). Total across instances stays under the server `max_connections`; beyond a few hundred clients put PgBouncer in front.
- **PgBouncer modes**: `session` keeps a server connection per client (full feature set, little benefit); `transaction` (default choice) assigns one per transaction and breaks session state (`SET`, advisory locks, `LISTEN/NOTIFY`, temp tables, `WITH HOLD` cursors) while supporting prepared statements since 1.21; `statement` only fits single-statement transactions.
- Always set connect, statement and idle-in-transaction timeouts; a leaked connection or unbounded query must fail, not hang forever.
- **SQLite pragmas per connection**: `PRAGMA journal_mode=WAL` (persistent), `busy_timeout=5000`, `foreign_keys=ON` (off by default), `synchronous=NORMAL`; start write transactions with `BEGIN IMMEDIATE` so a deferred transaction cannot fail to upgrade mid-way.

## 7. Isolation and locking

- **READ COMMITTED** (Postgres default): each statement sees a fresh snapshot, so read-modify-write races lose updates; use one atomic `UPDATE ... WHERE` or `SELECT ... FOR UPDATE`.
- **REPEATABLE READ**: one snapshot per transaction; concurrent writes raise serialization failures (SQLSTATE `40001`) → retry.
- **SERIALIZABLE** (SSI): for cross-row invariants; always retry `40001`.
- Keep transactions short: do network calls outside them. Idle-in-transaction holds locks, blocks DDL, and delays vacuum.
- Postgres DDL is transactional: wrap a migration in one transaction with `lock_timeout`. SQLite has a single writer; serialize writes and use `BEGIN IMMEDIATE`.
- Avoid deadlocks with a consistent lock order across code paths; read the deadlock detail in the logs instead of guessing.

## 8. Security note

RLS is a second line of defense, not the authorization layer: enable it and write policies, but enforce ownership/tenancy checks server-side in queries too.

- `USING` filters visible rows; `WITH CHECK` constrains written rows (UPDATE needs both). Enabled with no policy = default deny. Table owners and `BYPASSRLS` roles bypass policies unless `ALTER TABLE ... FORCE ROW LEVEL SECURITY`.
- **Test policies** as a non-owner role (`SET ROLE`, or JWT claims on Supabase): assert both the rows that must be visible and the rows that must not. A policy nobody tested is a guess.
- Index the columns used in policy predicates, and wrap volatile calls (`(select auth.uid())`) so they evaluate once per query, not per row. `SECURITY DEFINER` helpers: `search_path = ''`, revoke `EXECUTE` from public roles.
- Never rely on client-side filtering, never expose the DB port, never run the app as superuser/owner. Secrets come from the environment, not committed seeds. Penetration testing and threat modeling belong to `security`.

## 9. Backup and recovery

Logical `pg_dump` for portability, a base backup plus WAL archiving for PITR (pgBackRest, or `pg_basebackup` + `archive_mode`), and a restore you actually tested: an untested backup is not a backup. SQLite: `VACUUM INTO` or `.backup` snapshots (Litestream for continuous). Snapshot before any destructive migration.

## 10. Verify against the live server

- Postgres: `SHOW server_version;`, `\d <table>`, `\dx` (extensions actually installed) before using a feature, `pg_dump --schema-only` for the real DDL.
- SQLite: `PRAGMA user_version;`, `PRAGMA integrity_check;`, `.schema`.
- Do not assume a feature exists because a blog used it: as of 2026 the supported majors are 18 and 19 (virtual generated columns and `uuidv7()` arrived in 18, `REPACK CONCURRENTLY` in 19).
- Validate the migration on a copy and run the real queries (writes included) against it. Report the version you verified on.

## Gotchas

- Adding `NOT NULL` without a backfill/default: fails on existing rows, or succeeds with junk defaults.
- Renaming a column/table in one step: old code breaks instantly. Expand → migrate → contract.
- `float`/`double` for money, `timestamp` without zone for instants: silent corruption surfacing as accounting and DST bugs.
- Assuming FKs exist because the ORM declares relationships: in SQLite they are per-connection; in Postgres check the DDL.
- `ON DELETE CASCADE` copied from a tutorial: deletes audit/history rows nobody meant to lose.
- `CREATE INDEX CONCURRENTLY` inside a transaction block, or an invalid index left by a failed build still costing writes.
- RLS enabled but the app connects as the table owner: policies silently never apply.
- Transaction-mode pooling with session state (advisory locks, `SET`, temp tables): state leaks or vanishes.
- One giant `UPDATE` backfill: table bloat, long locks, replication lag.
- Reaching for Postgres-only features (RLS, JSONB operators, extensions) "portably" — if portability is required, use the common subset or say so explicitly.
