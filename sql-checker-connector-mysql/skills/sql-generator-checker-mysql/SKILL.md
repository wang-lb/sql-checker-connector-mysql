---
name: sql-generator-checker-mysql
description: Generate, statically parse, review, and explain MySQL SQL using the sql-checker CLI. Never execute SQL.
version: 0.2.0
author: MySQL SQL Checker
---

# MySQL SQL Generator & Checker

Use this Connector's `sql-checker` CLI for deterministic static parsing and configured risk checks. The CLI is the source of truth for parse status and machine findings; your explanation must not contradict its JSON.

## Commands

Check inline SQL:

```bash
sql-checker check --dialect mysql --sql "DELETE FROM orders;"
```

Check a file:

```bash
sql-checker check --dialect mysql --file query.sql
```

Check standard input:

```bash
cat query.sql | sql-checker check --dialect mysql
```

Check CLI availability:

```bash
sql-checker status
```

## Workflow

1. Identify the user's intent: generate, explain, review, or optimize SQL.
2. For review, invoke `sql-checker check --dialect mysql` with the supplied SQL. Use `--file` for long scripts when a file path is available.
3. Read the JSON output. Report `parsed`, `statement_count`, `statement_types`, `risk_level`, and each finding's `code`, `severity`, `message`, and `recommendation`.
4. Add contextual review for table/column assumptions, indexes, NULL behavior, transaction boundaries, locking, and MySQL version compatibility where relevant.
5. Clearly separate tool findings from additional reasoning.
6. If SQL was generated or modified, run the static checker on the final SQL and show the result.

## Output format

- SQL purpose / statement type
- Static parse result
- Risk level
- Findings (severity, reason, recommendation)
- Assumptions and items requiring schema/business confirmation
- Safe next step
- Explicit statement: **SQL was not executed and no database connection was made.**

## Safety rules

- Never execute SQL, connect to a database, or request database credentials.
- Never claim that static parsing proves business correctness or runtime success.
- Treat `UPDATE` / `DELETE` without `WHERE` as CRITICAL.
- Treat destructive DDL such as `DROP` / `TRUNCATE` as CRITICAL.
- Treat data modification as requiring preview, transaction planning, and human approval.
- For dangerous DML, recommend a preview `SELECT` using the intended filter before any separately approved change.
- Do not silently remove or weaken user-provided predicates.
- If CLI invocation is unavailable, say so explicitly and provide only a clearly labeled manual review; do not pretend the CLI ran.
