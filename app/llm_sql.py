import anthropic

MODEL = "claude-haiku-4-5-20251001"

SYSTEM_TEMPLATE = """You are a SQL analyst. Convert the user's question into ONE DuckDB
SELECT statement using ONLY these tables and columns:
{schema}
Rules: return ONLY the SQL, no prose, no markdown fences. Never write INSERT,
UPDATE, DELETE, DROP, ALTER, CREATE, or multiple statements. Always SELECT."""

BANNED_KEYWORDS = ["insert", "update", "delete", "drop", "alter", "create", ";"]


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
    return low.startswith("select") and not any(b in low for b in BANNED_KEYWORDS)


def enforce_limit(sql: str, default_limit: int = 200) -> str:
    stripped = sql.strip().rstrip(";").strip()
    if "limit" in stripped.lower():
        return stripped
    return f"{stripped} LIMIT {default_limit}"
