from streamlit.testing.v1 import AppTest


def test_app_shows_error_for_missing_api_key(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    # Streamlit's AppTest re-executes `from dotenv import load_dotenv` into a fresh
    # module on every .run(), so a patch on app.streamlit_app.load_dotenv is inert.
    # Patching the source attribute on dotenv is what actually takes effect.
    monkeypatch.setattr("dotenv.load_dotenv", lambda *a, **k: None)
    at = AppTest.from_file("../app/streamlit_app.py", default_timeout=15).run()
    assert any("ANTHROPIC_API_KEY" in e.value for e in at.error)


def test_app_renders_title_with_api_key(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-ant-fake")
    at = AppTest.from_file("../app/streamlit_app.py", default_timeout=15).run()
    assert at.title[0].value == "Credit Portfolio — Ask in Plain English"


def test_app_renders_results_for_valid_question(monkeypatch):
    # streamlit_app.py does `from app.llm_sql import generate_sql`, and Streamlit's
    # AppTest re-executes that import statement on every .run(), which would
    # immediately clobber a patch made directly on app.streamlit_app.generate_sql.
    # Patching the source attribute on app.llm_sql is what actually takes effect.
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-ant-fake")
    monkeypatch.setattr(
        "app.llm_sql.generate_sql",
        lambda *a, **k: "SELECT grade, loan_count FROM loan_portfolio_kpis",
    )
    at = AppTest.from_file("../app/streamlit_app.py", default_timeout=15).run()
    at.text_input[0].input("which grade has the most loans?").run()

    assert not at.exception
    assert len(at.error) == 0
    assert len(at.dataframe) > 0


def test_app_shows_error_for_unsafe_sql(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-ant-fake")
    monkeypatch.setattr(
        "app.llm_sql.generate_sql",
        lambda *a, **k: "DROP TABLE fct_loans",
    )
    at = AppTest.from_file("../app/streamlit_app.py", default_timeout=15).run()
    at.text_input[0].input("drop the table").run()

    assert not at.exception
    assert any("not a safe read-only SELECT" in e.value for e in at.error)
