# Spring Boot, JPA and Hibernate: see the real statements

Written in ASD-STE100. Use these settings only in a local or test profile (for example `application-local.yml`). Do not commit them to the default profile.

## Log the statements

Hibernate 6 (Spring Boot 3):

```yaml
logging:
  level:
    org.hibernate.SQL: DEBUG                 # each statement
    org.hibernate.orm.jdbc.bind: TRACE       # bound values (can show personal data: local data only)
    org.hibernate.stat: DEBUG                # with generate_statistics: counts for each session
spring:
  jpa:
    properties:
      hibernate:
        format_sql: false                    # one line for each statement, easier to group
        generate_statistics: true            # statement count and time for each session
```

Hibernate 5 (Spring Boot 2): use `org.hibernate.type.descriptor.sql: TRACE` for the bound values in place of `org.hibernate.orm.jdbc.bind`.

Add the request or thread to the log pattern (for example `%X{traceId}` or `[%thread]`), so that the statements of one request can be grouped. A datasource proxy (for example datasource-proxy or p6spy) also counts statements for each request; use it only if the repo has it or the user agrees.

## Find N+1 in code

- A `@OneToMany` or `@ManyToOne` that loads lazily, read in a loop or in a DTO mapping, runs one query for each row.
- Fixes, in this order: a fetch join in the query (`JOIN FETCH`), an `@EntityGraph` on the repository method, `hibernate.default_batch_fetch_size` (for example 50) or `@BatchSize`, a DTO projection that selects only the needed columns.
- A test can hold the fix: count the statements of one call (Hibernate `Statistics.getPrepareStatementCount()` or the datasource proxy) and assert the number.

## Oracle notes

- Oracle does not create an index for a foreign key. A join or a delete on the parent can scan the child table: check the foreign key columns first.
- A function on a filter column (`UPPER(name) = ?`, `TRUNC(created) = ?`) stops a normal index: use a function-based index, or change the query.
- An implicit type conversion (a string column compared with a number) can also stop the index.
