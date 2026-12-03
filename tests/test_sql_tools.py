from __future__ import annotations

import json
import shutil

import pytest

import tools.sql as sql_tools


def test_schema_and_jane_customer_query() -> None:
    schema = json.loads(sql_tools.introspect_schema.invoke({"table_names": ["Customer", "Track"]}))
    assert {"Customer", "Track"} == set(schema)

    result = json.loads(
        sql_tools.query_chinook.invoke(
            {
                "sql": (
                    "SELECT CustomerId, Email FROM Customer "
                    "WHERE SupportRepId = 3 ORDER BY CustomerId"
                )
            }
        )
    )
    assert result["row_count"] > 0
    assert result["rows"][0]["Email"] == "luisg@embraer.com.br"


@pytest.mark.parametrize(
    "statement",
    [
        "DELETE FROM Customer",
        "PRAGMA table_info(Customer)",
        "SELECT 1; SELECT 2",
        "UPDATE Customer SET FirstName='x'",
    ],
)
def test_query_tool_rejects_writes_and_multiple_statements(statement: str) -> None:
    with pytest.raises(ValueError):
        sql_tools.query_chinook.invoke({"sql": statement})


def test_query_tool_returns_recoverable_error_for_invalid_select() -> None:
    result = json.loads(
        sql_tools.query_chinook.invoke(
            {"sql": "SELECT * FROM Customer CROSS APPLY missing_function(CustomerId)"}
        )
    )
    assert result["status"] == "error"
    assert result["error_type"] == "OperationalError"
    assert "SQLite" in result["retry_hint"]


def test_add_customer_is_scoped_to_jane_and_idempotent(tmp_path, monkeypatch) -> None:
    test_db = tmp_path / "chinook-test.db"
    shutil.copy2(sql_tools.DB_PATH, test_db)
    monkeypatch.setattr(sql_tools, "DB_PATH", test_db)

    payload = {
        "first_name": "Test",
        "last_name": "Customer",
        "email": "test.customer@example.test",
        "company": "Test Co",
        "country": "Canada",
    }
    created = json.loads(sql_tools.add_customer.invoke(payload))
    assert created["status"] == "created"
    assert created["support_rep_id"] == 3

    repeated = json.loads(sql_tools.add_customer.invoke(payload))
    assert repeated["status"] == "already_exists"
