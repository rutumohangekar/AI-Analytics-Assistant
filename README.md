# AI Analytics Assistant — Natural-Language-to-SQL

Ask plain-English questions about a loan portfolio; an LLM (Claude API) writes
validated, read-only SQL, runs it against DuckDB, and shows the answer as a
table, a chart, and the generated query.

## Architecture

```mermaid
flowchart LR
    U[User question] --> L[app/llm_sql.py\ngenerate_sql via Claude]
    L --> G{is_safe guardrail}
    G -- unsafe --> E[Error shown in UI]
    G -- safe --> D[(DuckDB\nfct_loans, loan_portfolio_kpis)]
    D --> R[Table + chart + SQL shown in UI]
```

## Setup

```bash
python -m venv .venv
source .venv/Scripts/activate  # Windows Git Bash
pip install -r requirements.txt
cp .env.example .env  # then add your ANTHROPIC_API_KEY
python data/generate_data.py
python db/build_db.py
streamlit run app/streamlit_app.py
```

## Demo questions

- "Which loan grade has the highest default rate?"
- "Show the average interest rate for each grade."
- "How many loans were charged off per state?"

## Guardrails

Generated SQL must start with `SELECT` and must not contain `INSERT`,
`UPDATE`, `DELETE`, `DROP`, `ALTER`, `CREATE`, or `;`. A `LIMIT` is added
automatically if the model didn't include one. Queries run against a
read-only DuckDB connection.

## Tests

```bash
pytest -v
```

## Deploying

This app runs locally against DuckDB. To deploy publicly, push this repo to
GitHub, connect it on [Streamlit Community Cloud](https://streamlit.io/cloud),
set `app/streamlit_app.py` as the entrypoint, and add `ANTHROPIC_API_KEY` as a
secret in the Streamlit Cloud dashboard.

## Data

The loan data is synthetic (~5,000 rows), generated deterministically by
`data/generate_data.py` — no external dataset or account required. Regenerate
it any time with `python data/generate_data.py && python db/build_db.py`.
