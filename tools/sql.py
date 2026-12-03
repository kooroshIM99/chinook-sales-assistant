"""Narrow, auditable SQLite tools for the Chinook analyst."""

from __future__ import annotations

import json
import re
import sqlite3
from pathlib import Path
from typing import Any

from langchain_core.tools import tool

HERE = Path(__file__).resolve().parents[1]
DB_PATH = HERE / "data" / "chinook.db"
MAX_ROWS = 200

_READ_ONLY_START = re.compile(r"^\s*(SELECT|WITH)\b", re.IGNORECASE)
_FORBIDDEN = re.compile(
    r"\b(INSERT|UPDATE|DELETE|DROP|ALTER|CREATE|REPLACE|ATTACH|DETACH|VACUUM|PRAGMA)\b",
    re.IGNORECASE,
)


def _connect(*, read_only: bool = True, db_path: Path | None = None) -> sqlite3.Connection:
    path = (db_path or DB_PATH).resolve()
    if not path.exists():
        raise FileNotFoundError(f"Chinook database not found at {path}")
    if read_only:
        connection = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    else:
        connection = sqlite3.connect(path)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def _json(data: Any) -> str:
    return json.dumps(data, ensure_ascii=False, default=str)


@tool
def introspect_schema(table_names: list[str] | None = None) -> str:
    """Return Chinook table names, columns, keys, and indexes. Use before writing unfamiliar SQL."""
    with _connect() as connection:
        available = {
            row["name"]
            for row in connection.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
            )
        }
        selected = sorted(available if not table_names else available.intersection(table_names))
        result: dict[str, Any] = {}
        for table in selected:
            quoted = table.replace('"', '""')
            result[table] = {
                "columns": [
                    dict(row) for row in connection.execute(f'PRAGMA table_info("{quoted}")')
                ],
                "foreign_keys": [
                    dict(row) for row in connection.execute(f'PRAGMA foreign_key_list("{quoted}")')
                ],
            }
    return _json(result)


@tool
def query_chinook(sql: str) -> str:
    """Run one read-only SELECT/WITH query and return at most 200 rows as JSON."""
    statement = sql.strip().rstrip(";")
    if ";" in statement:
        raise ValueError("Only one SQL statement is allowed")
    if not _READ_ONLY_START.match(statement) or _FORBIDDEN.search(statement):
        raise ValueError("Only read-only SELECT or WITH queries are allowed")

    try:
        with _connect() as connection:
            cursor = connection.execute(statement)
            rows = [dict(row) for row in cursor.fetchmany(MAX_ROWS + 1)]
    except sqlite3.Error as exc:
        # Model-authored SQL can be syntactically invalid. Return a bounded,
        # structured error so the analyst can inspect the schema and retry;
        # propagating sqlite errors would fail the entire parent agent run.
        return _json(
            {
                "status": "error",
                "error_type": type(exc).__name__,
                "message": str(exc),
                "retry_hint": (
                    "This database uses SQLite syntax. Inspect the relevant schema, "
                    "correct the SELECT/WITH query, and call query_chinook again."
                ),
            }
        )
    truncated = len(rows) > MAX_ROWS
    return _json(
        {"rows": rows[:MAX_ROWS], "row_count": min(len(rows), MAX_ROWS), "truncated": truncated}
    )


@tool
def add_customer(
    first_name: str,
    last_name: str,
    email: str,
    company: str | None = None,
    address: str | None = None,
    city: str | None = None,
    state: str | None = None,
    country: str | None = None,
    postal_code: str | None = None,
    phone: str | None = None,
) -> str:
    """Add a verified new customer assigned to Jane (SupportRepId=3). Requires human approval."""
    email = email.strip().lower()
    if not first_name.strip() or not last_name.strip():
        raise ValueError("First and last name are required")
    if "@" not in email or len(email) > 120:
        raise ValueError("A valid email address is required")

    with _connect(read_only=False) as connection:
        existing = connection.execute(
            "SELECT CustomerId, FirstName, LastName FROM Customer WHERE lower(Email)=?", (email,)
        ).fetchone()
        if existing:
            return _json({"status": "already_exists", "customer": dict(existing)})

        cursor = connection.execute(
            """
            INSERT INTO Customer (
                FirstName, LastName, Company, Address, City, State, Country,
                PostalCode, Phone, Email, SupportRepId
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 3)
            """,
            (
                first_name.strip(),
                last_name.strip(),
                company,
                address,
                city,
                state,
                country,
                postal_code,
                phone,
                email,
            ),
        )
        customer_id = cursor.lastrowid
    return _json({"status": "created", "customer_id": customer_id, "support_rep_id": 3})
