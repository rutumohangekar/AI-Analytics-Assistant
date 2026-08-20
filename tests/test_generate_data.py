import pandas as pd

from data.generate_data import COLUMNS, generate_loans


def test_generate_loans_shape_and_columns():
    df = generate_loans(n_rows=200, seed=1)
    assert len(df) == 200
    assert list(df.columns) == COLUMNS


def test_generate_loans_deterministic():
    df1 = generate_loans(n_rows=50, seed=7)
    df2 = generate_loans(n_rows=50, seed=7)
    pd.testing.assert_frame_equal(df1, df2)


def test_generate_loans_grade_values_valid():
    df = generate_loans(n_rows=500, seed=1)
    assert set(df["grade"]).issubset({"A", "B", "C", "D", "E", "F", "G"})


def test_generate_loans_loan_status_valid():
    df = generate_loans(n_rows=500, seed=1)
    assert set(df["loan_status"]).issubset({"Fully Paid", "Charged Off", "Current"})


def test_generate_loans_default_rate_increases_with_risk():
    df = generate_loans(n_rows=5000, seed=1)
    resolved = df[df["loan_status"].isin(["Fully Paid", "Charged Off"])]
    rate_a = (resolved[resolved.grade == "A"].loan_status == "Charged Off").mean()
    rate_g = (resolved[resolved.grade == "G"].loan_status == "Charged Off").mean()
    assert rate_g > rate_a
