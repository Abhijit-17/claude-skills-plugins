---
name: db-query-index-audit
description: Trace the database queries behind the API routes that matter, find N+1 queries, full table scans and missing indexes, fix N+1 in code first, and propose the smallest set of index migrations, each proved by the query plan before and after on a non-production copy. Supports JPA and Hibernate logs, Oracle EXPLAIN PLAN, PostgreSQL and MySQL EXPLAIN. Use when endpoints are slow, before a release with new queries, or when the user asks to check queries and indexes, even if the user does not name the skill.
license: MIT
metadata:
  build: "2026-12-19.1"
  source: "x.com/pontusab/status/2127465377127178293 (a prompt; content-triage S-20261202-1) and its replies (do not overuse; plans before and after); the method is own work. AB's table #21, 2026-12-19."
---

# DB query and index audit

Find the slow and repeated queries behind the routes that matter, and propose the smallest fix with proof. Written in ASD-STE100.

## Rules

1. **Never production.** Run plans and test queries only on a local, test or staging copy that the user names. Never apply DDL to a shared database.
2. **Plans can run the query.** PostgreSQL `EXPLAIN ANALYZE`, MySQL `EXPLAIN ANALYZE` and Oracle `DBMS_XPLAN.DISPLAY_CURSOR` after a run all execute the statement. For an INSERT, UPDATE or DELETE, use the plain plan (`EXPLAIN`, `EXPLAIN PLAN FOR`), or run it in a transaction that you roll back.
3. **Few indexes.** Each index costs write time and space. Keep an index only if it changes the plan of a query that matters, and say its write cost. Prefer one index that serves several queries.
4. **Code before indexes for N+1.** An index does not fix one query for each row. Fix the code (a join fetch, a batch fetch, one `IN` query, a projection).
5. **Migrations for review.** Write each index as a migration in the repo's own tool (Flyway, Liquibase, or the repo's convention), on a branch. Apply nothing outside the user's local database.
6. **Evidence for each finding:** the route, the statement, its count for each request, and the plan.

## Steps

1. **Routes.** List the API routes (controllers, handlers). Ask the user which routes matter most, or rank them by traffic or latency if logs or metrics exist.
2. **Real statements.** For each chosen route, find the queries that it runs (repository methods, ORM calls, raw SQL). Turn on SQL logging in a local or test run, call the route, and capture the real statements and their count for each request. For Spring Boot and Hibernate, see [references/spring-jpa.md](references/spring-jpa.md). Summarize the log with:
   ```
   python3 "<skill folder>/scripts/sql_log_summary.py" <log file> [--repeat 5]
   ```
   It groups the statements by shape (literals become `?`), counts them, and marks a shape that runs 5 times or more in a row as an N+1 candidate. It reads the log only.
3. **Find:** N+1 patterns (one query for each item of a list, lazy loading in a loop), filters and joins on columns with no usable index, full scans of large tables, and sorts or `LIKE '%x'` that no index can serve.
4. **N+1:** propose the code fix first (rule 4), with the statement count before and after.
5. **Indexes:** for each candidate, get the plan with the database's own tool on the non-production copy ([references/query-plans.md](references/query-plans.md)), add the index there (Oracle: as `INVISIBLE` first), get the plan again, and compare the cost, the rows read and the access path. Keep it only if the plan changes (rule 3).
6. **Report and migrations:** for each finding: the route, the statement shape, its count, the plan before and after, the write cost. Then the migration files on a branch (rule 5). Apply nothing to a shared database.
