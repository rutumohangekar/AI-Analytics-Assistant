import numpy as np
import pandas as pd

COLUMNS = [
    "loan_amnt", "term", "int_rate", "grade", "sub_grade", "emp_length",
    "home_ownership", "annual_inc", "purpose", "dti", "addr_state",
    "issue_d", "loan_status", "total_pymnt",
]

GRADES = ["A", "B", "C", "D", "E", "F", "G"]
GRADE_WEIGHTS = [0.15, 0.25, 0.25, 0.15, 0.10, 0.06, 0.04]
GRADE_BASE_RATE = {"A": 6.0, "B": 9.0, "C": 12.0, "D": 15.0, "E": 18.0, "F": 22.0, "G": 26.0}
GRADE_DEFAULT_PROB = {"A": 0.03, "B": 0.07, "C": 0.12, "D": 0.18, "E": 0.25, "F": 0.30, "G": 0.35}
HOME_OWNERSHIP = ["RENT", "OWN", "MORTGAGE", "OTHER"]
HOME_OWNERSHIP_WEIGHTS = [0.4, 0.15, 0.4, 0.05]
PURPOSES = [
    "debt_consolidation", "credit_card", "home_improvement",
    "major_purchase", "small_business", "medical", "car", "other",
]
STATES = [
    "CA", "TX", "NY", "FL", "IL", "PA", "OH", "GA", "NC", "MI",
    "NJ", "VA", "WA", "AZ", "MA", "TN", "IN", "MO", "MD", "WI",
]
EMP_LENGTHS = [
    "< 1 year", "1 year", "2 years", "3 years", "4 years",
    "5 years", "6 years", "7 years", "8 years", "9 years", "10+ years",
]


def generate_loans(n_rows: int = 5000, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)

    grade = rng.choice(GRADES, size=n_rows, p=GRADE_WEIGHTS)
    sub_grade = np.array([f"{g}{rng.integers(1, 6)}" for g in grade])
    term = rng.choice([36, 60], size=n_rows, p=[0.7, 0.3])
    base_rate = np.array([GRADE_BASE_RATE[g] for g in grade])
    int_rate = np.round(base_rate + rng.normal(0, 1.0, size=n_rows), 2)
    loan_amnt = np.round(rng.uniform(1000, 40000, size=n_rows), -2)
    home_ownership = rng.choice(HOME_OWNERSHIP, size=n_rows, p=HOME_OWNERSHIP_WEIGHTS)
    annual_inc = np.round(rng.lognormal(mean=11.0, sigma=0.5, size=n_rows), 2)
    purpose = rng.choice(PURPOSES, size=n_rows)
    dti = np.round(rng.uniform(0, 40, size=n_rows), 2)
    addr_state = rng.choice(STATES, size=n_rows)
    emp_length = rng.choice(EMP_LENGTHS, size=n_rows)

    start = pd.Timestamp("2023-01-01").value
    end = pd.Timestamp("2026-01-01").value
    issue_d = pd.to_datetime(rng.integers(start, end, size=n_rows)).strftime("%Y-%m-%d")

    default_prob = np.array([GRADE_DEFAULT_PROB[g] for g in grade])
    status_roll = rng.uniform(0, 1, size=n_rows)
    default_roll = rng.uniform(0, 1, size=n_rows)
    loan_status = np.where(
        status_roll < 0.10,
        "Current",
        np.where(default_roll < default_prob, "Charged Off", "Fully Paid"),
    )

    total_pymnt = np.empty(n_rows)
    charged_off = loan_status == "Charged Off"
    fully_paid = loan_status == "Fully Paid"
    current = loan_status == "Current"
    total_pymnt[charged_off] = loan_amnt[charged_off] * rng.uniform(0.1, 0.6, size=charged_off.sum())
    total_pymnt[fully_paid] = loan_amnt[fully_paid] * rng.uniform(1.05, 1.3, size=fully_paid.sum())
    total_pymnt[current] = loan_amnt[current] * rng.uniform(0.2, 0.8, size=current.sum())
    total_pymnt = np.round(total_pymnt, 2)

    df = pd.DataFrame({
        "loan_amnt": loan_amnt,
        "term": term,
        "int_rate": int_rate,
        "grade": grade,
        "sub_grade": sub_grade,
        "emp_length": emp_length,
        "home_ownership": home_ownership,
        "annual_inc": annual_inc,
        "purpose": purpose,
        "dti": dti,
        "addr_state": addr_state,
        "issue_d": issue_d,
        "loan_status": loan_status,
        "total_pymnt": total_pymnt,
    })
    return df[COLUMNS]


def main(output_path: str = "data/raw_loans.csv", n_rows: int = 5000, seed: int = 42) -> None:
    df = generate_loans(n_rows=n_rows, seed=seed)
    df.to_csv(output_path, index=False)
    print(f"Wrote {len(df)} rows to {output_path}")


if __name__ == "__main__":
    main()
