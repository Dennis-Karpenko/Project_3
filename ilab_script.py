#!/usr/bin/env python3
"""
ilab_script.py

Remote ilab script for CS336 Project 3.
Receives one PostgreSQL SELECT query from argv or stdin, runs it through psql,
and prints a readable result table.

Put this file on ilab, usually in your home directory:
  ~/Data_MGMT/ilab_script.py

Manual test on ilab:
  python3 ~/Data_MGMT/ilab_script.py "SELECT COUNT(*) FROM Application;"

If your table names were created lowercase by PostgreSQL, use lowercase names in
your prompt/schema or adjust the generated SQL before running.
"""

from __future__ import annotations

import argparse
import getpass
import os
import re
import subprocess
import sys


DISALLOWED_SQL_WORDS = {
    "insert", "update", "delete", "drop", "alter", "create", "truncate",
    "grant", "revoke", "copy", "vacuum", "analyze", "merge"
}


def read_sql_from_args_or_stdin(sql_parts: list[str]) -> str:
    if sql_parts:
        return " ".join(sql_parts).strip()
    return sys.stdin.read().strip()


def validate_select_only(sql: str) -> None:
    cleaned = sql.strip().lower()

    if not cleaned:
        raise ValueError("No SQL query received.")

    if not (cleaned.startswith("select") or cleaned.startswith("with")):
        raise ValueError("Only SELECT/WITH queries are allowed.")

    tokens = set(re.findall(r"\b[a-z_]+\b", cleaned))
    forbidden_found = sorted(tokens.intersection(DISALLOWED_SQL_WORDS))
    if forbidden_found:
        raise ValueError(f"Disallowed SQL keyword(s): {', '.join(forbidden_found)}")


def run_psql(sql: str, db_host: str, db_user: str, db_name: str) -> int:
    # Passing SQL as an argument list avoids shell injection/quoting problems.
    cmd = [
        "psql",
        "-h", db_host,
        "-U", db_user,
        "-d", db_name,
        "-P", "pager=off",
        "-v", "ON_ERROR_STOP=1",
        "-c", sql,
    ]

    completed = subprocess.run(
        cmd,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )

    if completed.stdout:
        print(completed.stdout, end="")
    if completed.stderr:
        print(completed.stderr, end="", file=sys.stderr)

    return completed.returncode


def parse_args() -> argparse.Namespace:
    default_user = os.environ.get("USER") or getpass.getuser()

    parser = argparse.ArgumentParser(
        description="Run a SELECT query against the CS336 Postgres database from ilab."
    )
    parser.add_argument(
        "sql",
        nargs="*",
        help="SQL query. If omitted, query is read from stdin.",
    )
    parser.add_argument(
        "--db-host",
        default=os.environ.get("PGHOST", "postgres.cs.rutgers.edu"),
        help="Postgres host. Default: postgres.cs.rutgers.edu",
    )
    parser.add_argument(
        "--db-user",
        default=os.environ.get("PGUSER", default_user),
        help="Postgres username. Default: current ilab username or PGUSER.",
    )
    parser.add_argument(
        "--db-name",
        default=os.environ.get("PGDATABASE", default_user),
        help="Postgres database name. Default: current ilab username or PGDATABASE.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()

    try:
        sql = read_sql_from_args_or_stdin(args.sql)
        validate_select_only(sql)
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    return run_psql(
        sql=sql,
        db_host=args.db_host,
        db_user=args.db_user,
        db_name=args.db_name,
    )


if __name__ == "__main__":
    raise SystemExit(main())
