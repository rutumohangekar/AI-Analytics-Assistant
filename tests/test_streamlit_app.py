from streamlit.testing.v1 import AppTest


def test_app_shows_error_for_missing_api_key(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    at = AppTest.from_file("../app/streamlit_app.py", default_timeout=15).run()
    assert any("ANTHROPIC_API_KEY" in e.value for e in at.error)


def test_app_renders_title_with_api_key(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-ant-fake")
    at = AppTest.from_file("../app/streamlit_app.py", default_timeout=15).run()
    assert at.title[0].value == "Credit Portfolio — Ask in Plain English"
