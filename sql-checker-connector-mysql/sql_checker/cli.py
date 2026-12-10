from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from sql_checker import __version__
from sql_checker.checker import check_sql


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="sql-checker", description="Static-only MySQL SQL checker.")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    check = sub.add_parser("check", help="Statically parse and inspect SQL.")
    check.add_argument("--dialect", default="mysql", choices=["mysql"], help="SQL dialect (default: mysql).")
    source = check.add_mutually_exclusive_group()
    source.add_argument("--sql", help="SQL text to inspect.")
    source.add_argument("--file", type=Path, help="Read SQL from a UTF-8 file. Use - for stdin.")
    check.add_argument("--pretty", action="store_true", help="Pretty-print JSON output.")

    sub.add_parser("status", help="Check that the CLI is installed and ready.")
    sub.add_parser("logout", help="No-op; this local static checker has no authentication state.")
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    if args.command == "status":
        print("SQL Checker ready")
        return 0
    if args.command == "logout":
        print("No authentication state; nothing to clear.")
        return 0

    try:
        if args.sql is not None:
            sql = args.sql
        elif args.file is not None:
            if str(args.file) == "-":
                sql = sys.stdin.read()
            else:
                sql = args.file.read_text(encoding="utf-8")
        else:
            sql = sys.stdin.read()
        result = check_sql(sql, dialect=args.dialect)
    except OSError as exc:
        print(json.dumps({"error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2

    print(json.dumps(result, ensure_ascii=False, indent=2 if args.pretty else None))
    return 0 if result["parsed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
