# AI Analytics Assistant — Design Spec

Date: 2026-08-20
Status: Approved by user, ready for implementation planning

## Purpose

A portfolio project demonstrating LLM/GenAI application development: a Streamlit
web app where a user asks a plain-English question about a loan portfolio, an
LLM (Claude API) converts it into a validated, read-only SQL query, and the app
runs the query and displays the answer as a table, a chart, and the generated
SQL.

This is Project ② from the user's Credit Analytics Platform build guide. It is
built self-contained in this repo (no dependency on a Project ① dbt/BigQuery
pipeline existing elsewhere).

## Scope decisions

- **Self-contained**: this repo generates its own sample loan data rather than
  depending on an external warehouse.
- **Synthetic data**: ~5,000 rows generated with pandas/numpy, matching the
  Lending Club-style schema from the build guide (`loan_amnt`, `term`,
  `int_rate`, `grade`, `sub_grade`, `emp_length`, `home_ownership`,
  `annual_inc`, `purpose`, `dti`, `addr_state`, `issue_d`, `loan_status`,
  `total_pymnt`).
- **DuckDB primary engine**, with a connection factory shaped so a BigQuery
  backend can be added later (env-driven), but the BigQuery path is not
  exercised against a real project in this build.
- **Model**: `claude-haiku-4-5-20251001` — light task, fast/cheap, good for a
  public demo.
- **Local-first**: verified with `streamlit run`; Streamlit Community Cloud
  deployment is documented in the README as a follow-up step, not performed
  here.

## Architecture

```
user question (Streamlit text input)
  -> app/db.py exposes table schema description
  -> app/llm_sql.py sends schema + question to Claude, gets back ONE SELECT statement
  -> guardrail (is_safe): must start with SELECT; reject ; INSERT UPDATE DELETE
     DROP ALTER CREATE; a LIMIT is enforced if the model didn't add one
  -> query executed read-only against DuckDB
  -> Streamlit renders: generated SQL, result table, bar chart (when applicable)
```

## Components

### `data/generate_data.py`
Generates a synthetic loan dataset (~5,000 rows) with the columns listed above.
Deterministic (fixed random seed) so the dataset is reproducible. Writes
`data/raw_loans.csv`.

### `db/build_db.py`
Loads `data/raw_loans.csv` into a local DuckDB file (`db/loans.duckdb`) and
builds two tables:
- `fct_loans` — one row per loan, typed columns
- `loan_portfolio_kpis` — aggregated by grade (loan_count, avg_interest_rate,
  avg_loan_amount, default_rate_pct), mirroring the mart from the build guide

### `app/db.py`
Connection factory. Reads a `WAREHOUSE` env var (`duckdb` default,
`bigquery` stub for future use). Exposes:
- `get_connection()` — read-only DuckDB connection (or BigQuery client if
  configured)
- `get_schema_description()` — static text description of `fct_loans` and
  `loan_portfolio_kpis` for prompting the LLM

### `app/llm_sql.py`
- `generate_sql(question: str) -> str` — calls the Anthropic API
  (`claude-haiku-4-5-20251001`) with a system prompt containing the schema,
  strips markdown fences, returns the raw SQL text
- `is_safe(sql: str) -> bool` — guardrail: lowercase, must start with
  `select`, must not contain `insert`, `update`, `delete`, `drop`, `alter`,
  `create`, or `;`
- `enforce_limit(sql: str, default_limit: int = 200) -> str` — appends a
  `LIMIT` clause if the query doesn't already have one

### `app/streamlit_app.py`
UI: text input for the question, calls `generate_sql`, rejects with
`st.error` if `is_safe` fails, otherwise runs the (limit-enforced) query and
displays the SQL, a dataframe, and a bar chart when the result has 2+ columns.

### `tests/test_guardrails.py`
TDD coverage for `is_safe` and `enforce_limit` — pure functions, no API key or
network access needed. Cases: valid SELECT accepted; INSERT/UPDATE/DELETE/DROP/
ALTER/CREATE rejected; statement-chaining via `;` rejected; case-insensitivity;
LIMIT added when missing, left alone when present.

## Error handling

- Missing `ANTHROPIC_API_KEY`: fail fast with a clear message at app startup,
  not a cryptic API error mid-question.
- LLM returns non-SQL or unsafe SQL: caught by `is_safe`, surfaced to the user
  as an error in the UI, not executed.
- Query execution error (e.g. LLM references a column that doesn't exist):
  caught and shown as an error message rather than crashing the app.

## Out of scope

- Real BigQuery execution (interface only)
- Streamlit Community Cloud deployment
- Kaggle/real Lending Club data ingestion
- Airflow/orchestration (that's Project ①)

## Testing plan

- Unit tests (pytest) for `is_safe` and `enforce_limit` — written first (TDD)
- Manual verification: run `streamlit run app/streamlit_app.py` locally and
  ask the 3 demo questions from the build guide, confirm each produces a safe
  query, a correct-looking result, and a rendered chart
