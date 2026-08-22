import anthropic

MODEL = "claude-haiku-4-5-20251001"

SYSTEM_TEMPLATE = """You are a SQL analyst. Convert the user's question into ONE DuckDB
SELECT statement using ONLY these tables and columns:
{schema}
Rules: return ONLY the SQL, no prose, no markdown fences. Never write INSERT,
UPDATE, DELETE, DROP, ALTER, CREATE, or multiple statements. Always SELECT."""

BANNED_KEYWORDS = ["insert", "update", "delete", "drop", "alter", "create", ";"]
BANNED_FUNCTIONS = [
    "read_text",
    "read_blob",
    "read_csv",
    "read_csv_auto",
    "read_parquet",
    "read_json",
    "glob",
    "sniff_csv",
]


def generate_sql(question: str, schema: str, client=None) -> str:
    if client is None:
        client = anthropic.Anthropic()
    resp = client.messages.create(
        model=MODEL,
        max_tokens=400,
        system=SYSTEM_TEMPLATE.format(schema=schema),
        messages=[{"role": "user", "content": question}],
    )
    sql = "".join(b.text for b in resp.content if b.type == "text").strip()
    sql = sql.replace("```sql", "").replace("```", "").strip()
    return sql


def is_safe(sql: str) -> bool:
    low = sql.strip().lower()
    return (
        low.startswith(("select", "with"))
        and not any(b in low for b in BANNED_KEYWORDS)
        and not any(f in low for f in BANNED_FUNCTIONS)
    )


def enforce_limit(sql: str, default_limit: int = 200) -> str:
    stripped = sql.strip().rstrip(";").strip()
    if "limit" in stripped.lower():
        return stripped
    return f"{stripped} LIMIT {default_limit}"
