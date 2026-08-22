import os

import duckdb

DEFAULT_DB_PATH = "db/loans.duckdb"

SCHEMA_DESCRIPTION = """
Table: loan_portfolio_kpis(grade TEXT, loan_count BIGINT, avg_interest_rate DOUBLE, avg_loan_amount DOUBLE, default_rate_pct DOUBLE)
Table: fct_loans(loan_amount DOUBLE, term INTEGER, interest_rate DOUBLE, grade TEXT, sub_grade TEXT, emp_length TEXT, home_ownership TEXT, annual_income DOUBLE, purpose TEXT, debt_to_income DOUBLE, state TEXT, issued_at DATE, loan_status TEXT, total_payment DOUBLE)
"""


def get_connection(db_path: str = DEFAULT_DB_PATH):
    warehouse = os.environ.get("WAREHOUSE", "duckdb")
    if warehouse == "duckdb":
        con = duckdb.connect(db_path, read_only=True)
        con.execute("SET enable_external_access=false")
        return con
    if warehouse == "bigquery":
        raise NotImplementedError(
            "BigQuery backend is not implemented. Set WAREHOUSE=duckdb, "
            "or implement this branch when a BigQuery project (Project 1) exists."
        )
    raise ValueError(f"Unknown WAREHOUSE: {warehouse!r}")


def get_schema_description() -> str:
    return SCHEMA_DESCRIPTION
