import duckdb
import pandas as pd


def build_database(csv_path: str = "data/raw_loans.csv", db_path: str = "db/loans.duckdb") -> None:
    df = pd.read_csv(csv_path)

    con = duckdb.connect(db_path)
    con.register("raw_loans", df)

    con.execute("DROP TABLE IF EXISTS fct_loans")
    con.execute("""
        CREATE TABLE fct_loans AS
        SELECT
            loan_amnt::DOUBLE AS loan_amount,
            term::INTEGER AS term,
            int_rate::DOUBLE AS interest_rate,
            grade,
            sub_grade,
            emp_length,
            home_ownership,
            annual_inc::DOUBLE AS annual_income,
            purpose,
            dti::DOUBLE AS debt_to_income,
            addr_state AS state,
            issue_d::DATE AS issued_at,
            loan_status,
            total_pymnt::DOUBLE AS total_payment
        FROM raw_loans
    """)

    con.execute("DROP TABLE IF EXISTS loan_portfolio_kpis")
    con.execute("""
        CREATE TABLE loan_portfolio_kpis AS
        SELECT
            grade,
            COUNT(*) AS loan_count,
            ROUND(AVG(interest_rate), 2) AS avg_interest_rate,
            ROUND(AVG(loan_amount), 0) AS avg_loan_amount,
            ROUND(100.0 * SUM(CASE WHEN loan_status = 'Charged Off' THEN 1 ELSE 0 END) / COUNT(*), 2) AS default_rate_pct
        FROM fct_loans
        GROUP BY grade
        ORDER BY grade
    """)

    con.close()


def main() -> None:
    build_database()
    print("Built db/loans.duckdb with tables: fct_loans, loan_portfolio_kpis")


if __name__ == "__main__":
    main()
