from __future__ import annotations

from typing import Any
import sqlglot
from sqlglot import exp
from sqlglot.errors import ParseError


DANGEROUS_TYPES = (
    exp.Insert, exp.Update, exp.Delete, exp.Drop, exp.Alter,
    exp.Create, exp.TruncateTable, exp.Command
)


def _risk_rank(level: str) -> int:
    return {"INFO": 0, "LOW": 1, "MEDIUM": 2, "HIGH": 3, "CRITICAL": 4}.get(level, 0)


def check_sql(sql: str, dialect: str = "mysql") -> dict[str, Any]:
    result: dict[str, Any] = {
        "tool": "sql-checker",
        "tool_version": "0.2.0",
        "dialect": dialect,
        "parsed": False,
        "statement_count": 0,
        "statement_types": [],
        "risk_level": "INFO",
        "findings": [],
        "summary": "",
        "execution_performed": False,
        "database_connection_performed": False,
    }

    def add(code: str, level: str, message: str, recommendation: str) -> None:
        result["findings"].append({
            "code": code,
            "severity": level,
            "message": message,
            "recommendation": recommendation,
        })
        if _risk_rank(level) > _risk_rank(result["risk_level"]):
            result["risk_level"] = level

    if not sql or not sql.strip():
        add("EMPTY_SQL", "HIGH", "SQL input is empty.", "Provide a SQL statement to inspect.")
        result["summary"] = "No SQL was provided."
        return result

    try:
        statements = [s for s in sqlglot.parse(sql, read=dialect) if s is not None]
    except ParseError as exc:
        result["summary"] = "SQL parsing failed."
        add("PARSE_ERROR", "HIGH", str(exc).splitlines()[0], "Check SQL syntax and confirm the intended MySQL version.")
        return result
    except Exception as exc:
        result["summary"] = "SQL parsing failed."
        add("CHECKER_ERROR", "HIGH", f"{type(exc).__name__}: {exc}", "Review the SQL and checker environment.")
        return result

    result["parsed"] = True
    result["statement_count"] = len(statements)
    result["statement_types"] = [type(s).__name__.replace("'", "") for s in statements]

    if not statements:
        add("EMPTY_SQL", "HIGH", "No SQL statement was found.", "Provide a non-empty MySQL SQL statement.")
        result["summary"] = "No SQL statement was found."
        return result

    if len(statements) > 1:
        add("MULTIPLE_STATEMENTS", "HIGH",
            f"Input contains {len(statements)} statements.",
            "Review each statement separately; do not execute an unreviewed batch.")

    for stmt in statements:
        if isinstance(stmt, exp.Delete) and stmt.args.get("where") is None:
            add("DELETE_WITHOUT_WHERE", "CRITICAL",
                "DELETE statement has no WHERE clause and may affect every row.",
                "First run a SELECT with the intended filter; confirm the target rows and add a precise WHERE clause.")
        elif isinstance(stmt, exp.Update) and stmt.args.get("where") is None:
            add("UPDATE_WITHOUT_WHERE", "CRITICAL",
                "UPDATE statement has no WHERE clause and may modify every row.",
                "First run a SELECT with the intended filter; confirm the target rows and add a precise WHERE clause.")

        if isinstance(stmt, (exp.Drop, exp.TruncateTable)):
            add("DESTRUCTIVE_DDL", "CRITICAL",
                f"{type(stmt).__name__} can remove database objects or data.",
                "Confirm environment, backup, object name, and change approval. Do not run directly from this review.")

        if isinstance(stmt, (exp.Insert, exp.Update, exp.Delete)):
            add("DATA_MODIFICATION", "HIGH",
                f"{type(stmt).__name__} modifies data.",
                "Use a transaction plan, preview affected rows, and obtain human approval before execution.")

        if isinstance(stmt, exp.Select) and any(
            isinstance(projection, exp.Star)
            or (isinstance(projection, exp.Column) and isinstance(projection.this, exp.Star))
            for projection in stmt.expressions
        ):
            add("SELECT_STAR", "LOW",
                "Wildcard selection (*) was detected in the SELECT list.",
                "Prefer explicit columns to reduce unnecessary data retrieval and schema-coupling.")

    if not result["findings"]:
        result["risk_level"] = "INFO"
        result["summary"] = "Static parsing succeeded; no configured risk rule was triggered."
    else:
        result["summary"] = f"Static parsing {'succeeded' if result['parsed'] else 'failed'}; {len(result['findings'])} finding(s) detected."

    result["notes"] = [
        "Static analysis only; this is not proof of business correctness.",
        "No database connection was opened and no SQL was executed.",
        "A successful parse does not guarantee successful execution on the target MySQL server."
    ]
    return result
