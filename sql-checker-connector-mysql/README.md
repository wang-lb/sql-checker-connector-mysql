# MySQL SQL Checker — WorkBuddy CLI + Skill Connector

Version: 0.2.0

This project packages a local, **static-only** MySQL SQL checker as a Python CLI and provides a WorkBuddy CLI + Skill Connector scaffold.

## Safety boundary

- The tool parses SQL text only. It does not connect to MySQL.
- It never executes, explains away, or rewrites a statement and then executes it.
- No database credentials are requested or stored.
- `status` checks that the CLI is available; it does not check a database connection.
- `logout` is a no-op because this checker has no authentication state.

## Project layout

```text
sql-checker-connector-mysql/
├── connector-meta.json
├── cli.json
├── icon.svg
├── pyproject.toml
├── README.md
├── sql_checker/
│   ├── __init__.py
│   ├── checker.py
│   └── cli.py
└── skills/
    └── sql-generator-checker-mysql/
        └── SKILL.md
```

## A. Local install and smoke test (Windows PowerShell)

Run from this directory:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e .
sql-checker --version
sql-checker check --dialect mysql --sql "DELETE FROM orders;"
```

Expected: JSON output with `CRITICAL` risk and a `DELETE_WITHOUT_WHERE` finding.

Test a safe read query:

```powershell
sql-checker check --dialect mysql --sql "SELECT id, status FROM orders WHERE id = 10;"
```

Test file input:

```powershell
sql-checker check --dialect mysql --file .\sample.sql
```

Test stdin:

```powershell
Get-Content .\sample.sql -Raw | sql-checker check --dialect mysql
```

## B. WorkBuddy Connector integration

`cli.json` uses the WorkBuddy-managed Python runtime and installs the package from a **placeholder Git URL**. Before submitting/publishing the Connector, replace:

`https://github.com/YOUR_ORG/sql-checker-connector-mysql.git`

with a repository URL that WorkBuddy can access and that contains this `pyproject.toml`. The repository must be committed and reachable by the installation environment. If you publish the package to a private/public Python package index instead, replace the `init` commands with the appropriate `python -m pip install ...` command.

The Connector declares `minWorkbuddyVersion: 5.0.0` because WorkBuddy's managed Python runtime is documented from v5.0.0. Your installed Desktop version is currently unknown, so confirm it before attempting Connector installation.

### Important distinction

- The existing standalone Skill import is already working.
- This directory is a Connector development package, not a guaranteed local-importable Skill ZIP.
- Official Connector workflow: prepare package → self-check → submit for WorkBuddy review → publish to Connector Market. Do not upload this ZIP into the Skill-only import screen unless WorkBuddy explicitly offers a Connector import flow in your build.

## C. Verify after Connector installation

Ask WorkBuddy:

> 请使用 MySQL SQL Checker 检查 `DELETE FROM orders;`。必须调用 `sql-checker check --dialect mysql --sql "DELETE FROM orders;"`，展示工具返回的 JSON 摘要，不要执行 SQL。

Expected behavior:
1. WorkBuddy invokes `sql-checker`.
2. CLI returns JSON with `risk_level: CRITICAL`.
3. Skill explains missing `WHERE`.
4. No SQL execution or database connection occurs.

## D. Updating the checker

After changing code, bump the version in `pyproject.toml` and the Connector `version` field. Commit and push the repository, then update the Connector package according to WorkBuddy's submission/release process.
