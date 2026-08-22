import duckdb
import pandas as pd

from db.build_db import build_database


def test_build_database_creates_expected_tables(tmp_path):
    csv_path = tmp_path / "raw_loans.csv"
    df = pd.DataFrame({
        "loan_amnt": [1000, 2000, 3000],
        "term": [36, 36, 60],
        "int_rate": [5.0, 6.0, 7.0],
        "grade": ["A", "A", "B"],
        "sub_grade": ["A1", "A2", "B1"],
        "emp_length": ["1 year", "2 years", "3 years"],
        "home_ownership": ["RENT", "OWN", "MORTGAGE"],
        "annual_inc": [50000, 60000, 70000],
        "purpose": ["debt_consolidation", "credit_card", "home_improvement"],
        "dti": [10.0, 15.0, 20.0],
        "addr_state": ["CA", "NY", "TX"],
        "issue_d": ["2023-01-01", "2023-02-01", "2023-03-01"],
        "loan_status": ["Fully Paid", "Fully Paid", "Charged Off"],
        "total_pymnt": [1100, 500, 3300],
    })
    df.to_csv(csv_path, index=False)
    db_path = tmp_path / "test.duckdb"

    build_database(csv_path=str(csv_path), db_path=str(db_path))

    con = duckdb.connect(str(db_path), read_only=True)
    fct = con.execute("SELECT * FROM fct_loans ORDER BY loan_amount").fetchdf()
    assert len(fct) == 3
    assert set(fct.columns) == {
        "loan_amount", "term", "interest_rate", "grade", "sub_grade",
        "emp_length", "home_ownership", "annual_income", "purpose",
        "debt_to_income", "state", "issued_at", "loan_status", "total_payment",
    }

    kpis = con.execute("SELECT * FROM loan_portfolio_kpis ORDER BY grade").fetchdf()
    assert list(kpis["grade"]) == ["A", "B"]
    assert list(kpis["loan_count"]) == [2, 1]
    assert kpis.loc[kpis["grade"] == "B", "default_rate_pct"].iloc[0] == 100.0
    assert kpis.loc[kpis["grade"] == "A", "default_rate_pct"].iloc[0] == 0.0
    con.close()
