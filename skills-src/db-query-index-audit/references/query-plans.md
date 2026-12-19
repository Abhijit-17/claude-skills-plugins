# Query plans before and after (non-production copy only)

Written in ASD-STE100. Rules 1 and 2 of SKILL.md apply: never production, and some plan commands run the statement.

## Oracle

- Estimated plan (does not run the statement):
  ```sql
  EXPLAIN PLAN FOR <statement>;
  SELECT * FROM TABLE(DBMS_XPLAN.DISPLAY(NULL, NULL, 'TYPICAL'));
  ```
- Actual plan of a SELECT (runs it): add the hint `/*+ GATHER_PLAN_STATISTICS */`, run the query, then
  `SELECT * FROM TABLE(DBMS_XPLAN.DISPLAY_CURSOR(NULL, NULL, 'ALLSTATS LAST'));`
- Test an index without a change for other sessions: `CREATE INDEX <name> ON <table>(<columns>) INVISIBLE;` then `ALTER SESSION SET OPTIMIZER_USE_INVISIBLE_INDEXES = TRUE;` and get the plan again. Drop the test index after the test.
- Look at: `TABLE ACCESS FULL` on a large table, the Rows and Cost columns, and `INDEX RANGE SCAN` or `INDEX UNIQUE SCAN` after the change.

## PostgreSQL

- Estimated plan: `EXPLAIN <statement>;` (does not run it).
- Actual plan: `EXPLAIN (ANALYZE, BUFFERS) <statement>;` runs it. For a write: `BEGIN; EXPLAIN (ANALYZE, BUFFERS) <statement>; ROLLBACK;`
- A hypothetical index needs no build: the `hypopg` extension, if the copy has it.
- In the migration, use `CREATE INDEX CONCURRENTLY` for a large table that is in use (it cannot run inside a transaction block; check the migration tool's setting for that).
- Look at: `Seq Scan` on a large table, rows removed by the filter, `Index Scan` or `Index Only Scan` after the change.

## MySQL

- `EXPLAIN <statement>;` (estimated) and `EXPLAIN ANALYZE <statement>;` (MySQL 8.0.18 or later, runs it).
- Look at: `type: ALL` (a full scan), `rows`, `key` (the index used), `Using filesort`, `Using temporary`.

## Compare

For each index, write before and after: the access path, the estimated or actual rows, the cost or time, and the write cost (the tables that the index slows on each INSERT and UPDATE).
