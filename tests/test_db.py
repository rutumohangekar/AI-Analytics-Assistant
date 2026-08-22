import duckdb
import pytest

from app.db import get_connection, get_schema_description
from db.build_db import build_database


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


def test_get_connection_disables_external_access(tmp_path, monkeypatch):
    db_path = tmp_path / "test.duckdb"
    con = duckdb.connect(str(db_path))
    con.execute("CREATE TABLE t(x INTEGER)")
    con.close()

    monkeypatch.delenv("WAREHOUSE", raising=False)
    conn = get_connection(db_path=str(db_path))
    setting = conn.execute("SELECT current_setting('enable_external_access')").fetchone()[0]
    assert setting is False
    conn.close()


def test_schema_description_contains_all_columns(tmp_path):
    import pandas as pd

    csv_path = tmp_path / "raw_loans.csv"
    df = pd.DataFrame({
        "loan_amnt": [1000, 2000],
        "term": [36, 60],
        "int_rate": [5.0, 6.0],
        "grade": ["A", "B"],
        "sub_grade": ["A1", "B1"],
        "emp_length": ["1 year", "2 years"],
        "home_ownership": ["RENT", "OWN"],
        "annual_inc": [50000, 60000],
        "purpose": ["debt_consolidation", "credit_card"],
        "dti": [10.0, 15.0],
        "addr_state": ["CA", "NY"],
        "issue_d": ["2023-01-01", "2023-02-01"],
        "loan_status": ["Fully Paid", "Charged Off"],
        "total_pymnt": [1100, 500],
    })
    df.to_csv(csv_path, index=False)
    db_path = tmp_path / "test.duckdb"

    build_database(csv_path=str(csv_path), db_path=str(db_path))

    con = duckdb.connect(str(db_path), read_only=True)
    schema = get_schema_description()
    for table in ("fct_loans", "loan_portfolio_kpis"):
        columns = con.execute(
            "SELECT column_name FROM information_schema.columns WHERE table_name = ?",
            [table],
        ).fetchall()
        assert columns, f"no columns found for {table}"
        for (column_name,) in columns:
            assert column_name in schema, f"{table}.{column_name} missing from schema description"
    con.close()
