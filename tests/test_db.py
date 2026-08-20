import duckdb
import pytest

from app.db import get_connection, get_schema_description


def test_get_connection_default_duckdb(tmp_path, monkeypatch):
    db_path = tmp_path / "test.duckdb"
    con = duckdb.connect(str(db_path))
    con.execute("CREATE TABLE t(x INTEGER)")
    con.close()

    monkeypatch.delenv("WAREHOUSE", raising=False)
    conn = get_connection(db_path=str(db_path))
    result = conn.execute("SELECT * FROM t").fetchall()
    assert result == []
    conn.close()


def test_get_connection_unknown_warehouse_raises(monkeypatch, tmp_path):
    monkeypatch.setenv("WAREHOUSE", "snowflake")
    with pytest.raises(ValueError):
        get_connection(db_path=str(tmp_path / "x.duckdb"))


def test_get_connection_bigquery_not_implemented(monkeypatch, tmp_path):
    monkeypatch.setenv("WAREHOUSE", "bigquery")
    with pytest.raises(NotImplementedError):
        get_connection(db_path=str(tmp_path / "x.duckdb"))


def test_schema_description_contains_table_names():
    schema = get_schema_description()
    assert "fct_loans" in schema
    assert "loan_portfolio_kpis" in schema
