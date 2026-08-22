from app.llm_sql import enforce_limit, generate_sql, is_safe


def test_valid_select_is_safe():
    assert is_safe("SELECT * FROM fct_loans") is True


def test_insert_is_unsafe():
    assert is_safe("INSERT INTO fct_loans VALUES (1)") is False


def test_update_is_unsafe():
    assert is_safe("UPDATE fct_loans SET grade='A'") is False


def test_delete_is_unsafe():
    assert is_safe("DELETE FROM fct_loans") is False


def test_drop_is_unsafe():
    assert is_safe("DROP TABLE fct_loans") is False


def test_alter_is_unsafe():
    assert is_safe("ALTER TABLE fct_loans ADD COLUMN x INT") is False


def test_create_is_unsafe():
    assert is_safe("CREATE TABLE evil AS SELECT * FROM fct_loans") is False


def test_semicolon_chaining_is_unsafe():
    assert is_safe("SELECT * FROM fct_loans; DROP TABLE fct_loans") is False


def test_case_insensitive():
    assert is_safe("select * from fct_loans") is True
    assert is_safe("select * from fct_loans; drop table fct_loans") is False


def test_non_select_is_unsafe():
    assert is_safe("SHOW TABLES") is False


def test_cte_select_is_safe():
    assert is_safe(
        "WITH ranked AS (SELECT grade, default_rate_pct FROM loan_portfolio_kpis) "
        "SELECT * FROM ranked"
    ) is True


def test_read_text_function_is_unsafe():
    assert is_safe("SELECT content FROM read_text('.env')") is False


def test_read_csv_function_is_unsafe():
    assert is_safe("SELECT * FROM read_csv('data/raw_loans.csv')") is False


def test_read_csv_auto_function_is_unsafe():
    assert is_safe("SELECT * FROM read_csv_auto('data/raw_loans.csv')") is False


def test_read_parquet_function_is_unsafe():
    assert is_safe("SELECT * FROM read_parquet('x.parquet')") is False


def test_read_json_function_is_unsafe():
    assert is_safe("SELECT * FROM read_json('x.json')") is False


def test_read_blob_function_is_unsafe():
    assert is_safe("SELECT * FROM read_blob('x.bin')") is False


def test_glob_function_is_unsafe():
    assert is_safe("SELECT * FROM glob('*.env')") is False


def test_sniff_csv_function_is_unsafe():
    assert is_safe("SELECT * FROM sniff_csv('data/raw_loans.csv')") is False


def test_enforce_limit_adds_when_missing():
    assert enforce_limit("SELECT * FROM fct_loans") == "SELECT * FROM fct_loans LIMIT 200"


def test_enforce_limit_leaves_existing_limit():
    sql = "SELECT * FROM fct_loans LIMIT 10"
    assert enforce_limit(sql) == "SELECT * FROM fct_loans LIMIT 10"


def test_enforce_limit_strips_trailing_semicolon():
    assert enforce_limit("SELECT * FROM fct_loans;") == "SELECT * FROM fct_loans LIMIT 200"


def test_enforce_limit_custom_default():
    assert enforce_limit("SELECT * FROM fct_loans", default_limit=5) == "SELECT * FROM fct_loans LIMIT 5"


class FakeContentBlock:
    def __init__(self, text):
        self.type = "text"
        self.text = text


class FakeResponse:
    def __init__(self, text):
        self.content = [FakeContentBlock(text)]


class FakeMessages:
    def __init__(self, text):
        self._text = text
        self.last_kwargs = None

    def create(self, **kwargs):
        self.last_kwargs = kwargs
        return FakeResponse(self._text)


class FakeClient:
    def __init__(self, text):
        self.messages = FakeMessages(text)


def test_generate_sql_strips_markdown_fences():
    client = FakeClient("```sql\nSELECT * FROM fct_loans\n```")
    sql = generate_sql("how many loans", schema="Table: fct_loans(...)", client=client)
    assert sql == "SELECT * FROM fct_loans"


def test_generate_sql_passes_schema_in_system_prompt():
    client = FakeClient("SELECT 1")
    generate_sql("q", schema="Table: fct_loans(loan_amount DOUBLE)", client=client)
    assert "fct_loans(loan_amount DOUBLE)" in client.messages.last_kwargs["system"]


def test_generate_sql_uses_haiku_model():
    client = FakeClient("SELECT 1")
    generate_sql("q", schema="s", client=client)
    assert client.messages.last_kwargs["model"] == "claude-haiku-4-5-20251001"
