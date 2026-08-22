import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st
from dotenv import load_dotenv

from app.db import get_connection, get_schema_description
from app.llm_sql import enforce_limit, generate_sql, is_safe

load_dotenv()

st.title("Credit Portfolio — Ask in Plain English")

if not os.environ.get("ANTHROPIC_API_KEY"):
    st.error(
        "ANTHROPIC_API_KEY is not set. Add it to a .env file "
        "(see .env.example) and restart the app."
    )
    st.stop()

question = st.text_input("Ask a question about the loan portfolio:")

if question:
    schema = get_schema_description()
    try:
        sql = generate_sql(question, schema=schema)
    except Exception as exc:
        st.error(f"Failed to generate SQL: {exc}")
        st.stop()

    if not is_safe(sql):
        st.error("Generated query was not a safe read-only SELECT.")
        st.code(sql, language="sql")
        st.stop()

    sql = enforce_limit(sql)
    st.code(sql, language="sql")

    try:
        con = get_connection()
        df = con.execute(sql).df()
        con.close()
    except Exception as exc:
        st.error(f"Query failed: {exc}")
        st.stop()

    st.dataframe(df)
    if df.shape[1] >= 2 and df.shape[0] > 0:
        numeric_cols = df.select_dtypes(include="number").columns
        if len(numeric_cols) > 0:
            st.bar_chart(df.set_index(df.columns[0]))
